import asyncio
import logging
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes

from app.components.update_menu import update_menu

async def finalize_registration(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        context.user_data['email'] = update.message.text
        context.user_data['email_state'] = False
        await asyncio.sleep(0.15)
        await update.message.delete()
        await asyncio.sleep(0.15)
        context.user_data['verification_message'] = f"""اطلاعات شما👇

    نام و نام‌خانودگی:  <b> {context.user_data['first_name']}  {context.user_data['last_name']} </b>

    شماره تماس: <b> {context.user_data['number']} </b>

    ایمیل: <b> {context.user_data['email']} </b>

    لطفا در صورت صحیح بودن اطلاعات وارد شده بر روی دکمه <blockquote>✅ ادامه</blockquote> کلیک نمایید و در غیر اینصورت دکمه <blockquote>👤 تغییر اطلاعات</blockquote>
    فشار دهید"""
        context.user_data['keyboard'] = [
            [InlineKeyboardButton("👤 تغییر اطلاعات", callback_data="again"),
            InlineKeyboardButton("✅ ادامه", callback_data="verified")],
        ]
        context.user_data['reply_markup'] = InlineKeyboardMarkup(context.user_data['keyboard'])
        await update_menu(update, context, context.user_data['verification_message'], context.user_data['reply_markup'])
    except Exception as e:
        logging.error("Error from finalize_registration function: %s", e, exc_info=True)
