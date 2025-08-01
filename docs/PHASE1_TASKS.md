# ✅ تسک‌های فاز ۱ – سیستم زنده و واکنش‌محور

در این جدول، تمام فایل‌ها و ماژول‌های لازم برای پیاده‌سازی فاز ۱ پروژه MimAT لیست شده‌اند. پس از پیاده‌سازی و تست موفق هر فایل، ستون وضعیت به ☑️ تغییر می‌کند.

| شماره | مسیر فایل / ماژول                          | شرح وظیفه                                                  | وضعیت |
|-------|--------------------------------------------|-------------------------------------------------------------|--------|
| 1     | bots/channel_listener.py                   | شنود زنده پیام‌های کانال با Telethon                       | ⬜     |
| 2     | bots/message_sender_bot.py                 | ارسال پیام گزارش‌گر به گروه تستی                           | ⬜     |
| 3     | bots/pinned_message_manager.py             | بررسی و مدیریت پیام پین‌شده واچ‌لیست                       | ⬜     |
| 4     | config/config.json                         | تنظیم کانفیگ پروژه (API، session، channel ID و ...)        | ✅     |
| 5     | core/doc_writer.py                         | به‌روزرسانی خودکار PHASE1_SUMMARY.md با خروجی‌ها           | ⬜     |
| 6     | core/log_register.py                       | ثبت لاگ کامل پیام‌ها و واکنش‌ها                            | ⬜     |
| 7     | core/phase1_logger.py                      | لاگ روزانه و گزارش عملکرد فاز ۱                             | ⬜     |
| 8     | core/reaction_engine.py                    | موتور تصمیم‌گیر برای نوع واکنش به هر پیام                  | ⬜     |
| 9     | core/state_manager.py                      | نگهداری و به‌روزرسانی db_state.json                         | ⬜     |
| 10    | data/state/db_state.json                   | وضعیت مرکزی توکن‌ها و واچ‌لیست‌ها                          | ⬜     |
| 11    | logs/messages_log.csv                      | لاگ روزانه برای دیباگ و ردگیری                             | ⬜     |
| 12    | scripts/cleanup_old_files.py               | حذف فایل‌های قدیمی و سنگین                                 | ⬜     |
| 13    | scripts/file_backup.py                     | پشتیبان‌گیری خودکار از فایل‌های کلیدی                     | ⬜     |
| 14    | utils/analysis_store.py                    | ذخیره ساختاریافته تحلیل‌های متنی توکن‌ها                   | ⬜     |
| 15    | utils/detect_watchlist_message.py          | شناسایی دقیق پیام واچ‌لیست از دیگر پیام‌ها                 | ⬜     |
| 16    | utils/duplicate_detector.py                | جلوگیری از پردازش مجدد پیام‌های تکراری                    | ⬜     |
| 17    | utils/extract_watchlist_structured.py      | تبدیل متن واچ‌لیست به JSON ساخت‌یافته                      | ⬜     |
| 18    | utils/full_test_runner.py                  | تست جامع عملکرد در گروه تستی تلگرام                        | ⬜     |
| 19    | utils/irrelevant_filter.py                 | فیلتر پیام‌های تبلیغاتی یا بی‌ربط                          | ⬜     |
| 20    | utils/match_token_details.py               | اتصال تحلیل به توکن درست از واچ‌لیست                       | ⬜     |
| 21    | utils/message_classifier.py                | تشخیص نوع پیام (تحلیل / واچ‌لیست / گزارش / بی‌ربط)        | ✅     |
| 22    | utils/token_state_updater.py               | بروزرسانی وضعیت توکن‌ها در state براساس تغییرات جدید      | ⬜     |
| 23    | utils/version_tracker.py                   | تشخیص نسخه جدید پیام واچ‌لیست (مقایسه محتوایی)            | ⬜     |
| 24    | utils/watchlist_diff_checker.py            | تشخیص اضافه/حذف توکن‌ها نسبت به نسخه قبلی واچ‌لیست         | ⬜     |
| 25    | utils/watchlist_writer.py                  | ذخیره نهایی واچ‌لیست در مسیر data/watchlists/*.json        | ⬜     |

