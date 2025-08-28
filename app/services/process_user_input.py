import asyncio
import logging
from telegram import Update
from telegram.ext import ContextTypes
from app.components.update_menu import update_menu

async def process_user_input(update: Update, context: ContextTypes.DEFAULT_TYPE, field: str, next_step: str):
    try:
        context.user_data[field] = update.message.text
        context.user_data[f'{field}_state'] = False
        await update.message.delete()
        await update_menu(update, context, next_step)
    except Exception as e:
        logging.error("Error from process_user_input function: %s", e, exc_info=True)
