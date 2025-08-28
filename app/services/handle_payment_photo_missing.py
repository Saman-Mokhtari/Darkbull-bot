import asyncio
import logging
from telegram import Update
from telegram.ext import ContextTypes

async def handle_payment_photo_missing(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        await update.message.delete()
        context.user_data['warning_message'] = await update.message.reply_text('لطفا اسکرین‌شات فیش واریزی خود را در قالب عکس ارسال کنید')
        await asyncio.sleep(3)
        await context.user_data['warning_message'].delete()
    except Exception as e:
        logging.error("Error from handle_payment_photo_missing function: %s", e, exc_info=True)
