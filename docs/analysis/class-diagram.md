# نمودار کلاس (Class Diagram) – سامانه مدیریت و گزارش خرابی دانشگاهی

**تهیه‌کننده:** ارشیا همتی‌زاده  
**بازبین:** امیرحسن عارف اصل  
**آخرین به‌روزرسانی:** ۱۴۰۵/۰۸/۱۸

---

## مقدمه

این سند نمودار کلاس سامانهٔ مدیریت و گزارش خرابی دانشگاهی را بر اساس مستندات موجود در مخزن ارائه می‌دهد. 

> **نکته:** این نمودار یک **مدل دامنه (Domain Model)** در سطح تحلیل است و کلاس‌های فنی زیرساختی مانند Repository و Controller را شامل نمی‌شود. برای مشاهدهٔ نگاشت ذخیره‌سازی و جداول، به [`data-model.md`](../design/data-model.md) مراجعه کنید.

## ۱. بازیگران و نقش‌ها در نمودار

| بازیگر | کلاس متناظر | مستند مرجع |
|---|---|---|
| کاربر سیستم | `User` | FR-01، FR-02، US-15، AD-01 |
| گزارش‌دهنده | `Reporter` (انتزاعی) | requirements §۲ |
| دانشجو | `Student` | US-01 تا US-05، AD-02 |
| استاد | `Professor` | US-02 تا US-05، AD-02 |
| کارمند تأسیسات | `FacilitiesStaff` | FR-06 تا FR-09، FR-11، FR-16، FR-17، US-06 تا US-10، US-17، AD-03 |
| تعمیرکار | `Technician` | FR-10 تا FR-13، US-11 تا US-14، AD-04 |
| مدیر | `Manager` | FR-17، US-17، AD-03 |

## ۲. نمودار کلاس

