import logging
import os
from datetime import datetime

import jdatetime
from pytz import timezone
from rich.console import Console

from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters
)

from app.components.button import button
from app.components.configure import configure
from app.components.timezone import TIMEZONE  # اگر نیاز دارید، نگه دارید
from app.bot.handlers.message_handle import message_handle
from app.bot.handlers.start import start
from app.database.init import init

# === Rich Console برای نمایش در ترمینال ===
console = Console()

# === Custom Formatter برای تاریخ شمسی و ساعت تهران ===
class TehranJalaliFormatter(logging.Formatter):
    def formatTime(self, record, datefmt=None):
        tz = timezone('Asia/Tehran')
        dt = datetime.fromtimestamp(record.created, tz)
        jalali = jdatetime.datetime.fromgregorian(datetime=dt)
        if datefmt:
            return jalali.strftime(datefmt)
        return jalali.strftime('%Y/%m/%d %H:%M:%S')


# === تنظیمات لاگ‌گیری ===
formatter = TehranJalaliFormatter(
    fmt='\n%(asctime)s - %(levelname)s: %(message)s\n',
    datefmt='%Y/%m/%d %H:%M:%S'
)

# ساخت مسیر اگر وجود ندارد
os.makedirs('logs', exist_ok=True)

file_handler = logging.FileHandler('logs/app.log', encoding='utf-8')
file_handler.setFormatter(formatter)

# لاگ برای فایل
logging.basicConfig(level=logging.INFO, handlers=[file_handler])

# حذف لاگ‌های اضافی از کتابخانه‌ها
for noisy_logger in ["httpx", "urllib3", "telegram", "telegram.bot"]:
    logging.getLogger(noisy_logger).setLevel(logging.WARNING)

# === شروع برنامه ===
if __name__ == '__main__':
    init()
    configure()
    console.print('[bold green]Starting app ...')

    app = Application.builder().token(os.getenv('TOKEN')).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button))
    app.add_handler(MessageHandler(filters.ALL, message_handle))

    console.print('[bold yellow]Polling ...')
    app.run_polling(poll_interval=3)
