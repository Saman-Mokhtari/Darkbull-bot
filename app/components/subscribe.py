import logging
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from app.components.update_menu import update_menu
from app.database.models import get_session, Course

async def subscribe(update, context):
    try:
        caption = (
            "<b>🎓 معرفی دوره‌ها:</b>\n\n"
            "برای مشاهده هر دوره، یکی از گزینه‌های زیر را انتخاب کنید:"
        )

        # اتصال به دیتابیس
        session = get_session()
        courses = session.query(Course).filter_by(is_active=True).all()

        # ساخت دکمه‌ها
        context.user_data['keyboard'] = []
        for course in courses:
            context.user_data['keyboard'].append([
                InlineKeyboardButton(
                    text=f"{course.name}",
                    callback_data=f"course_{course.id}"
                )
            ])

        # دکمه بازگشت
        context.user_data['keyboard'].append([
            InlineKeyboardButton("بازگشت 🔄", callback_data="default_menu")
        ])

        reply_markup = InlineKeyboardMarkup(context.user_data['keyboard'])

        # ارسال منو
        await update_menu(update, context, caption, reply_markup)

    except Exception as e:
        logging.error("❌ Error in subscribe function: %s", e, exc_info=True)
        