```mermaid
classDiagram
    direction LR

    class User["کاربر سیستم"] {
        +String نام_کاربری
        +String رمز_عبور_هش‌شده
        +Boolean فعال
        +ورود(نام_کاربری, رمز_عبور) Boolean
        +خروج() void
        +بررسی_دسترسی(عملیات) Boolean
    }

    class Reporter["گزارش‌دهنده"] {
        <<abstract>>
        +ثبت_گزارش(عنوان, توضیحات, محل, نوع_تجهیز) FaultReport
        +افزودن_اطلاعات_تکمیلی(گزارش, محتوا) void
        +مشاهده_گزارش‌های_خود() List
        +مشاهده_تاریخچه(گزارش) List
        +تأیید_تعمیر(گزارش) void
        +رد_تعمیر(گزارش, دلیل) void
    }

    class Student["دانشجو"]
    class Professor["استاد"]

    class FacilitiesStaff["کارمند تأسیسات"] {
        +بررسی_گزارش‌ها(فیلتر) List
        +تعیین_اولویت(گزارش, اولویت) void
        +تخصیص_تعمیرکار(گزارش, تعمیرکار) Assignment
        +تغییر_وضعیت(گزارش, وضعیت) void
        +مشاهده_تاریخچه(گزارش) List
        +مشاهده_داشبورد() Dashboard
    }

    class Technician["تعمیرکار"] {
        +مشاهده_مأموریت‌ها() List
        +شروع_تعمیر(گزارش) void
        +ثبت_نتیجه_تعمیر(گزارش, توضیحات) RepairResult
        +درخواست_اطلاعات(گزارش, توضیحات) InfoRequest
    }

    class Manager["مدیر"] {
        +مشاهده_داشبورد_مدیریتی() Dashboard
    }

    class FaultReport["گزارش خرابی"] {
        +String شناسه
        +String شماره_گزارش
        +String عنوان
        +String توضیحات
        +String محل_خرابی
        +ReportStatus وضعیت
        +Priority اولویت
        +DateTime تاریخ_ثبت
        +DateTime تاریخ_به‌روزرسانی
        +DateTime تاریخ_بسته_شدن
        +اعتبارسنجی() Boolean
        +تغییر_وضعیت(وضعیت_جدید) void
        +بستن() void
        +افزودن_رویداد(اقدام, انجام‌دهنده) void
    }

    class ReportStatus["وضعیت گزارش"] {
        <<enumeration>>
        ثبت‌شده
        ارجاع‌شده
        در_حال_تعمیر
        نیازمند_اطلاعات_تکمیلی
        تعمیر_انجام‌شده
        نیازمند_پیگیری
        بسته‌شده
    }

    class Priority["اولویت"] {
        <<enumeration>>
        کم
        متوسط
        زیاد
        فوری
    }

    class EquipmentType["نوع تجهیز"] {
        <<enumeration>>
        روشنایی
        تهویه
        آسانسور
        برق
        پروژکتور
        لوله‌کشی
        سایر
    }

    class Assignment["تخصیص تعمیرکار"] {
        +DateTime تاریخ_تخصیص
        +String وضعیت
    }

    class RepairResult["نتیجه تعمیر"] {
        +String توضیحات
        +String تصویر_اختیاری
        +DateTime تاریخ_ثبت
    }

    class ReporterFeedback["بازخورد گزارش‌دهنده"] {
        +Boolean تأیید_شده
        +String دلیل_رد
        +DateTime تاریخ
        +اعتبارسنجی_دلیل() Boolean
    }

    class SupplementaryInfo["اطلاعات تکمیلی"] {
        +String نوع
        +String محتوا
        +DateTime تاریخ
    }

    class InfoRequest["درخواست اطلاعات تکمیلی"] {
        +String توضیحات
        +DateTime تاریخ
        +Boolean پاسخ_داده_شده
    }

    class ReportHistoryEntry["رویداد تاریخچه"] {
        +String اقدام
        +String توضیحات
        +DateTime تاریخ
    }

    class Notification["اعلان"] {
        +String رویداد
        +String کانال
        +DateTime تاریخ
        +Boolean خوانده_شده
    }

    class Dashboard["داشبورد مدیریتی"] {
        <<read model>>
        +int تعداد_کل_گزارش‌ها
        +int تعداد_گزارش‌های_باز
        +int تعداد_درخواست‌های_فوری
        +Map توزیع_بر_اساس_وضعیت
        +محاسبه_آمار() void
    }

    class AuthService["سرویس احراز هویت"] {
        <<service>>
        +اعتبارسنجی(نام_کاربری, رمز_عبور) Boolean
    }

    User <|-- Reporter
    Reporter <|-- Student
    Reporter <|-- Professor
    User <|-- FacilitiesStaff
    User <|-- Technician
    User <|-- Manager

    Reporter "1" --> "*" FaultReport : ثبت_می‌کند
    FaultReport "*" --> "1" EquipmentType : نوع_تجهیز
    FaultReport "1" --> "1" ReportStatus : وضعیت
    FaultReport "1" --> "0..1" Priority : اولویت

    FaultReport "1" *-- "*" SupplementaryInfo : اطلاعات_تکمیلی
    SupplementaryInfo "*" --> "1" Reporter : ارائه‌دهنده
    InfoRequest "1" --> "0..1" SupplementaryInfo : پاسخ

    FaultReport "1" *-- "*" InfoRequest : درخواست‌ها
    InfoRequest "*" --> "1" User : درخواست‌دهنده

    FaultReport "1" *-- "*" Assignment : تخصیص‌ها
    Assignment "*" --> "1" Technician : تعمیرکار
    Assignment "*" --> "1" FacilitiesStaff : تخصیص‌دهنده

    FaultReport "1" *-- "*" RepairResult : نتایج_تعمیر
    RepairResult "*" --> "1" Technician : ثبت‌کننده

    FaultReport "1" *-- "*" ReporterFeedback : بازخوردها
    ReporterFeedback "*" --> "1" Reporter : تأییدکننده
    ReporterFeedback "*" --> "0..1" RepairResult : درباره_نتیجه

    FaultReport "1" *-- "*" ReportHistoryEntry : تاریخچه
    ReportHistoryEntry "*" --> "0..1" User : انجام‌دهنده

    Notification "*" --> "1" User : گیرنده
    Notification "*" --> "1" FaultReport : مربوط_به

    FacilitiesStaff ..> Dashboard : مشاهده
    Manager ..> Dashboard : مشاهده
    Dashboard ..> FaultReport : محاسبه_از
    User ..> AuthService : احراز_هویت

    note for Manager "طبق FR-17 و US-17 فقط «مشاهده داشبورد» برای مدیر ذکر شده؛ سطح دسترسی کامل او پرسش باز ۹ در activity.md است."
    note for Priority "۴ سطح فعلی از US-07 گرفته شده، اما معیار دقیق هر سطح هنوز تعیین نشده است (پرسش باز ۳)."
    note for ReportStatus "فهرست ۷ وضعیت رسمی و انتقال‌های مجاز در US-09 و data-model.md هم‌تراز شده‌اند. «باز» به‌معنای غیربسته‌شده است."
    note for Assignment "هر گزارش در هر لحظه حداکثر به یک تعمیرکار فعال تخصیص می‌یابد (US-08)."
    note for InfoRequest "تعمیرکار (در حین تعمیر) و تأسیسات (هنگام بررسی) درخواست اطلاعات می‌دهند و گزارش‌دهنده پاسخ می‌دهد (US-04، US-14)."
    note for ReporterFeedback "دلیل رد اجباری است (US-05.feature). تأیید فقط توسط گزارش‌دهنده همان گزارش و فقط در وضعیت «تعمیر انجام‌شده» مجاز است."
    note for FaultReport "عنوان حداکثر ۱۵۰ کاراکتر؛ محل خرابی متن یک‌تکه تا ۲۵۵ کاراکتر (US-01.feature). وضعیت اولیه: ثبت‌شده."
    note for AuthService "از سناریوی «سرویس احراز هویت در دسترس نیست» در US-15.feature. بازیابی رمز و قفل حساب (پرسش باز ۱۰) مشخص نشده."
```

