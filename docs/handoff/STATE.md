# STATE.md — وضعیت لحظه‌ای پروژه (به‌روز: 4 دی 1405 / 2025-12-25، v2.3.1 + بستهٔ انتقال)

> این فایل با هر تغییر «تمام‌شده» به‌روز می‌شود (اصل اول AGENTS.md بند ۰).
> تاریخ آخرین به‌روزرسانی و SHA مرجع را همیشه در همین سطر نگه دارید.

- **آخرین SHA روی main:** بستهٔ انتقال Task 30 روی main merge شده (شاخه `chore/ai-handoff`؛ زنجیرهٔ کامل در انتهای ورودی Task 30 در WORKLOG.md). آخرین کامیت «کد» پایدار: `1b0304f` = تگ `v2.3.1` — کامیت‌های بعدی آن فقط مستنداتی‌اند
- **آخرین Release:** v2.3.1 — «حفظ کامل اطلاعات در رونوشت آدرس مستقل»
- **وضعیت دروازه‌ها در آخرین انتشار:** node --check همهٔ JS ✓ / php_struct_check 32/33 (فقط false-positive همیشگی launcher.php) / test_sync_honesty 20/20 ✓ / بیلد 76 فایل، 1,703,351 بایت، MD5 `eedd50563afd2a5e2d66713276ef03b0`
- **working tree:** تمیز (فقط mode-noise محیطی که با فرمان بند ۴ AGENTS.md نرمال می‌شود)

## ۱. بک‌اند (PHP)

**وضعیت: پایدار و کامل.** ۳۰ کلاس در `includes/`؛ هیچ کلاس نیمه‌تمام یا TODO باز نیست.

| فایل | وظیفه | نکات حیاتی |
|---|---|---|
| `tpp-services.php` (151 خط) | بوت‌استرپ + محافظ کپی تکراری (1.12.1) | همهٔ کد داخل شرطِ «اولین بارگذاری» است تا redeclare نشود |
| `includes/class-tpp-rest.php` (~2836 خط) | همهٔ REST `tpp/v1` — `route_table()` واحد + `docs_catalog()` | مسیر جدید = هر دو جا (خط قرمز ۲ در AGENTS.md) |
| `includes/class-tpp-services.php` (~2001 خط) | CRUD سرویس، جستجو، آمار، تعارض‌ها، detach آدرس مستقل | `address_data_copy()` از 2.3.1 مرجع کپی کامل آدرس (نکته ۴۰ DEVELOPERS) |
| `includes/class-tpp-fields.php` | فیلدهای داینامیک، `orphan_columns`، `protected_columns` | ستون فیلد = نام‌کد slug خودش (همیشه `f_` نیست!) |
| `includes/class-tpp-import.php` | ایمپورت اکسل: preview/auto_map/تطبیق نرم دسته | `no_category` در گزارش (2.2.1) |
| `includes/class-tpp-review.php` | صف بازبینی + suggest_categories + سجل نصاب‌ها | `change_label()` برچسب‌های شبه-فیلد تاریخچه |
| `includes/class-tpp-install.php` | `maybe_upgrade()` — همهٔ مهاجرت‌های DB نسخه‌به‌نسخه | هر مهاجرت = شاخه + TPP_DB_VERSION جدید |
| `includes/class-tpp-backup.php` | پشتیبان کامل JSON + بازگردانی | زنجیرهٔ اطمینان عملیات گروهی (pre_db_update / pre_orphan_addr / pre_indep_addr) |
| `includes/class-tpp-ssl.php` | آینه‌سازی اسکیمای http/https (1.32.0) | `TPP_PLUGIN_URL` قبل از فیلترها ساخته می‌شود |
| `includes/class-tpp-xlsx-reader.php` | خواندن اکسل خالص-XML fallback (بدون XMLReader) | درس 1.31.0: وابستگی سخت ممنوع |
| بقیهٔ کلاس‌ها | db, settings, date, capabilities, history, activity, workreport, auth, sync, zip, export, numfix, pdf, pdf-report, tcpdf-doc, plugin, shortcode, sms, categories | — |

## ۲. فرانت‌اند (PWA)

**وضعیت: پایدار.** SPA فارسی RTL بدون فریمورک/بیلد؛ ۹ فایل JS (مجموع ~۱۱هزار خط) + `app.css` + `sw.js` + `manifest.json`.

