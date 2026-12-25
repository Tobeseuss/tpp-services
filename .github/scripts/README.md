# .github/scripts — آینهٔ ابزارهای عملیاتی پروژه

> این پوشه آینهٔ پایدارِ (روی گیت‌هاب) ابزارهای کاریِ سندباکس است. نسخهٔ کاری/جاری همین اسکریپت‌ها در
> بوم سندباکس `/home/z/my-project/scripts/` زندگی می‌کند (همان‌جا اجرا می‌شوند — مسیرهای مطلق داخلشان
> به همان بوم اشاره دارد). این آینه برای بقا و انتقال است؛ **درصورت اختلاف، نسخهٔ سندباکسِ در حال اجرا جلوتر است،
> پس پس از هر تغییر ابزار، آینه را هم به‌روز کنید** (اصل اول AGENTS.md).

## ایندکس

| اسکریپت | نقش | طرز استفاده |
|---|---|---|
| `github_release.py` | انتشار GitHub Release: اعتبارسنجی توکن → push خودکار main (اگر `--repo-path` بدهید) → ساخت Release + آپلود assetها | `python3 github_release.py --token <TOKEN> --repo-path <repo> --tag vX.Y.Z --latest true --name "..." --notes <file.md> --asset <zip> --asset <zip>` — ⚠️ فقط **بعد از کامیت** اجرا شود (قاعدهٔ J در DECISIONS.md) |
| `php_struct_check.py` | لینت ساختاری PHP بدون نیاز به PHP CLI (بررسی توازس براس‌ها/کلاس/توابع) | `python3 php_struct_check.py .` از داخل ریشهٔ مخزن پلاگین — انتظار: فقط `admin/views/launcher.php` false-positive |
| `test_sync_honesty.js` | تست رفتاری موتور آفلاین/همگام‌سازی (۲۰ assertion با شبیه‌سازی محیط مرورگر) | `node test_sync_honesty.js` — مسیر داخل فایل به سندباکس اشاره دارد؛ در محیط دیگر مسیر `require` را اصلاح کنید |
| `build_zip_v231.py` | الگوی بیلد zip نسخه‌دار + ده‌ها assertion محتوایی (قفل صحت کد/نسخه/مستندات) | کپی کنید، `VER` و assertionهای نسخهٔ جدید را بدهید: `python3 build_zip_vXXX.py` → دو zip در `download/` |
| `ensure_token.sh` | بازیابی توکن گیت‌هاب از ۴ مکان پشتیبان سندباکس (فایل اصلی/دو bak/git-config) | `bash ensure_token.sh` ابتدای هر جلسه — مقدار توکن هرگز داخل این مخزن نیست |
| `jdate.py` | تاریخ شمسی امروز (برای سربرگ ورودی‌های WORKLOG) | `python3 jdate.py` |
| `release_notes_v230.md` / `release_notes_v231.md` | الگوی یادداشت انتشار فارسی (قاعدهٔ ۸: منبع کارت changelog داشبورد) | نمونه برای نوشتن یادداشت نسخه‌های بعدی — بدون لینک github.com |

## نکتهٔ امنیتی

هیچ فایلی در این پوشه نباید توکن/کلید/رمز داشته باشد؛ توکن گیت‌هاب فقط در فایل‌های ۶۰۰ **بیرون از مخزن** یا
کلید git-config محلی (`tpp.github-token`) زندگی می‌کند. remote URL همیشه بدون توکن است (تصمیم O در DECISIONS.md).
