import asyncio
import logging
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.constants import ParseMode
from app.core.transaction.disapprove_transaction import disapprove_transaction
from app.utils.get_setting import get_setting

async def disapprove_user(context, user_id, plan_id):
    try:
        # رد کردن تراکنش و حذف عکس
        await disapprove_transaction(user_id, plan_id)

        # دکمه‌ها
        keyboard = [
            [InlineKeyboardButton('🧑‍💼 ارتباط با پشتیبانی', url='https://t.me/DARKBULLFXManager')],
            [InlineKeyboardButton('📃 بازگشت به منو', callback_data='default_menu')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        # پیام به کاربر
        await context.bot.send_message(
            chat_id=user_id,
            text='😔 متاسفانه پرداخت شما توسط ادمین تایید <b>نشد</b>.\n\nلطفا جهت کسب اطلاعات بیشتر با پشتیبانی در تماس باشید.',
            reply_markup=reply_markup,
            parse_mode=ParseMode.HTML
        )

        # پیام موفقیت در گروه ادمین
        msg = await context.bot.send_message(int(get_setting('PAYMENT_REVIEW_GROUP_ID')), '✅ با موفقیت انجام شد')
        await asyncio.sleep(1)
        await msg.delete()

    except Exception as e:
        logging.error("Error from disapprove_user function: %s", e, exc_info=True)