| فایل | وظیفه | نکات |
|---|---|---|
| `pwa/assets/js/tpp-app.js` (~2304) | state، روتر hash، داشبورد، PSEUDO_FIELD_LABELS، بج شبکهٔ سه‌حالته | خط 12: `TPP.VERSION` |
| `pwa/assets/js/tpp-offline.js` (~1247) | IndexedDB، outbox، `flush()` صادقانه، detectTransport توکن‌دار | `api_down` state |
| `pwa/assets/js/tpp-views-form.js` (~1462) | فرم ثبت/ویرایش + کارت هم‌آدرس‌ها + دکمهٔ «ثبت به عنوان آدرس مستقل» | bindSiblings — درس onPick (رد شدن به تابع bind نه render) |
| `pwa/assets/js/tpp-views-admin.js` (~2984) | تنظیمات، ایمپورت، ابزارها، گزارش فعالیت، کارت تبدیل گروهی 2.3.0 | الگوی کارت ابزار: شمارش + اجرا با پشتیبان + بازگردانی |
| `pwa/assets/js/tpp-views-report.js` (~1270) | گزارش کار روزانه/بازه‌ای، تقویم شمسی، کپی HTML بولد/ایتالیک | groupItems بر اساس دسته |
| `pwa/assets/js/tpp-views-review.js` (~585) | صف بازبینی: پنل درجای دسته (2.1.3) + ثبت دسته‌جمعی (2.2.0) | `st.pending` خارج از DOM |
| `pwa/assets/js/tpp-views-api.js` (~279) | مرکز API + مستندات + توکن‌ها | — |
| `pwa/assets/js/idb.js` (113) | wrapper کوچک IndexedDB | — |
| `pwa/sw.js` | پیش‌کش؛ `SW_VERSION='tpp-vX.Y.Z'` + نگهبان 15ث ریلود (1.30.0) | فایل JS جدید = فهرست پیش‌کش |
| `pwa/index.html` | پوستهٔ SPA؛ ۹×`?v=` | bump نسخه همهٔ تگ‌ها |

## ۳. دیتابیس

۱۴ جدول `wp_tpp_*` (ثابت `TABLES` در `class-tpp-db.php`): `fields, addresses, services, history, op_log, sync_log, field_archives, sms_templates, sms_log, view_log, search_log, work_reports, categories, installer_changes`.

- مدل داده: `services.address_id → addresses.id` (چند سرویس می‌توانند یک آدرس مشترک داشته باشند)؛ فیلدهای سفارشی = **ستون فیزیکی روی جدول** با نام نام‌کد slug.
- `TPP_DB_VERSION == 2.3.1` (با نسخهٔ افزونه همگام). مهاجرت‌های مهم تاریخی: ستون `src_row` (1.26→1.27 عریض‌تر شد)، `resolved*` روی history (2.1.0)، حذف ستون‌های progress_* (2.0.1 ابزار 🧮).
- **پشتیبان‌ها**: `TPP_Backup::create(context)` پیش از هر عملیات گروهی؛ contextهای جاری: `pre_db_update`, `pre_orphan_addr`, `pre_indep_addr`, import/numfix/دستی.

## ۴. API

REST namespace `tpp/v1` با `route_table()` واحد در `class-tpp-rest.php`; احراز هویت سه‌روشه (توکن `X-TPP-Token` پیشنهادی، کوکی+nonce، admin-ajax relay). مستندات زنده: `GET api/docs` (+`?format=md`) و `API-DOCUMENTATION.md` (1322 خط؛ نسل از `docs_catalog`). مسیرهای فیچرهای اخیر: `about/changelog` (2.1.0)، `duplicates/conflicts[.../resolve]` (2.1.0)، `review/suggest` (2.0.1)، `review/queue?page/per_page` (2.1.3)، `services/{id}/detach-address` + `tools/shared-addresses[/detach]` (2.3.0/2.3.1).

## ۵. ناسازگاری‌ها / بدهی‌های شناخته‌شده (شفافیت کامل)

این‌ها خطا نیستند که همین حالا فیکس شوند؛ مدل بعدی باید **بداند** و فقط با تصمیم آگاهانه دست بزند:

