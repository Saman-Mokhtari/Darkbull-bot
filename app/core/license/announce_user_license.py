import datetime
import logging
import jdatetime  # ✅ تبدیل تاریخ میلادی به شمسی

from app.database.models import Course, get_session, User, Subscription, SubscriptionStatusEnum, Plan
from sqlalchemy.orm import joinedload
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.constants import ParseMode
from app.utils.get_setting import get_setting


async def announce_user_license(context, user_id, plan_id):
    try:
        session = get_session()

        # گرفتن course_id از روی plan
        plan = session.query(Plan).filter_by(id=plan_id).first()
        if not plan or not plan.course_id:
            logging.warning("Plan not found or has no course_id. plan_id=%s", plan_id)
            return
        course_id = plan.course_id

        # دریافت اطلاعات کاربر
        user = session.query(User).options(
            joinedload(User.subscriptions).joinedload(Subscription.plan),
            joinedload(User.licenses)
        ).filter_by(user_id=str(user_id)).first()
        if not user:
            return

        # آخرین اشتراک فعال یا رزرو برای این کورس
        last_sub = next(
            (s for s in sorted(user.subscriptions, key=lambda x: x.start_date, reverse=True)
             if s.course_id == course_id and s.status in [SubscriptionStatusEnum.ACTIVE, SubscriptionStatusEnum.RESERVED]),
            None
        )
        if not last_sub:
            logging.warning("No valid subscription found for user_id=%s course_id=%s", user_id, course_id)
            return

        plan_name = last_sub.plan.name if last_sub.plan else ""
        course = session.query(Course).filter_by(id=course_id).first()

        # بررسی وضعیت عضویت در گروه و تولید لینک دعوت در صورت نیاز
        invite_link_text = ""
        if course.group_chat_id:
            try:
                member = await context.bot.get_chat_member(chat_id=course.group_chat_id, user_id=user_id)

                if member.status in ['left', 'kicked']:
                    # آن‌بن در صورت بن بودن
                    await context.bot.unban_chat_member(chat_id=course.group_chat_id, user_id=user_id)

                    # ساخت لینک دعوت
                    expire = datetime.datetime.now() + datetime.timedelta(days=1)
                    invite_link = await context.bot.createChatInviteLink(
                        chat_id=course.group_chat_id,
                        expire_date=int(expire.timestamp()),
                        member_limit=1
                    )
                    context.user_data['link'] = invite_link.invite_link
                    invite_link_text = f"""

🔗 لینک عضویت در گروه کامیونیتی:
{invite_link.invite_link}
<b>⚠️ لینک فوق فقط یک‌بار و برای یک روز معتبر است</b>"""

                else:
                    # کاربر عضو گروه است
                    invite_link_text = f"""

🟢 شما در حال حاضر عضو گروه کامیونیتی هستید.
نیازی به دریافت لینک جدید نیست."""

            except Exception as e:
                logging.error("❌ Failed to get or unban user %s from chat %s: %s", user_id, course.group_chat_id, e, exc_info=True)

        # پیدا کردن لایسنس مرتبط
        license = next((lic for lic in user.licenses if lic.course_id == course_id), None)
        license_id = license.license_id if license else ""
        license_key = license.license_key if license else ""

        # اگر اشتراک رزرو بود
        if last_sub.status == SubscriptionStatusEnum.RESERVED:
            j_start = jdatetime.datetime.fromgregorian(datetime=last_sub.start_date)
            start_jalali_str = f"{j_start.day} {j_start.j_months_fa[j_start.month - 1]} {j_start.year}"
            await context.bot.send_message(
                user_id,
                f"""⚠️ اشتراک شما رزرو شد و پس از اتمام اشتراک فعلی فعال می‌شود.

🕓 زمان شروع اشتراک:
<b>{start_jalali_str} ساعت {last_sub.start_date.strftime("%H:%M")}</b>
""",
                parse_mode=ParseMode.HTML
            )
            return

        # در غیر این صورت، ارسال پیام کامل
        expiration = last_sub.expiration_date
        duration = expiration - datetime.datetime.now()

        if duration.days > 365:
            expiration_text = "دائمی"
        else:
            j_exp = jdatetime.datetime.fromgregorian(datetime=expiration)
            jalali_exp_str = f"{j_exp.day} {j_exp.j_months_fa[j_exp.month - 1]} {j_exp.year}"
            expiration_text = f"{jalali_exp_str} ساعت {expiration.strftime('%H:%M')}"

        # ذخیره پیام اشتراک در bot_data
        context.bot_data[f'subscription_details_{user_id}'] = f"""
<b>✅🥳 اشتراک شما فعال شد.</b>

مشخصات اشتراک:

کورس خریداری شده: {course.name}
پلن: {plan_name}

🆔 آی‌دی لایسنس:
<code>{license_id}</code>

🔑 کلید لایسنس:
<code>{license_key}</code>

{invite_link_text}

تاریخ انقضا اشتراک:
<b>{expiration_text}</b>
"""

        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton('📃 بازگشت به منو', callback_data='default_menu')]
        ])

        await context.bot.send_message(user_id, '🥳 فیش واریزی شما با موفقیت تایید شد!')
        await context.bot.send_message(
            user_id,
            text=context.bot_data[f'subscription_details_{user_id}'],
            reply_markup=keyboard,
            disable_web_page_preview=True,
            parse_mode=ParseMode.HTML
        )

        # ارسال اطلاعات اسپات پلیر
        await context.bot.send_message(
            user_id,
            text="""
🔑 <b>کلید دسترسی به اسپات پلیر</b>

دوست عزیز 🌟

جهت مشاهده دوره، لطفاً اپلیکیشن SpotPlayer را از طریق لینک زیر دانلود نمایید:
📥 <a href="https://spotplayer.ir">spotplayer.ir</a>

سپس، کلید لایسنس ارسال‌شده را در اپ وارد کنید.

🟡 <b>نکات مهم:</b>
<blockquote>
✅ هر لایسنس فقط روی <b>یک دستگاه اندروید</b> و <b>یک دستگاه ویندوز</b> فعال می‌شود.

🚫 از اشتراک‌گذاری لایسنس خود با دیگران خودداری نمایید.
در صورت استفاده هم‌زمان در چند دستگاه غیرمجاز، لایسنس به‌صورت خودکار <b>باطل</b> خواهد شد.
</blockquote>

با آرزوی موفقیت و یادگیری مؤثر 💫
""",
            parse_mode=ParseMode.HTML,
            disable_web_page_preview=True
        )

    except Exception as e:
        logging.error("Error from announce_user_license function: %s", e, exc_info=True)