## ۳. جدول ردیابی (Traceability)

| عنصر نمودار | نوع | مستند مرجع |
|---|---|---|
| `User` / کاربر سیستم | کلاس | FR-01، FR-02، US-15، AD-01؛ activity §۱ |
| `Reporter` / گزارش‌دهنده | کلاس انتزاعی | requirements §۲ («گزارش‌دهنده = دانشجو یا استاد»)، US-01 تا US-05، AD-02، AD-05 |
| `Student` / دانشجو | کلاس | US-01، US-03، US-04، US-05، AD-02 |
| `Professor` / استاد | کلاس | US-02، US-03، US-04، US-05، AD-02 |
| `FacilitiesStaff` / کارمند تأسیسات | کلاس | FR-06 تا FR-09، FR-11، FR-16، FR-17، US-06 تا US-10، US-17، AD-03 |
| `Technician` / تعمیرکار | کلاس | FR-10 تا FR-13، US-11 تا US-14، AD-04 |
| `Manager` / مدیر | کلاس | FR-17، US-17، AD-03؛ activity §۱ |
| `FaultReport` / گزارش خرابی | کلاس | FR-03 تا FR-05، FR-11، FR-14 تا FR-16، US-01 تا US-05، US-09، US-10، AD-02 تا AD-06 |
| `ReportStatus` / وضعیت گزارش | enum | US-01، US-03، US-05، US-09، US-12، US-14، `US-05.feature` |
| `Priority` / اولویت | enum | FR-07، US-07، AD-03؛ معیار سطوح: پرسش باز ۳ |
| `FaultReport.محل_خرابی` | ویژگی متنی | FR-03، `US-01.feature`، تصمیم D2 در `data-model.md` |
| `EquipmentType` / نوع تجهیز | enum | FR-03، US-01 (شامل `لوله‌کشی`)، `README.md` |
| `Assignment` / تخصیص تعمیرکار | کلاس | FR-09، US-08، US-11، AD-03، AD-04 |
| `RepairResult` / نتیجه تعمیر | کلاس | FR-12، US-13 (شامل تصویر اختیاری)، AD-04 |
| `ReporterFeedback` / بازخورد گزارش‌دهنده | کلاس | FR-14، US-05، AD-05، US-05.feature |
| `SupplementaryInfo` / اطلاعات تکمیلی | کلاس | FR-04، US-04، US-14، AD-02، AD-04 |
| `InfoRequest` / درخواست اطلاعات | کلاس | FR-13، US-14، AD-04 |
| `ReportHistoryEntry` / تاریخچه | کلاس | FR-16، US-03، US-05، US-10، AD-03 |
| `Notification` / اعلان | کلاس | FR-15، US-16، AD-04 |
| `Dashboard` / داشبورد | کلاس (Read Model) | FR-17، US-17، AD-03 |
| `AuthService` / سرویس احراز هویت | سرویس خارجی | US-15.feature: «سرویس احراز هویت در دسترس نیست» |

