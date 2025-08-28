import asyncio
import logging

from app.components.update_menu import update_menu
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from app.database.models import get_session, User
from sqlalchemy.orm import joinedload
from app.database.models import License

async def user_license(update, context):
    try:
        session = get_session()

        # بارگذاری user با لایسنس و دوره مربوط به لایسنس
        context.user_data['user'] = session.query(User).options(
            joinedload(User.licenses).joinedload(License.course)
        ).filter_by(user_id=context.user_data['user'].user_id).first()

        if context.user_data['user'].licenses:
            license_text = "📋 <b>لیست لایسنس‌های شما:</b>\n\n"

            for i, lic in enumerate(context.user_data['user'].licenses, 1):
                course_name = lic.course.name if lic.course else "نامعلوم"
                license_text += f"""🎓 <b>{course_name}</b>

🆔 شناسه لایسنس
<code>{lic.license_id}</code>

🔑 کلید لایسنس 
<code>{lic.license_key}</code>\n\n"""

            context.user_data['user_retrieved_license'] = license_text.strip()

            context.user_data['keyboard'] = [
                [InlineKeyboardButton('🔙 بازگشت', callback_data='my_sub')]
            ]
            context.user_data['reply_markup'] = InlineKeyboardMarkup(context.user_data['keyboard'])

            await update_menu(
                update,
                context,
                context.user_data['user_retrieved_license'],
                context.user_data['reply_markup']
            )
        else:
            context.user_data['no_license'] = await context.bot.send_message(
                update.effective_user.id,
                '🔴 لایسنسی برای شما ثبت نشده. لطفا اشتراک تهیه فرمایید.'
            )
            await asyncio.sleep(3)
            await context.user_data['no_license'].delete()

    except Exception as e:
        logging.error("Error from user_license function: %s", e, exc_info=True)
