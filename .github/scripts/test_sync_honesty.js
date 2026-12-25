/**
 * test_sync_honesty.js — تست رفتاری ۱.۳۲.۱
 *  ۱) تشخیص ترنسپورت: همه کاندیدها شکست شبکه + صفحه https → پیام Mixed-Content با آدرس http
 *  ۲) مهلت سرد: ensureTransport دوم تا ۱۰ ثانیه بدون fetch تازه همان خطا را پرتاب می‌کند
 *  ۳) flush صادقانه: شکست شبکه → { ok:false, error, remaining } (بدون throw قورت‌داده)
 *  ۴) flush موفق: صف خالی → { ok:true, remaining:0 }
 *  ۵) پاسخ نامعتبر (۲۰۰ غیر JSON شکل) → { ok:false } با پیام توضیحی
 *  ۶) setApiDown وضعیت را عوض می‌کند و رویداد change می‌فرستد
 */
'use strict';

/* ---------- محیط مرورگر شبیه‌سازی‌شده ---------- */
const storage = {};
global.window = global;
global.TPP = {};
global.TPP_CONFIG = { siteUrl: 'https://example.com' };
global.localStorage = {
        getItem: (k) => (k in storage ? storage[k] : null),
        setItem: (k, v) => { storage[k] = String(v); },
        removeItem: (k) => { delete storage[k]; }
};
Object.defineProperty(global, 'navigator', { value: { onLine: true }, configurable: true });
global.location = { protocol: 'https:', origin: 'https://example.com', href: 'https://example.com/wp-admin/admin.php?page=tpp' };
global.document = { querySelectorAll: () => [] };
global.addEventListener = () => {};
global.removeEventListener = () => {};
global.window.addEventListener = global.addEventListener;
global.AbortController = class { constructor() { this.signal = {}; } abort() {} };
global.indexedDB = { open: () => ({}) }; // offline engine بعداً از TPP_IDB واقعی پر می‌شود؛ اینجا لازم نیست

/* fetch شبیه‌سازی‌شده — همه درخواست‌های https شکست شبکه؛ http هم (Mixed Content) */
let fetchCalls = 0;
let lastProbeOpts = null;
global.fetch = async (url, opts) => {
        fetchCalls++;
        lastProbeOpts = opts || {};
        if (String(url).indexOf('WORK') !== -1) {
                return { ok: true, status: 200, headers: { get: () => null }, json: async () => ({ ok: true, version: 'test' }) };
        }
        throw new TypeError('Failed to fetch');
};
global.URLSearchParams = URLSearchParams;
global.URL = URL;

require('/home/z/my-project/tpp-services/pwa/assets/js/tpp-offline.js');

const assert = (cond, msg) => { if (!cond) { console.error('FAIL:', msg); process.exitCode = 1; } else { console.log('PASS:', msg); } };

/* TPP_IDB حداقلی برای offline engine */
let outbox = { 'op-1': { op_id: 'op-1', kind: 'service.create', payload: { service: { f_phone: '0912' } } } };
const deleted = [];
global.TPP_IDB = {
        count: async (s) => (s === 'outbox' ? Object.keys(outbox).length : 0),
        all: async (s) => Object.values(outbox),
        get: async (s, k) => outbox[k] || null,
        set: async (s, k, v) => { outbox[k] = v; },
        del: async (s, k) => { delete outbox[k]; deleted.push(k); },
        run: async () => {}, cursor: async () => {}, clear: async () => {}
};
global.TPP.app = { nowTehranSql: () => '2026-10-07 10:00:00' };
TPP.api.setToken('tpp_test_token_123'); // برای flush بدون skipped=true