## ۴. محدودیت‌های اعمال‌شده از فایل‌های Feature

| محدودیت | منبع | محل بازتاب در نمودار |
|---|---|---|
| عنوان حداکثر ۱۵۰ کاراکتر | US-01.feature | `note for FaultReport` |
| عنوان، توضیحات، محل، نوع تجهیز اجباری‌اند | US-01.feature | `FaultReport.اعتبارسنجی()` + note |
| وضعیت اولیه «ثبت‌شده» | US-01.feature | `ReportStatus` + note |
| دلیل رد بازخورد اجباری است | US-05.feature | `ReporterFeedback.دلیل_رد` + `اعتبارسنجی_دلیل()` |
| تأیید فقط توسط گزارش‌دهنده همان گزارش | US-05.feature | رابطه `ReporterFeedback --> Reporter` + note |
| تأیید فقط در وضعیت «تعمیر انجام‌شده» | US-05.feature | `note for ReporterFeedback` |
| تأیید دوباره نباید وضعیت را دوباره تغییر دهد (Idempotent) | US-05.feature | `note for ReporterFeedback` |
| کنترل دسترسی مبتنی بر نقش و جلوگیری از دسترسی مستقیم به صفحات نقش دیگر | US-15.feature | `User.بررسی_دسترسی()` + ارث‌بری نقش‌ها |
| پیام خطای ورود نباید مشخص کند کدام فیلد اشتباه است | US-15.feature | `User.ورود()` + `note for AuthService` |

## ۵. نکات و پرسش‌های باز

موارد هم‌ترازشده با تصمیم‌های پروژه در نمودار اعمال شده‌اند؛ پرسش‌های باز باقی‌مانده عبارت‌اند از:

1. **معیارهای دقیق سطوح اولویت** — پرسش باز ۳ در [`activity.md`](activity.md).
2. **رد گزارش تکراری یا نامعتبر توسط تأسیسات** — پرسش باز ۲ در [`activity.md`](activity.md).
3. **کانال‌های تکمیلی اعلان (پیامک یا ایمیل)** — پرسش باز ۸ در [`activity.md`](activity.md) و بخش پرسش‌های باز [`requirements-specification.md`](requirements-specification.md).
4. **سطح دسترسی کامل مدیر فراتر از داشبورد** — پرسش باز ۹ در [`activity.md`](activity.md).
5. **دامنه فضاها: فقط آموزشی/عمومی یا شامل خوابگاه و اداری** — بخش پرسش‌های باز [`requirements-specification.md`](requirements-specification.md). اگر در آینده دامنه گسترش یابد، `محل_خرابی` می‌تواند به موجودیت مجزای `Location` تبدیل شود.
6. **روش بازیابی رمز عبور و قفل حساب** — پرسش باز ۱۰ در [`activity.md`](activity.md).

> **یادداشت طراحی نقش کاربر:** در نسخهٔ اول سامانه، هر کاربر دقیقاً **یک نقش** دارد که با ارث‌بری در این نمودار و ستون `role_code` در `data-model.md` هم‌خوان است. در صورت نیاز به چندنقشی در آینده، ارث‌بری به ترکیب (`Role`) تغییر خواهد کرد.

## ۶. مواردی که عمداً مدل نشده‌اند

موارد زیر در مستندات تحلیل تعریف نشده‌اند و آگاهانه از نمودار حذف شده‌اند:

- **Repository، Controller، Database، API** — مربوط به فاز طراحی فنی هستند (`software-architecture.md`).
- **سرویس ذخیره‌سازی** (`US-01.feature`) — فقط یک سناریوی خطای زیرساختی است، نه یک موجودیت دامنه.
- **«باز» به‌عنوان وضعیت** — در `FR-17` و `US-06` به‌معنای هر گزارش غیربسته‌شده است.

## ۷. هم‌ترازی استاندارد نام‌گذاری

شناسهٔ `CD-01` برای این سند با استاندارد [`CONTRIBUTING.md`](../../CONTRIBUTING.md) §۷ هم‌راستا شده است.

---

**وضعیت سند:** نسخه اولیه (Draft) – آماده بازبینی