1. **`$tpp_this_version` خط ۳۲ `tpp-services.php` از v2.2.0 به بعد بروز نشده و هنوز `'2.1.3'` است.** نقطهٔ ۲ قاعدهٔ ۸+۱ نقطه‌ای است اما sedهای نسخه‌بندی فقط TPP_VERSION/TPP_DB_VERSION را می‌گرفتند و این متغیر محلی جا ماند. اثر عملی: فقط در سناریوی «دو کپی هم‌زمان افزونه فعال» (محافظ 1.12.1) ممکن است نسخهٔ جدید (2.2.0+) توسط کپی قدیمی‌تر (که TPP_VERSION بالاتری دارد) در حالت منفی ارزیابی شود؛ ریسک عملی کم اما واقعی. **گام اصلاح پیشنهادی:** در اولین نسخه (مثلاً v2.3.2) این خط به نسخهٔ جاری بامپ شود + assertion جدید در build_zip که `tpp_this_version == VER` — و در CHANGELOG ذکر شود. تا آن موقع دست نزنید.
2. **`README.md` خط 5 نسخه را `1.20.0` نشان می‌دهد** (کهنه) و در بخش امکانات هنوز «پیشرفت دایری» را تبلیغ می‌کند که در 2.0.1 به‌طور کامل حذف شد. این بستهٔ انتقال همین حالا جدول مستندات را به README اضافه می‌کند و این دو مورد را اصلاح می‌کند (بند تغییرات همین Task).
3. **تناقض کوچک عنوان DEVELOPERS**: عنوان فایل «نسخه ۴۰ نکته» است؛ نکات واقعاً تا ۴۰ شماره خورده‌اند اما یادداشت ۴۱ همین Task اضافه می‌شود — شماره‌گذاری پیوسته ادامه یابد.
4. **launcher.php false-positive همیشگی در php_struct_check** — سند all-HTML است؛ خطای «may be truncated» طبیعی است، رفع نشود.
5. **آدرس‌های یتیم قدیمی (پیش از 1.28.0)** عمداً دست‌نخورده‌اند؛ ابزار پاک‌سازی 1.29.0 برای آن‌هاست (با پشتیبان).
6. **رونوشت‌های آدرسِ ساخته‌شده با 2.3.0** (قبل از فیکس 2.3.1) ممکن است فیلدهای سفارشیِ بدون پیشوند `f_` را خالی داشته باشند؛ دادهٔ اصلی در آدرس مبدأ سالم است. ابزار تکمیل خودکار در صورت درخواست کاربر قابل افزودن است (پیشنهاد شده، درخواست نشده).
7. **جفت فایل zip در هر Release** (نسخه‌دار + نام ثابت) — تصمیم قطعی کاربر (Task 14)؛ هرگز حذف نشود.

## ۶. کارهای تمام‌شده (خلاصهٔ ۵۰ نسخه)

سیر کامل در `docs/handoff/WORKLOG.md` (Task 1–30) و changelog کامل در `readme.txt` (۴۹+ ورودی از 1.11.0 تا 2.3.1). نقاط عطف: 1.20.0 ورود کد کامل کاربر؛ 1.21.x کامبو آجاکسی/تقویم‌ها؛ 1.27 گزارش کار ادغامی؛ 1.28–1.29 حذف/پاک‌سازی آدرس یتیم؛ 1.30 گزارش گروه‌بندی‌شده + PWA update؛ 1.31 ایمپورت مقاوم؛ 1.32.x مقاوم‌سازی SSL + صداقت همگام‌سازی؛ 2.0.1 حذف دایری؛ 2.1.0 changelog داشبورد + تعارض‌ها؛ 2.1.3–2.2.x بازطراحی بازبینی؛ 2.3.0 آدرس مستقل؛ **2.3.1 کپی کامل داده در رونوشت (آخرین)**.

## ۷. گام بعدی دقیق (وقتی مدل بعدی شروع کرد)

**هیچ کار نیمه‌تمامی در working tree نیست.** دو مسیر پیش روی مدل بعدی:

1. **پاسخ به درخواست بعدی کاربر** — چرخهٔ استاندارد: ریشه‌یابی → تغییر + گارد → دروازه‌ها (node --check / php_struct_check / test_sync_honesty) → بامپ ۸+۱ نقطه (شامل `$tpp_this_version`!) → DEVELOPERS نکتهٔ بعدی + changelog + یادداشت Release فارسی → zip (کپی build_zip با assertionهای تازه) → کامیت → انتشار → تأیید API → به‌روزرسانی این فایل + WORKLOG + اعلام فایل‌های مستنداتی.
2. **اصلاح بدهی شناخته‌شدهٔ بند ۵-۱** (`$tpp_this_version`) به‌عنوان v2.3.2 در اولین فرصت — پیشنهاد شده، هنوز از کاربر تأیید نگرفته؛ در اولین گفتگو مطرح شود.

مرجع پرسش‌های «چرا این‌طوری؟»: `docs/handoff/DECISIONS.md` (تصمیم‌ها) و `docs/handoff/CHAT_DIGEST.md` (سیر گفتگوها).
