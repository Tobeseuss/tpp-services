#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بسته‌بندی افزونه tpp-services — zip آماده نصب وردپرس (نسخه از متغیر VER)"""
import os, sys, zipfile, hashlib, io

VER = '2.3.1'
SRC = '/home/z/my-project/tpp-services'
OUT = [
    '/home/z/my-project/download/tpp-services-v%s.zip' % VER,
    '/home/z/my-project/download/tpp-services.zip',
]
EXCLUDE_DIRS = {'.git', '.github'}
EXCLUDE_FILES = {'.DS_Store', 'Thumbs.db'}

def collect():
    files = []
    for base, dirs, names in os.walk(SRC):
        rel_base = os.path.relpath(base, SRC)
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        for nm in sorted(names):
            if nm in EXCLUDE_FILES or nm.endswith('.pyc'):
                continue
            full = os.path.join(base, nm)
            rel = os.path.normpath(os.path.join(rel_base, nm)).replace(os.sep, '/')
            files.append((full, 'tpp-services/' + rel))
    return files

def main():
    files = collect()
    # صحت نسخه در بوت‌استرپ
    boot = io.open(os.path.join(SRC, 'tpp-services.php'), encoding='utf-8').read()
    assert ('Version:           %s' % VER) in boot, 'bootstrap version not %s' % VER
    assert ("define( 'TPP_DB_VERSION', '%s' )" % VER) in boot, 'DB version not %s' % VER
    # نشانگرهای نسخه
    sw = io.open(os.path.join(SRC, 'pwa/sw.js'), encoding='utf-8').read()
    assert ('tpp-v%s' % VER) in sw, 'SW version missing'
    idx = io.open(os.path.join(SRC, 'pwa/index.html'), encoding='utf-8').read()
    assert idx.count('?v=%s' % VER) >= 9, 'index.html v params incomplete'
    # ۱.۲۱.۱ — TPP.VERSION اپ باید با نسخه افزونه همگام باشد (باگ ۱.۲۱.۰: روی ۱.۲۰.۰ مانده بود)
    appjs = io.open(os.path.join(SRC, 'pwa/assets/js/tpp-app.js'), encoding='utf-8').read()
    assert ("TPP.VERSION = '%s';" % VER) in appjs, 'TPP.VERSION not synced'
    # باگ تقویم: onPick باید به bindCal هم پاس شود
    rep = io.open(os.path.join(SRC, 'pwa/assets/js/tpp-views-report.js'), encoding='utf-8').read()
    assert rep.count('onPick: pickCalendarDay') >= 4, 'calendar onPick not wired into bindCal'
    # ۱.۲۲.۰ — گروه‌بندی فید فعالیت روز بر اساس سرویس (هر سرویس یک کارت + دکمه افزودن گروهی)
    assert 'function svcCardHtml' in rep, 'service-grouped feed card missing'
    assert 'data-wr-addg' in rep, 'group add button missing'
    assert 'feedRowHtml' not in rep and 'addFromActivity' not in rep, 'old per-row feed functions still present'
    # ۱.۲۳.۰ — دکمه ذخیره در پایین هر بخش فرم + میانبر Ctrl+S (از ۱.۲۴.۰ قطعی — تأیید کاربر)
    frm = io.open(os.path.join(SRC, 'pwa/assets/js/tpp-views-form.js'), encoding='utf-8').read()
    assert frm.count('secSaveHtml()') >= 5, 'section save buttons missing (v1.32.1 baseline: 4 call sites + definition)'
    css = io.open(os.path.join(SRC, 'pwa/assets/css/app.css'), encoding='utf-8').read()
    assert 'sec-save-row' in css, 'section save row CSS missing'
    assert "e.code !== 'KeyS'" in appjs, 'Ctrl+S shortcut handler missing'
    # ۱.۲۴.۰ — سربرگ کامل کارت سرویس در گزارش فعالیت‌ها: دسته/تگ/آخرین وضعیت دایری
    assert 'function svcInfoHtml' in rep, 'enriched service card header missing'
    assert 'wr-svc-info' in css, 'service info grid CSS missing'
    act = io.open(os.path.join(SRC, 'includes/class-tpp-activity.php'), encoding='utf-8').read()
    assert 'TPP_Categories::shape( $s )' in act, 'feed svc enrichment (category/tags) missing'
    # ۱.۲۵.۰ — کارت اختصاصی سرویس در گزارش فعالیت (activity/log): سرور غنی‌سازی + کلاینت کارت‌بندی
    assert act.count('self::enrich_service_info( $rows );') >= 2, 'unified_log service enrichment missing (activity page)'
    adm = io.open(os.path.join(SRC, 'pwa/assets/js/tpp-views-admin.js'), encoding='utf-8').read()
    for marker in ('function actSvcCardHtml', 'function actSvcInfoHtml', 'data-act-svc-go', 'function actLooseRowHtml'):
        assert marker in adm, 'activity page card missing: %s' % marker
    assert '<th>هدف</th>' not in adm, 'old flat activity table still present'
    # ۱.۲۶.۰ — مخفی‌سازی فعالیت‌های افزوده‌شده به گزارش کار در فید «فعالیت‌های این روز» (فقط صفحه گزارش کار)
    wrk = io.open(os.path.join(SRC, 'includes/class-tpp-workreport.php'), encoding='utf-8').read()
    assert 'function ensure_src_row_column' in wrk, 'src_row migration missing'
    assert 'function norm_src_row' in wrk, 'src_row normalizer missing'
    assert "tpp_wr_activity_added" in wrk, 'duplicate-add guard missing'
    assert "TPP_Workreport::ensure_src_row_column()" in io.open(os.path.join(SRC, 'includes/class-tpp-install.php'), encoding='utf-8').read(), 'src_row migration not registered in maybe_upgrade'
    assert 'annotate_report_added' in act, 'workreport feed added-annotation missing'
    assert 'r.added' in rep and 'addedRows' in rep, 'report page added-row filter missing'
    # ۱.۲۷.۰ — افزودن ادغامی همه اقدامات یک سرویس در یک روز (یک قلم واحد مرتب بر اساس زمان اقدام)
    assert 'src_row TEXT NULL' in wrk, 'src_row widened DDL missing'
    assert 'MODIFY src_row TEXT NULL' in wrk, 'src_row widen migration missing'
    assert 'function add_service_day' in wrk, 'merged group add missing'
    assert 'function build_line_titles' in wrk, 'multi-title line builder missing'
    assert 'function consumed_keys' in wrk, 'consumed keys helper missing'
    assert "implode( ' و ', $titles )" in wrk, 'titles merge with conjunction missing'
    rst = io.open(os.path.join(SRC, 'includes/class-tpp-rest.php'), encoding='utf-8').read()
    assert "'workreport/from_activity_group'" in rst, 'group route missing'
    assert 'function workreport_add_activity_group' in rst, 'group handler missing'
    assert 'from_activity_group' in rep, 'client not calling group endpoint'
    assert 'TPP_Workreport::consumed_keys' in act, 'feed annotation not multi-key aware'
    # ۱.۲۸.۰ — حذف خودکار آدرسِ بدون سرویس هنگام حذف سرویس (تمیزکاری یتیم‌ها)
    svc = io.open(os.path.join(SRC, 'includes/class-tpp-services.php'), encoding='utf-8').read()
    hist = io.open(os.path.join(SRC, 'includes/class-tpp-history.php'), encoding='utf-8').read()
    assert 'function delete_for_address' in hist, 'orphan address history cleanup helper missing'
    assert 'TPP_History::delete_for_address( $address_id )' in svc, 'address history cleanup not called on delete'
    assert '"SELECT COUNT(*) FROM " . TPP_DB::table( \'services\' ) . " WHERE address_id = %d"' in svc, 'remaining-services guard missing'
    assert "'address_deleted'" in svc, 'address_deleted result flag missing'
    assert 'آدرس نیز از دیتابیس حذف می‌شود' in frm, 'single delete confirm text not updated'
    assert 'آن آدرس هم از دیتابیس حذف می‌شود' in appjs, 'bulk delete confirm text not updated'
    # ۱.۲۹.۰ — ابزار پاک‌سازی آدرس‌های بدون سرویس (شمارش + اجرا با پشتیبان خودکار)
    assert 'function count_orphan_addresses' in svc, 'orphan count helper missing'
    assert 'function cleanup_orphan_addresses' in svc, 'orphan cleanup missing'
    assert "'tools/orphan-addresses'" in rst and "'tools/orphan-addresses/cleanup'" in rst, 'orphan cleanup routes missing'
    assert 'function tools_orphan_addresses_cleanup' in rst, 'orphan cleanup handler missing'
    assert "TPP_Backup::create( 'pre_orphan_addr'" in rst, 'orphan cleanup auto-backup missing'
    assert 'tools/orphan-addresses/cleanup' in adm and 'id="oa-count"' in adm and 'id="oa-run"' in adm, 'orphan cleanup settings UI missing'
    assert 'pre_orphan_addr' in adm, 'backup context label missing in backup list'
    # ۱.۳۰.۰ — حذف «مراحل باقیمانده» از متن قلم گزارش + دسته‌بندی اقلام در day/range
    assert "'مراحل باقیمانده بعدی از مرحله ('" not in wrk, 'remaining-steps line still present in report text builder'
    assert 'function remaining_line' not in wrk, 'remaining_line helper still present'
    assert 'function categories_for_items' in wrk, 'category enrichment missing'
    assert 'function attach_categories' in wrk, 'category attach helper missing'
    assert 'TPP_Categories::label_of' in wrk, 'category label lookup missing'
    assert 'مراحل باقیمانده بعدی از مرحله (' not in rep, 'client hint still mentions remaining steps'
    # ۱.۳۰.۰ — گروه‌بندی دسته‌بندی + بولد/ایتالیک + کپی دوگانه در کلاینت
    assert 'function groupItems' in rep and 'function catGroupHtml' in rep, 'category grouping missing in report view'
    assert 'function styledItem' in rep, 'bold/italic item renderer missing'
    assert 'groupItems(items).map(catGroupHtml)' in rep and 'groupItems(d.items).map(catGroupHtml)' in rep, 'day/range items not category-grouped'
    assert 'wr-cat-head' in css, 'category group heading CSS missing'
    assert 'wr-fail' in css, 'failure italic CSS missing'
    assert "function reportText()" in rep and "return { text:" in rep and "html:" in rep, 'dual-format report text missing'
    assert 'copyText(rep.text, rep.html)' in rep, 'copy handler not sending html variant'
    assert 'window.ClipboardItem' in appjs and "'text/html': new Blob([rich]" in appjs, 'rich clipboard write missing'
    # ۱.۳۰.۰ — رفع منوهای قدیمی PWA (قفل دائمی ریلود حذف شد) + مهلت زمانی + ایندکس جستجوی آفلاین
    assert 'tpp_sw_reloaded_at' in appjs, 'SW reload time-window guard missing'
    assert "sessionStorage.getItem('tpp_sw_reloaded')" not in appjs, 'permanent reload lock still present'
    off = io.open(os.path.join(SRC, 'pwa/assets/js/tpp-offline.js'), encoding='utf-8').read()
    assert 'REQ_TIMEOUT_GET' in off and 'withDeadline' in off, 'request deadline missing'
    assert 'function getIndex' in off and 'function invalidateIndex' in off and 'function indexEntry' in off, 'offline search index missing'
    assert 'invalidateIndex(); // ۱.۳۰.۰ — عملیات آفلاین' in off, 'index not invalidated on offline ops'
    assert 'bulk: true' in off, 'bulk flag for full-sync pages missing'
    assert 'cat: searchState.cat, tags: searchState.tags' in appjs, 'offline cat/tags filters not passed'
    # ۱.۳۱.۰ — ایمپورت اکسل مقاوم: XMLReader اختیاری + چندشیت + تشخیص فرمت + شیت‌نام
    imp = io.open(os.path.join(SRC, 'includes/class-tpp-import.php'), encoding='utf-8').read()
    xr = io.open(os.path.join(SRC, 'includes/class-tpp-xlsx-reader.php'), encoding='utf-8').read()
    assert 'function sheets' in xr and 'function rows_from' in xr, 'multi-sheet reader API missing'
    assert "class_exists( 'XMLReader' )" in xr, 'XMLReader optional check missing'
    assert 'use_pure_xml' in xr, 'pure-xml flag missing'
    assert 'function rows_pure' in xr and 'function read_row_pure' in xr and 'function read_cell_value_pure' in xr, 'pure XML fallback parser missing'
    assert 'function typed_value' in xr, 'shared typed_value missing'
    assert 'function xml_decode' in xr, 'xml entity decoder missing'
    assert '$cell_col = -1;' in xr, 'no-ref first cell off-by-one fix missing'
    assert "'tpp_old_xls'" in imp, 'old-xls sniff missing'
    assert "'tpp_not_xlsx'" in imp, 'text/csv sniff missing'
    assert '$reader->sheets()' in imp and "rows_from( $sh['path']" in imp, 'multi-sheet preview missing'
    assert "'sheet_name'" in imp, 'sheet_name in preview response missing'
    assert "شیت «' . $sheet_used" in imp, 'sheet name not in empty-file error'
    assert 'accept=".xlsx,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"' in adm, 'import accept MIME missing'
    assert "s.sheet_name ? ' — شیت «' + esc(s.sheet_name)" in adm, 'sheet name not displayed in mapping step'
    # ۱.۳۲.۰ — مقاوم‌سازی SSL/HTTP: آینه‌سازی اسکیمای پیوندهای داخلی + مسیرهای جایگزین دو-اسکیمایی
    ssl = io.open(os.path.join(SRC, 'includes/class-tpp-ssl.php'), encoding='utf-8').read()
    assert 'function tpp_mirror_url' in ssl, 'mirror helper function missing'
    assert "'redirect_canonical'" in ssl, 'canonical redirect scheme guard missing'
    assert "'rest_allowed_cors_headers'" in ssl and "'X-TPP-Token'" in ssl, 'CORS token headers missing'
    assert 'function variants' in ssl, 'dual-scheme variants helper missing'
    boot = io.open(os.path.join(SRC, 'tpp-services.php'), encoding='utf-8').read()
    assert boot.index("class-tpp-ssl.php") < boot.index("define( 'TPP_PLUGIN_URL'"), 'ssl class not loaded before TPP_PLUGIN_URL'
    assert 'tpp_mirror_url( plugin_dir_url( __FILE__ ) )' in boot, 'TPP_PLUGIN_URL not scheme-mirrored'
    assert boot.index('TPP_Ssl::init()') < boot.index("class-tpp-db.php"), 'SSL filters not registered early'
    assert 'request_scheme' in rst and 'site_scheme' in rst, 'env payload missing in REST'
    assert "'pretty_alt'" in rst and "'ugly_alt'" in rst and "'ajax_alt'" in rst, 'alt-scheme bases missing in docs catalog'
    assert 'pretty_alt' in rst and 'ugly_alt' in rst, 'markdown alt bases missing'
    assert 'function mirrorScheme' in off and 'TRANSPORT_KEY' in off and 'PROBE_TIMEOUT' in off, 'client transport resilience missing'
    assert 'loadSavedTransport' in off and 'saveTransport' in off and 'probeFetch' in off, 'transport memory/probe missing'
    assert 'info: () =>' in off and 'mirrorScheme }' in off, 'api.info export missing'
    assert 'id="ssl-check"' in adm and 'id="ssl-result"' in adm and 'sslStatusHtml' in adm, 'SSL status card missing in settings'
    assert 'state.env = payload.env' in appjs, 'env not stored in app state'
    assert 'is_ssl_error' in io.open(os.path.join(SRC, 'includes/class-tpp-sms.php'), encoding='utf-8').read(), 'sms ssl retry missing'
    assert 'pretty_alt' in io.open(os.path.join(SRC, 'pwa/assets/js/tpp-views-api.js'), encoding='utf-8').read(), 'api center alt bases not displayed'
    # ۱.۳۲.۱ — رفع «همگام‌سازی انجام شد ولی صف خالی نمی‌شود» + تشخیص مقاوم + وضعیت صادقانه اتصال
    assert 'ok: true, results, summary, remaining: keep.length' in off, 'flush success result missing'
    assert 'ok: false, network: !!(e && e.network)' in off, 'flush failure result missing'
    assert 'ok: false, skipped: true' in off, 'flush skipped result missing'
    assert 'پاسخ نامعتبر سرور در همگام‌سازی' in off, 'invalid sync response guard missing'
    assert 'DETECT_FAIL_COOLDOWN' in off and 'detectRun' in off and 'detectFail' in off, 'detect mutex/cooldown missing'
    assert "probeHeaders['X-TPP-Token'] = token" in off, 'ping probe does not send plugin token'
    assert 'function buildDetectErrorMessage' in off, 'smart detect error message missing'
    assert 'Mixed Content' in off, 'mixed-content diagnosis missing'
    assert 'err.network = true' in off and 'err.transport = true' in off, 'detect failure not flagged as network error'
    assert 'function setApiDown' in off and 'setApiDown, // ۱.۳۲.۱' in off, 'api_down state setter missing'
    assert 'st.api_down' in appjs and 'بدون دسترسی به سرور' in appjs, 'net badge does not show api-down state'
    assert 'lastNetErrToast' in appjs, 'throttled network-error toast missing'
    assert 'همگام‌سازی کامل نشد' in appjs, 'honest manual-sync failure message missing'
    assert 'حالت کاری فعلی' in appjs and 'ارتباط با سرور برقرار نیست' in appjs, 'dashboard mode line not api-down aware'
    assert 'netStatus' in adm and 'ارتباط با سرور برقرار نیست' in adm, 'outbox net status not api-down aware'
    assert 'همگام‌سازی انجام نشد' in adm, 'outbox flush honest failure message missing'
    assert "await TPP.offline.flush(true);\n                        await TPP.offline.cacheAll().catch(() => {});" not in adm, 'old success-blind outbox flush still present'

    # ۲.۰.۱ — حذف کامل «پیشرفت دایری» + پاک‌سازی دیتابیس با 🧮 + پیشنهاد هوشمند دسته‌بندی بازبینی
    assert not os.path.exists(os.path.join(SRC, 'includes/class-tpp-progress.php')), 'progress class still exists'
    _leak = []
    for _base, _dirs, _names in os.walk(SRC):
        _dirs[:] = [d for d in _dirs if d not in ('.git', 'tcpdf', 'fonts')]
        for _nm in _names:
            if _nm.endswith(('.php', '.js', '.css', '.html')):
                _p = os.path.join(_base, _nm)
                if 'TPP_Progress' in io.open(_p, encoding='utf-8', errors='ignore').read():
                    _leak.append(os.path.relpath(_p, SRC))
    assert not _leak, 'TPP_Progress references remain: %s' % _leak
    rvw = io.open(os.path.join(SRC, 'pwa/assets/js/tpp-views-review.js'), encoding='utf-8').read()
    rev = io.open(os.path.join(SRC, 'includes/class-tpp-review.php'), encoding='utf-8').read()
    fld = io.open(os.path.join(SRC, 'includes/class-tpp-fields.php'), encoding='utf-8').read()
    assert 'function suggest_categories' in rev, 'review suggest_categories missing'
    assert "'review/suggest'" in rst, 'review/suggest route missing'
    assert 'function address_words' in rev and 'function norm_fa' in rev, 'word-match helpers missing'
    assert 'function progress_cleanup' in fld, 'progress_cleanup missing'
    assert 'PROGRESS_COLUMN_LABELS' in fld, 'progress column labels missing'
    assert 'progress_cleanup' in adm, 'settings UI does not show progress_cleanup report'
    assert '۲.۰.۱' in rst and 'progress_cleanup' in rst, 'db-update docs not updated for 2.0.1'
    assert 'ra-suggest' in rvw and 'review/suggest' in rvw, 'review suggest chips UI missing'
    import re as _re
    _code = lambda t: _re.sub(r'//[^\n]*', '', _re.sub(r'/\*.*?\*/', '', t, flags=_re.S))
    _frm_code, _css_code = _code(frm), _code(css)
    assert 'PROGRESS_STEPS_FALLBACK' not in _frm_code and 'progressCardHtml' not in _frm_code and 'bindProgress' not in _frm_code, 'progress UI still in service form'
    assert 'prog-status' not in adm and 'progress_status' not in adm, 'progress filter still in admin view'
    assert 'svc-prog-badge' not in _css_code and 'prog-steps' not in _css_code and 'bstep-chip' not in _css_code, 'progress CSS still present'

    # ۲.۱.۰ — داشبورد: تغییرات نسخه‌ها از GitHub Releases (اصل اساسی: هاردکد ممنوع) + تعارض‌های ثبت‌شده + فیلتر دسته آجاکسی
    assert "'about/changelog'" in rst, 'about/changelog route missing'
    assert 'function github_fetch_releases' in rst and 'tpp_changelog_v1' in rst and 'tpp_changelog_last' in rst, 'changelog handler/cache missing'
    assert 'TPP_GITHUB_REPO' in boot, 'TPP_GITHUB_REPO constant missing in bootstrap'
    assert "'duplicates/conflicts'" in rst and "'duplicates/conflicts/resolve'" in rst, 'conflicts routes missing'
    assert 'function duplicates_conflicts' in rst and 'function duplicates_conflicts_resolve' in rst, 'conflicts handlers missing'
    assert 'function find_conflicts' in svc and 'function resolve_conflicts' in svc, 'services conflicts logic missing'
    hist = io.open(os.path.join(SRC, 'includes/class-tpp-history.php'), encoding='utf-8').read()
    inst = io.open(os.path.join(SRC, 'includes/class-tpp-install.php'), encoding='utf-8').read()
    for m in ('function ensure_resolved_columns', 'function mark_resolved', 'function conflicts_for_services', 'function conflicts_for_ids', 'function conflict_counts', 'function old_values_payload'):
        assert m in hist, 'history conflicts helper missing: %s' % m
    assert 'resolved TINYINT(1) NOT NULL DEFAULT 0' in inst and 'TPP_History::ensure_resolved_columns();' in inst, 'history resolved schema/migration missing'
    assert "'about/changelog'" in appjs and 'CHANGELOG_CACHE_KEY' in appjs and 'function mdLite' in appjs, 'dashboard changelog client missing'
    assert 'cat-filter-combo' in appjs and "kind: 'category'" in appjs, 'ajax category filter missing'
    assert 'cat-filter-sel' not in appjs, 'old plain select category filter still present'
    assert 'loadConflicts' in adm and 'resolveConflicts' in adm and 'duplicates/conflicts/resolve' in adm, 'conflicts tab UI missing'
    assert 'TPP.adminUi' in adm, 'adminUi.openConflicts export missing'
    assert '.rel-item' in css and '.cf-item' in css, '2.1.0 CSS missing'
    _leak201 = []
    for _base, _dirs, _names in os.walk(SRC):
        _dirs[:] = [d for d in _dirs if d not in ('.git', 'tcpdf', 'fonts')]
        for _nm in _names:
            if _nm.endswith(('.php', '.js', '.css', '.html')):
                _p = os.path.join(_base, _nm)
                if 'TPP_Progress' in io.open(_p, encoding='utf-8', errors='ignore').read():
                    _leak201.append(os.path.relpath(_p, SRC))
    assert not _leak201, 'TPP_Progress references remain: %s' % _leak201

    # ۲.۱.۱ — حذف لینک گیت‌هاب از کارت داشبورد + تطبیق نرم دسته/تگ ایمپورت + گزارش شفاف
    # (حذف لینک — در JS هیچ ردی از anchor/rel-link نباید بماند؛ متن‌های قدیمی گیت‌هاب‌دار هم عوض شده‌اند)
    assert 'rel-link' not in appjs, 'github link anchor still in dashboard changelog JS'
    assert 'این فهرست با هر نسخه جدید سامانه' in appjs, 'changelog footer text not simplified'
    assert 'دریافت تازهٔ تغییرات ممکن نشد' in appjs, 'stale-cache text still mentions github'
    assert 'تغذیه می‌شود' not in appjs, 'old github-fed footer text still present'
    _css_code211 = _code(css)
    assert 'rel-link' not in _css_code211, 'rel-link CSS rule still present (comment stripped check)'
    # (تطبیق نرم برچسب دسته/تگ)
    cats = io.open(os.path.join(SRC, 'includes/class-tpp-categories.php'), encoding='utf-8').read()
    assert 'function norm_label' in cats, 'norm_label helper missing'
    assert cats.count('self::norm_label(') >= 4, 'soft matching not used in add/update/resolve'
    assert '$created_labels' in cats, 'resolve_labels does not report created labels'
    assert 'پاس دوم: تطبیق نرم' in cats, 'second-pass soft match missing in resolve_labels'
    # (ایمپورت: aliasهای جدید + گزارش شفاف)
    assert "'طبقه‌بندی'" in imp and "'نام دسته'" in imp and "'برچسب‌های سرویس'" in imp, 'new pseudo aliases missing'
    assert 'tax_created_labels' in imp and "'tax_rows'" in imp, 'transparent tax report fields missing'
    assert '$cat_new_labels' in imp and '$tag_new_labels' in imp, 'created labels not collected in commit'
    assert '$tax_applied' in imp and imp.count("$report['tax_rows']++") >= 2, 'tax_rows not incremented for create+update'
    # (UI: بنر گزارش + راهنمای نگاشت)
    assert 'tax_created_labels' in adm and 'taxBanner' in adm, 'tax banner missing in import report UI'
    assert 'تفاوت فاصله/نیم‌فاصله' in adm, 'mapping-step tax hint missing'
    # (readme)
    rdm = io.open(os.path.join(SRC, 'readme.txt'), encoding='utf-8').read()
    assert 'Stable tag: %s' % VER in rdm and '= %s =' % VER in rdm, 'readme changelog/stable tag missing'

    # ۲.۱.۲ — آمار داشبورد فقط «تعارض‌های باز» را می‌شمارد (رفع باگ ۲.۱.۰: بسته‌شده‌ها هم شمرده می‌شدند)
    assert "TPP_History::conflict_counts();" in svc, 'stats() does not use conflict_counts()'
    assert "$conf_counts['unresolved']" in svc, 'stats conflicts not counting unresolved only'
    assert "'conflicts_closed'" in svc, 'conflicts_closed key missing in stats payload'
    assert '"SELECT COUNT(*) FROM " . TPP_DB::table( \'history\' ) . " WHERE is_conflict = 1"' not in svc, 'old all-conflicts COUNT still present in stats()'
    assert 'تعارض‌های باز ⌕' in appjs, 'dashboard stat label not renamed to open conflicts'
    assert 'تعارض‌های ثبت‌شده ⌕' not in appjs, 'old dashboard stat label still present'
    assert 'تعارض بسته‌شده ✓' in appjs, 'history closed-conflict chip missing'
    assert 'تعارض آفلاین</span>' not in appjs, 'old single-state conflict chip still present'
    assert 'پس از بستن هر تعارض، از این آمار حذف می‌شود' in appjs, 'stat tooltip not documenting auto-removal'
    # (readme: سکشن ۲.۱.۲ باید توضیح رفع شمارش داشته باشد)
    assert 'رفع شمارش تعارض‌های بسته‌شده' in rdm, 'readme 2.1.2 changelog missing'

    # ۲.۱.۳ — بازبینی: پنل درجا تعیین دسته‌بندی (بدون مودال) + صفحه‌بندی تنظیم‌پذیر
    assert 'function bindQueueRows' in rvw and 'function loadRowSuggestions' in rvw, 'inline assign panel functions missing'
    assert 'function fetchCatOptions' in rvw, 'shared category fetch helper missing'
    assert 'openAssign' not in rvw, 'old modal assign still present'
    assert 'modal(' not in rvw, 'modal usage still in review view'
    assert 'ra-suggest' in rvw and 'review/suggest' in rvw, 'suggest chips missing (2.0.1 feature preserved inline)'
    assert 'data-rqp' in rvw, 'queue pagination controls missing'
    assert 'rev-cat-input' in rvw and 'rev-save' in rvw and 'rev-cat-id' in rvw, 'inline row combo/save missing'
    assert 'idx * 150' in rvw, 'staggered suggestion loading missing'
    assert 'function queue( $args = array() )' in rev, 'queue() not paginated'
    assert "'per_page'" in rev and "'page'" in rev, 'queue pagination args missing'
    sett = io.open(os.path.join(SRC, 'includes/class-tpp-settings.php'), encoding='utf-8').read()
    assert sett.count("'review_per_page'") >= 2, 'review_per_page default/sanitize missing'
    assert 'min( 100, max( 3, (int) $in[' in sett, 'review_per_page clamp missing'
    assert rst.count("'review_per_page'") >= 2, 'review_per_page not in settings_get/bootstrap payloads'
    assert "'st-review-rows'" in adm, 'settings UI field missing'
    assert "review_per_page: document.getElementById('st-review-rows').value" in adm, 'settings save not wired'
    assert 'review_per_page: parseInt(s.review_per_page, 10) || st.settings.review_per_page || 10' in adm, 'applySettings not applying review_per_page'
    assert '.rev-assign' in css and '.rev-suggest-row' in css, 'inline assign CSS missing'
    assert '= 2.2.0 =' in rdm and 'ثبت دسته‌جمعی' in rdm, 'readme 2.2.0 changelog section missing'

    # ۲.۲.۰ — بازبینی: ثبت دسته‌جمعی + حفظ انتخاب‌ها با رندر مجدد
    assert 'pending: {}' in rvw, 'pending state map missing'
    assert 'function bulkAssign' in rvw and 'function updateBulkBar' in rvw, 'bulk save functions missing'
    assert 'function applyPending' in rvw and 'function rowTags' in rvw, 'pending re-apply helpers missing'
    assert 'function clearPendingAll' in rvw, 'clear pending action missing'
    assert 'rev-bulk-save' in rvw and 'rev-bulk-ready' in rvw and 'rev-bulk-hint' in rvw, 'bulk bar UI missing'
    assert 'rev-ready-top' in rvw, 'top ready chip missing'
    assert 'delete st.pending[rid]' in rvw, 'single-save not clearing pending'
    assert 'bulkBusy' in rvw, 'bulk busy lock missing'
    assert 'st.pending[rid].tags = rowTags(rowEl)' in rvw, 'tag changes not synced into pending'
    assert 'ثبت دسته‌جمعی' in rvw, 'bulk save label missing'
    assert 'rev-ready' in css and 'rev-bulk-bar' in css, 'bulk bar CSS missing'

    # ۲.۲.۱ — ایمپورت بدون دسته + ارجاع به بازبینی فقط در ویرایش (درخواست کاربر)
    assert "! isset( $cat_data['category_id'] ) && TPP_Categories::any_category_defined() && 'import' !== $source" in svc, 'import auto-assign exemption missing (create)'
    assert "if ( ! $skip_required && 'import' !== $source && TPP_Categories::any_category_defined() )" in svc, 'import required-check exemption missing (create)'
    assert '۲.۲.۱ — دسته انتخاب نشده: به‌جای رد شدن ویرایش' in svc, 'update empty-category review-assign branch missing'
    assert "unset( $cat_data['category_id'] );" in svc, 'review-category no-op guard missing'
    assert imp.count('no_category') >= 2, 'import no_category counter missing'
    assert frm.count('catId || 0') >= 3, 'form category 0 semantics missing (3 payload spots)'
    assert 'catId || null' not in frm, 'old null category payload still present'
    assert "focusEl.classList.add('invalid')" not in frm, 'old blocking validation still present'
    assert 'به صف «بازبینی» ارجاع می‌شود' in frm, 'informative toast missing'
    assert 'no_category' in adm, 'import report banner not showing no-category count'
    assert '= %s =' % VER in rdm and 'سرویس‌های ایمپورت‌شده دیگر به صف بازبینی' in rdm, 'readme 2.2.1 changelog missing'

    # ۲.۳.۰ — ثبت به عنوان آدرس مستقل: تکی در فرم + دسته‌جمعی در تنظیمات (درخواست کاربر)
    assert 'function shared_addresses_stats' in svc, 'shared addresses stats missing'
    assert 'function detach_independent_address' in svc, 'single detach missing'
    assert 'function detach_all_independent_addresses' in svc, 'bulk detach missing'
    assert svc.count("'_address_independent'") >= 2, 'history pseudo key missing in services'
    assert "'address_id' => (int) $new_address_id" in svc, 'service not moved to copied address'
    assert 'tpp_service_detached_independent' in svc, 'detach action hook missing'
    assert "'services/(?P<id>\\d+)/detach-address'" in rst, 'detach route missing'
    assert 'function detach_service_address' in rst, 'detach handler missing'
    assert "'tools/shared-addresses'" in rst and "'tools/shared-addresses/detach'" in rst, 'shared-addresses tool routes missing'
    assert 'function tools_shared_addresses_count' in rst and 'function tools_shared_addresses_detach' in rst, 'tool handlers missing'
    assert "TPP_Backup::create( 'pre_indep_addr'" in rst, 'bulk detach auto-backup missing'
    assert 'services/{id}/detach-address' in rst and 'tools/shared-addresses/detach' in rst, 'endpoint docs entries missing'
    assert "'_address_independent' => 'ثبت به عنوان آدرس مستقل'" in rev, 'review audit label missing'
    assert "_address_independent: 'ثبت به عنوان آدرس مستقل'" in appjs, 'app pseudo label missing'
    assert 'detach-addr-btn' in frm and 'ثبت به عنوان آدرس مستقل' in frm, 'edit form detach button missing'
    assert 'bindSiblings(row)' in frm, 'bindSiblings not receiving row'
    assert "'services/' + row.id + '/detach-address'" in frm, 'form not calling detach endpoint'
    assert 'id="sa-count"' in adm and 'id="sa-run"' in adm and 'id="sa-restore"' in adm, 'settings convert card missing'
    assert 'tools/shared-addresses' in adm, 'settings card not calling endpoints'
    assert 'تبدیل سرویس‌های هم‌آدرس به مستقل' in adm, 'settings card title missing'
    assert 'pre_indep_addr' in adm, 'backup context label missing in backup list'
    assert '= %s =' % VER in rdm and 'ثبت به عنوان آدرس مستقل' in rdm and 'تبدیل سرویس‌های هم‌آدرس به مستقل' in rdm, 'readme 2.3.0 changelog missing'

    # ۲.۳.۱ — کپی کامل داده‌ها در رونوشت آدرس مستقل (رفع باگ از دست رفتن فیلدهای سفارشی — درخواست کاربر)
    assert 'function address_data_copy' in svc, 'address_data_copy helper missing'
    assert "'f_' === substr" not in svc, 'old f_ prefix filter still present in services'
    assert "'id', 'created_by', 'created_at', 'updated_at', 'version'" in svc, 'structural column skip list missing'
    assert svc.count('address_data_copy(') >= 3, 'copy helper not used in both detach paths'
    assert 'داده‌های بازنشسته' in rdm or 'ستون‌های بازنشسته' in rdm, 'readme full-copy wording missing'
    assert 'هیچ داده‌ای از دست نمی‌رود' in frm, 'form hint data-loss reassurance missing'
    assert '۲.۳.۱' in frm, 'form hint version marker missing'
    assert 'هیچ داده‌ای از دست نمی‌رود' in adm, 'settings card reassurance missing'
    assert '۲.۳.۱' in adm, 'settings card version marker missing'
    assert '= %s =' % VER in rdm and 'اصلاح از دست رفتن اطلاعات' in rdm and 'کپی کامل بدون استثنا' in rdm, 'readme 2.3.1 changelog missing'

    for out in OUT:
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for full, arc in files:
                z.write(full, arc)
    data = io.open(OUT[0], 'rb').read()
    md5 = hashlib.md5(data).hexdigest()
    print('files:', len(files))
    print('size :', len(data), 'bytes')
    print('md5  :', md5)
    for o in OUT:
        print('out  :', o, os.path.getsize(o), 'bytes')

if __name__ == '__main__':
    main()
