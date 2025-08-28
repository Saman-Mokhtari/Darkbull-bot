import datetime
import logging
import jdatetime
from collections import defaultdict

from sqlalchemy.orm import joinedload

from app.components.update_menu import update_menu
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from app.database.models import Subscription, User, get_session

PERSIAN_MONTHS = {
    "Farvardin": "فروردین", "Ordibehesht": "اردیبهشت", "Khordad": "خرداد",
    "Tir": "تیر", "Mordad": "مرداد", "Shahrivar": "شهریور",
    "Mehr": "مهر", "Aban": "آبان", "Azar": "آذر",
    "Dey": "دی", "Bahman": "بهمن", "Esfand": "اسفند"
}

def to_jalali(date):
    if not date:
        return "نامشخص"
    jdate = jdatetime.datetime.fromgregorian(datetime=date)
    month_fa = PERSIAN_MONTHS.get(jdate.strftime('%B'), jdate.strftime('%B'))
    return f"{jdate.year} {month_fa} {jdate.day}"

async def user_panel(update, context):
    try:
        session = get_session()
        now = datetime.datetime.now()
        context.user_data['user'] = session.query(User).options(
            joinedload(User.subscriptions).joinedload(Subscription.plan),
            joinedload(User.subscriptions).joinedload(Subscription.course)
        ).filter_by(user_id=update.effective_user.id).first()
        subscriptions = context.user_data['user'].subscriptions
        # دسته‌بندی بر اساس course_id
        subs_by_course = defaultdict(list)
        for sub in subscriptions:
            subs_by_course[sub.course_id].append(sub)

        # ساخت کیبورد
        context.user_data['keyboard'] = []

        for course_id, subs in subs_by_course.items():
            # مرتب‌سازی اشتراک‌های این دوره بر اساس تاریخ شروع
            subs.sort(key=lambda s: s.start_date)

            for idx, sub in enumerate(subs):
                is_active = idx == 0  # فقط اولین اشتراک فعال است

                course_name = sub.course.name if sub.course else "نامعلوم"
                duration = f"{sub.plan.duration} ماهه" if sub.plan and sub.plan.duration else "لایف‌تایم"

                title = f"{course_name} - {duration}"
                status_emoji = "✅" if is_active else "🟠"
                status_text = "فعال" if is_active else "رزرو"

                # تاریخ انقضا یا شروع
                if is_active:
                    lifetime_threshold = now + datetime.timedelta(days=5 * 365)
                    if sub.expiration_date and sub.expiration_date > lifetime_threshold:
                        date_label = "لایف‌تایم"
                    else:
                        date_label = to_jalali(sub.expiration_date)
                    date_text = f"🔚 انقضاء: {date_label}"
                else:
                    date_text = f"🔜 شروع: {to_jalali(sub.start_date)}"

                # دکمه عنوان
                context.user_data['keyboard'].append([
                    InlineKeyboardButton(title, callback_data=f'sub_{sub.id}')
                ])

                # دکمه وضعیت و تاریخ
                context.user_data['keyboard'].append([
                    InlineKeyboardButton(f"{status_emoji} {status_text}", callback_data=f'status_{sub.id}'),
                    InlineKeyboardButton(date_text, callback_data=f'date_{sub.id}')
                ])

            # جداکننده بین دوره‌ها (نه بین هر اشتراک)
            context.user_data['keyboard'].append([
                InlineKeyboardButton(" ", callback_data='separator')
            ])

        # دکمه‌های پایینی
        context.user_data['keyboard'].append([
            InlineKeyboardButton('👤 ویرایش اطلاعات', callback_data='edit_profile'),
            InlineKeyboardButton('📺 لایسنس من', callback_data='my_license')
        ])
        context.user_data['keyboard'].append([
            InlineKeyboardButton('🔙 بازگشت', callback_data='default_menu')
        ])

        # ساخت پیام
        context.user_data['user_panel_message'] = f"""👤 مشخصات کاربری

🪪 نام و نام‌خانوادگی: {context.user_data['user'].first_name or "-"} {context.user_data['user'].last_name or "-"}
📞 شماره تلفن: {context.user_data['user'].number or "-"}
📧 ایمیل: {context.user_data['user'].email or "-"}"""

        context.user_data['reply_markup'] = InlineKeyboardMarkup(context.user_data['keyboard'])

        await update_menu(update, context, context.user_data['user_panel_message'], context.user_data['reply_markup'])

    except Exception as e:
        logging.error("Error from user_panel function: %s", e, exc_info=True)
