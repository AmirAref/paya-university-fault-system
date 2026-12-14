# سامانه مدیریت و گزارش خرابی دانشگاهی

**نام تیم:** پایا  

**اعضای تیم:**
- امیرحسن عارف اصل
- ارشیا همتی‌زاده
- رضا آدوسی

---

## مسئله پروژه

در محیط دانشگاه، دانشجویان، اساتید و کارکنان معمولاً خرابی‌های کلاس‌ها، آزمایشگاه‌ها، خوابگاه‌ها، آسانسورها، سیستم‌های تهویه، پروژکتورها، برق و سایر تجهیزات را از طریق تماس تلفنی، پیام یا مراجعه حضوری به بخش تأسیسات گزارش می‌دهند. پیگیری وضعیت گزارش‌ها سخت است، اولویت‌بندی شفاف نیست و تاریخچهٔ خرابی‌ها به‌صورت متمرکز ثبت نمی‌شود.

این سامانه با هدف ثبت گزارش، بررسی و اولویت‌بندی، تخصیص تعمیرکار، پیگیری وضعیت و تأیید رفع خرابی طراحی می‌شود. کاربران اصلی شامل دانشجویان و اساتید (گزارش‌دهنده)، کارکنان بخش تأسیسات/مدیریت ساختمان و تعمیرکاران هستند.

---

## محل مستندات

| مستند | مسیر فایل | توضیح کوتاه | تهیه‌کننده | بازبین |
|-------|-----------|-------------|----------|--------|
| سند User Stories | [`docs/analysis/user-story.md`](docs/analysis/user-story.md) | شناسایی بازیگران و ۱۷ داستان کاربر | امیرحسن عارف اصل | ارشیا همتی‌زاده |
| سند نیازمندی‌ها | [`docs/analysis/requirements-specification.md`](docs/analysis/requirements-specification.md) | نیازمندی‌های کارکردی و غیرکارکردی (`FR`/`NFR`) | رضا آدوسی | امیرحسن عارف اصل |
| نمودار Activity | [`docs/analysis/activity.md`](docs/analysis/activity.md) | مدل‌سازی جریان کامل فرایند گزارش تا رفع خرابی (`AD-01`–`AD-06`) | ارشیا همتی‌زاده | رضا آدوسی |
| نمودار Class | [`docs/analysis/class-diagram.md`](docs/analysis/class-diagram.md) | مدل دامنه و ساختار کلاس‌های اصلی (`CD-01`) | ارشیا همتی‌زاده | امیرحسن عارف اصل |
| Issueها و سناریوهای Gherkin | [`docs/github-issues.md`](docs/github-issues.md) و [`features/`](features/) | معیارهای پذیرش داستان‌ها و سناریوهای رفتاری | امیرحسن عارف اصل | تیم |
| معماری نرم‌افزار | [`docs/design/software-architecture.md`](docs/design/software-architecture.md) | معماری ماژولار لایه‌ای، نمودارهای Sequence و ADRها | ارشیا همتی‌زاده | رضا آدوسی |
| مدل داده | [`docs/design/data-model.md`](docs/design/data-model.md) | ERD، جداول، محدودیت‌ها، ماشین حالت و DDL مرجع | ارشیا همتی‌زاده | رضا آدوسی |
| طرح اولیه رابط کاربری | [`docs/design/ui-wireframes.md`](docs/design/ui-wireframes.md) | وایرفریم صفحات `SCR-01` تا `SCR-12` و ناوبری نقش‌محور | ارشیا همتی‌زاده، رضا آدوسی | امیرحسن عارف اصل |
| روش تحقیق و منابع | [`docs/research-and-sources.md`](docs/research-and-sources.md) | چارچوب تحلیل، استانداردها و منابع فنی | همه اعضا | - |

---

## راه‌اندازی، اجرا و آزمون

### ۱. نصب وابستگی‌ها
```bash
uv sync
```

### ۲. اجرای برنامه
```bash
uv run fastapi dev src/main.py
```
پس از اجرا، مستندات تعاملی API در نشانی `http://127.0.0.1:8000/docs` در دسترس است. در محیط توسعه (`dev`) حساب‌های نمونه زیر به‌صورت خودکار ساخته می‌شوند (رمز عبور مشترک: `PayaPassword123!`):
- `student1`، `student2` (`STUDENT`)
- `prof1` (`PROFESSOR`)
- `staff1` (`FACILITIES_STAFF`)
- `tech1` (`TECHNICIAN`)
- `manager1` (`MANAGER`)

قابلیت‌های پیاده‌سازی‌شده در این مرحله:
- `POST /login/access-token` و `GET /users/me`: ورود با نام کاربری و دریافت توکن JWT (`US-15`)
- `POST /reports`: ثبت گزارش خرابی توسط دانشجو یا استاد با اعتبارسنجی فیلدها و ثبت تاریخچه (`US-01`)
- `GET /reports/me` و `GET /reports/{report_no}`: مشاهده گزارش‌های ثبت‌شده با کنترل دسترسی (`US-03`)

### ۳. اجرای تست‌ها و بررسی کیفیت کد
```bash
uv run pytest -v
uv run ruff check src tests
uv run pyright
```

### ۴. محل ذخیرهٔ داده‌ها و مشاهدهٔ مستقیم پایگاه‌داده
داده‌های برنامه در فایل SQLite به مسیر زیر ذخیره می‌شوند:
- `data/paya.db`

برای مشاهدهٔ مستقیم داده‌های ذخیره‌شده پس از بسته شدن برنامه می‌توان از ابزارهایی مانند **DB Browser for SQLite** یا خط فرمان `sqlite3` استفاده کرد:
```bash
sqlite3 data/paya.db "SELECT id, report_no, title, equipment_type, status, location_text FROM fault_reports;"
sqlite3 data/paya.db "SELECT id, report_id, action_code, actor_id, occurred_at FROM report_history;"
```

---

## نحوه همکاری

هر عضو تیم با اکانت شخصی خود محتوا را اضافه یا اصلاح می‌کند تا تاریخچه Commitها نشان‌دهندهٔ سهم هر نفر باشد.

برای جزئیات بیشتر درباره نحوهٔ کار با برنچ‌ها و Pull Request، [راهنمای همکاری (CONTRIBUTING.md)](CONTRIBUTING.md) را ببینید.
