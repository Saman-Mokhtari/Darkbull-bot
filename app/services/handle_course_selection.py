from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from app.components.update_menu import update_menu
from app.database.models import get_session, Plan, Course
import logging
from telegram.constants import ParseMode
import requests
import os

async def handle_course_selection(update, context, course_id=None):
    try:
        session = get_session()
        context.bot_data.pop(f'discount_data_{update.effective_user.id}', None)
        if not course_id:
            await update_menu(update, context, "❌ دوره‌ای انتخاب نشده است.")
            return

        #save course id to use in handle_plan_selection
        context.user_data[f'selected_course'] = course_id
        
        course = session.query(Course).filter_by(id=course_id).first()
        if not course:
            await update_menu(update, context, "❌ دوره‌ای با این شناسه یافت نشد.")
            return

        plans = session.query(Plan).filter_by(course_id=course_id).all()

        context.user_data['keyboard'] = []
        for plan in plans:
            context.user_data['keyboard'].append([
                InlineKeyboardButton(f'{plan.name}', callback_data=f'plan_{plan.id}')
            ])

        context.user_data['keyboard'].append([
            InlineKeyboardButton('بازگشت 🔄', callback_data="subscribe")
        ])
        context.user_data['reply_markup'] = InlineKeyboardMarkup(context.user_data['keyboard'])

        message_text = ""


        # 📘 توضیحات تکمیلی
        message_text += f"""
📘 توضیحات تکمیلی دوره <b>{course.name}</b>

{course.description or "توضیحاتی برای این دوره ثبت نشده است."}
"""

        # 🖼 اگر تصویر وجود داشت، ارسال شود
        image_path = course.image
        if image_path and os.path.exists(image_path):
            with open(image_path, 'rb') as image_file:
                await update_menu(
                    update=update,
                    context=context,
                    photo=image_file,
                    text=message_text,
                    reply_markup=context.user_data['reply_markup'],
                    parse_mode=ParseMode.HTML
                )
        else:
            await update_menu(
                update=update,
                context=context,
                text=message_text,
                reply_markup=context.user_data['reply_markup'],
                parse_mode=ParseMode.HTML
            )

    except Exception as e:
        logging.error("Error from handle_course_selection function: %s", e, exc_info=True)
