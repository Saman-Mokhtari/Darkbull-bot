from logging import FileHandler, Formatter
import logging
from functools import partial
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from app.scheduler.check_discount_code_expiration import check_discount_code_expiration
from app.scheduler.check_subscription_expiration import check_subscription_expiration
from app.components.default_menu import default_menu
from app.components.if_channel_joined import if_channel_joined
from app.components.user_initialize import user_initialize
from telegram import Update
from telegram.ext import ContextTypes

# 🌐 تعریف سراسری scheduler و فلگ کنترل
scheduler = AsyncIOScheduler()
scheduler_started = False

scheduler_logger = logging.getLogger('apscheduler')
scheduler_logger.setLevel(logging.INFO)

scheduler_file_handler = FileHandler('logs/scheduler.log')
scheduler_file_handler.setFormatter(Formatter('%(asctime)s - %(levelname)s: %(message)s', '%Y-%B-%d %H:%M:%S'))

scheduler_logger.propagate = False
scheduler_logger.handlers.clear()
scheduler_logger.addHandler(scheduler_file_handler)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global scheduler_started
    try:
        while not await if_channel_joined(update, context):
            return

        await user_initialize(update, context)
        await default_menu(update, context)

        # ✅ فقط اگر قبلاً استارت نشده باشه
        if not scheduler_started:
            scheduler.add_job(partial(check_subscription_expiration, context), 'cron', hour=9)
            scheduler.add_job(partial(check_discount_code_expiration, context), 'cron', hour=9)
            scheduler.start()
            scheduler_started = True

    except Exception as e:
        logging.error("Error from start function: %s", e, exc_info=True)
