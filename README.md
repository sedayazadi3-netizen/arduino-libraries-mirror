Mirror of top 2000 Arduino libraries for Iranian users
این نسخه از README.md را می‌توانید مستقیم جایگزین فایل قبلی کنید. لحن انگلیسی و فارسی طبیعی و غیررباتیک است و برای جستجوی گوگل (SEO) هم کلمات کلیدی مثل «مشکل آردوینو IDE»، «تحریم»، «پروکسی» و «میرور بردها» را پوشش می‌دهد:

```markdown
# Arduino Libraries Mirror

A simple, automated mirror for the most popular Arduino libraries, built for people who keep hitting download issues, timeouts, or blocked connections when using the Arduino IDE.

## Why this exists

Downloading libraries through Arduino Library Manager can be frustrating when `downloads.arduino.cc` is slow or unreachable. This repository mirrors around 2,000 frequently used libraries and hosts them as GitHub Release assets, so the Arduino IDE can install them from a reliable source.

## How it works

- Every Sunday (and on manual runs), `build_library_mirror.py` fetches the official `library_index.json`.
- It picks the latest version of the selected libraries (ESP and AVR groups).
- Files are downloaded, verified by checksum, and uploaded to two separate releases to stay within GitHub's 1,000-asset-per-release limit:
  - `libraries-mirror-esp`
  - `libraries-mirror-avr`
- A rewritten `library_index.json` is committed to `main` with URLs pointing to those releases.

## Setup in Arduino IDE

1. Find your `arduino-cli.yaml` file:
   - Windows: `%LOCALAPPDATA%\Arduino15\arduino-cli.yaml`
   - macOS: `~/Library/Arduino15/arduino-cli.yaml`
   - Linux: `~/.arduino15/arduino-cli.yaml`

2. Add this under the `library` section:

```yaml
library:
  index_url: https://raw.githubusercontent.com/sedayazadi3-netizen/arduino-libraries-mirror/main/library_index.json
```

3. Restart the Arduino IDE and open Sketch → Include Library → Manage Libraries.

Or simply run the helper script included in this repository (apply-mirror.bat on Windows, apply-mirror.sh on Linux/macOS) — it updates the config automatically.

Repository layout

```
.github/workflows/mirror.yml   # GitHub Actions workflow
build_library_mirror.py        # Mirror builder
apply-mirror.bat               # Windows config helper
apply-mirror.sh                # Linux/macOS config helper
library_index.json             # Generated library index
meta/stats.json                # Last run statistics
```

Boards mirror (coming soon)

This repo only covers libraries. A second repository for board packages (AVR, ESP32, SAMD, etc.) is being prepared and will be linked here once ready. It will also ship with .bat / .sh helpers to switch the mirror configuration without manual edits.

Notes

· The mirror is regenerated weekly, so brand-new library releases may take a few days to appear.
· Checksums are verified before upload; failed files are retried and reported in meta/stats.json.
· If GitHub rate limits become an issue, increase the sleep delay between upload batches in the workflow.

---

فارسی

آینه کتابخانه‌های آردوینو

اگر هنگام کار با Arduino IDE و نصب کتابخانه‌ها مدام با قطعی، کندی یا خطای دانلود از downloads.arduino.cc روبه‌رو می‌شوید، این مخزن برای همین ساخته شده است. حدود ۲۰۰۰ کتابخانه پرکاربرد آردوینو به‌صورت خودکار آینه می‌شوند و به‌عنوان فایل‌های Release در گیت‌هاب قرار می‌گیرند تا Arduino IDE بتواند بدون دردسر آن‌ها را نصب کند.

مشکل در اجرا و نصب Arduino IDE؟

مشکل اصلی معمولاً از دسترسی نداشتن یا کند بودن سرور اصلی آردوینو است، نه خود IDE. این مخزن library_index.json را بازنویسی می‌کند تا آدرس دانلود کتابخانه‌ها به Releaseهای همین مخزن اشاره کند. نتیجه: نصب کتابخانه‌ها روی اینترنت‌های محدود یا کند هم انجام می‌شود.

چطور تنظیم کنم؟

1. مسیر فایل arduino-cli.yaml را پیدا کنید:
   · ویندوز: %LOCALAPPDATA%\Arduino15\arduino-cli.yaml
   · مک: ~/Library/Arduino15/arduino-cli.yaml
   · لینوکس: ~/.arduino15/arduino-cli.yaml
2. زیر بخش library این خط را اضافه کنید:

```yaml
library:
  index_url: https://raw.githubusercontent.com/sedayazadi3-netizen/arduino-libraries-mirror/main/library_index.json
```

3. Arduino IDE را ببندید و دوباره باز کنید، سپس از مسیر Sketch → Include Library → Manage Libraries کتابخانه موردنظر را نصب کنید.

اگر حوصله ویرایش دستی ندارید، داخل مخزن یک اسکریپت کمکی گذاشته شده (apply-mirror.bat برای ویندوز و apply-mirror.sh برای لینوکس/مک). کافی است آن را اجرا کنید تا کانفیگ به‌صورت خودکار عوض شود.

مخزن بردها (به‌زودی)

این مخزن فقط کتابخانه‌ها را پوشش می‌دهد. یک مخزن جداگانه برای بسته‌های برد (AVR، ESP32، SAMD و…) هم در حال آماده‌سازی است و پس از آماده شدن، لینکش در همین صفحه قرار می‌گیرد. برای آن مخزن هم اسکریپت‌های .bat و .sh گذاشته می‌شود تا با یک کلیک تنظیمات میرور عوض شود و دیگر لازم نباشد کسی دستی فایل کانفیگ را ویرایش کند.

چند نکته

· آینه هفته‌ای یک‌بار به‌روز می‌شود؛ ممکن است نسخه‌های تازه چند روز دیرتر بیایند.
· سلامت فایل‌ها با checksum بررسی می‌شود و گزارش اجرای آخر در meta/stats.json ذخیره می‌شود.
· اگر گیت‌هاب محدودیت نرخ درخواست داد، مقدار sleep بین دسته‌های آپلود در workflow را بیشتر کنید.

ساختار مخزن

```
.github/workflows/mirror.yml   # ورک‌فلو گیت‌هاب اکشنز
build_library_mirror.py        # اسکریپت ساخت آینه
apply-mirror.bat               # تنظیم خودکار در ویندوز
apply-mirror.sh                # تنظیم خودکار در لینوکس/مک
library_index.json             # ایندکس تولیدشده کتابخانه‌ها
meta/stats.json                # آمار آخرین اجرا
```

```

---