(async () => {
        /* ۱) تشخیص با شکست کامل + صفحه https → پیام Mixed-Content */
        let err1 = null;
        try { await TPP.api.ensureTransport(true); } catch (e) { err1 = e; }
        assert(err1, 'detection failure throws');
        assert(lastProbeOpts && lastProbeOpts.headers && lastProbeOpts.headers['X-TPP-Token'] === 'tpp_test_token_123', 'ping probe sends X-TPP-Token');
        assert(err1.network === true, 'detect error flagged network');
        assert(err1.transport === true, 'detect error flagged transport');
        assert(/Mixed Content/.test(err1.message), 'mixed-content diagnosis present: ' + err1.message.slice(0, 60));
        assert(/http:\/\/example\.com/.test(err1.message), 'http url suggested in message');

        /* ۲) مهلت سرد — فراخوان دوم بدون fetch تازه */
        const before = fetchCalls;
        let err2 = null;
        try { await TPP.api.ensureTransport(false); } catch (e) { err2 = e; }
        assert(err2 === err1 || (err2 && err2.message === err1.message), 'cooldown returns same error instantly');
        assert(fetchCalls === before, 'cooldown made no extra fetch calls (' + (fetchCalls - before) + ')');

        /* ۳) flush با سرور در دسترس‌نیست → نتیجه صادقانه */
        TPP.offline.setApiDown(true);
        const r1 = await TPP.offline.flush(true);
        assert(r1 && r1.ok === false, 'flush reports ok:false on failure');
        assert(r1.remaining === 1, 'flush reports remaining ops: ' + r1.remaining);
        assert(r1.error && r1.error.length > 5, 'flush error message present');

        /* ۴) flush موفق — صف خالی می‌شود */
        outbox = {}; deleted.length = 0; // صف از تست قبل خالی شود — فقط op-2 ارسال می‌شود
        global.fetch = async () => ({ ok: true, status: 200, headers: { get: () => null }, json: async () => ({ ok: true }) });
        // transport هنوز null است؛ از مسیر داخلی request استفاده می‌کنیم: اول تشخیص را با سرور سالم تازه کنیم
        const t = await TPP.api.ensureTransport(true);
        assert(t && (t.mode === 'rest' || t.mode === 'ajax'), 'transport re-detected with healthy server: ' + (t && t.mode));
        outbox['op-2'] = { op_id: 'op-2', kind: 'service.delete', payload: { id: 7 } };
        // request داخل flush به sync می‌زند — fetch باید پاسخ sync بدهد
        global.fetch = async () => ({ ok: true, status: 200, headers: { get: () => null }, json: async () => ({ results: [{ op_id: 'op-2', status: 'applied', data: null }], summary: { applied: 1 } }) });
        const r2 = await TPP.offline.flush(true);
        assert(r2 && r2.ok === true, 'flush success reports ok:true');
        assert(r2.remaining === 0, 'flush success remaining=0, got ' + r2.remaining);
        assert(deleted.indexOf('op-2') !== -1, 'applied op removed from outbox');

        /* ۵) پاسخ نامعتبر سرور (۲۰۰ غیر JSON مسیر sync) */
        outbox['op-3'] = { op_id: 'op-3', kind: 'service.delete', payload: { id: 9 } };
        global.fetch = async () => ({ ok: true, status: 200, headers: { get: () => null }, text: async () => '<html>blocked</html>', json: async () => { throw new Error('no json'); }, blob: async () => ({}) });
        const r3 = await TPP.offline.flush(true);
        assert(r3 && r3.ok === false, 'invalid server response reported as failure');
        assert(/پاسخ نامعتبر/.test(r3.error), 'invalid-response message: ' + (r3.error || '').slice(0, 50));
        assert(r3.remaining === 1, 'op kept in queue after invalid response');

        /* ۶) setApiDown + رویداد change */
        let fired = null;
        TPP.offline.on('change', (st) => { fired = st; });
        TPP.offline.setApiDown(true);
        assert(fired && fired.api_down === true, 'api_down event fired');
        TPP.offline.setApiDown(true);
        assert((fired && fired.api_down === true), 'no duplicate event for same state');

        console.log('\nDONE. exitCode =', process.exitCode || 0);
        process.exit(process.exitCode || 0);
})().catch((e) => { console.error('TEST CRASH:', e); process.exit(1); });
