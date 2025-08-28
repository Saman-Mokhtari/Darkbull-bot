import datetime
import logging
import math
from sqlalchemy import and_
from sqlalchemy.orm import joinedload
from app.database.models import (
    get_session, Subscription, Plan, Course,
    SubscriptionStatusEnum
)
from app.core.license.update_user_license import update_user_license
from app.core.license.create_new_license import create_new_license
from app.core.license.check_if_user_has_license import check_if_user_has_license
from app.core.license.limit_user_license import limit_user_license
from app.core.license.announce_user_license import announce_user_license
from telegram.constants import ParseMode

async def process_expired_sub(context, sub_id):
    session = get_session()
    try:
        # ✅ گرفتن مجدد آبجکت اشتراک از session فعلی
        sub = session.query(Subscription).options(
            joinedload(Subscription.plan).joinedload(Plan.course)
        ).filter_by(id=sub_id).first()

        if not sub:
            logging.warning("Subscription with id=%s not found", sub_id)
            return

        user_id = sub.user_id
        plan = sub.plan
        course = plan.course if plan else None
        course_id = course.id if course else None
        course_name = course.name if course else 'نامشخص'
        plan_name = plan.name if plan else 'نامشخص'

        # ۱) تغییر وضعیت به EXPIRED
        sub.status = SubscriptionStatusEnum.EXPIRED
        session.commit()

        # ۲) فقط اشتراک‌های رزرویِ همان کورس را بررسی کن
        reserved_same_course = session.query(Subscription).options(
            joinedload(Subscription.plan).joinedload(Plan.course)
        ).join(Plan, Subscription.plan_id == Plan.id).filter(
            Subscription.user_id == user_id,
            Subscription.status == SubscriptionStatusEnum.RESERVED,
            Plan.course_id == course_id  # ← فقط همان کورس
        ).order_by(Subscription.start_date.asc()).first()

        if reserved_same_course:
            # فعال‌سازی همان کورس
            reserved_same_course.status = SubscriptionStatusEnum.ACTIVE
            session.commit()

            new_plan = reserved_same_course.plan
            new_course = new_plan.course if new_plan else None
            new_course_name = new_course.name if new_course else 'نامشخص'
            new_plan_name = new_plan.name if new_plan else 'نامشخص'

            # لایسنس (در صورت تفاوت امضا، context را مطابق امضای خودت تنظیم کن)
            has_license = await check_if_user_has_license(user_id, reserved_same_course.plan_id)
            if has_license:
                await update_user_license(context, user_id, reserved_same_course.plan_id)
            else:
                await create_new_license(context, user_id, reserved_same_course.plan_id)

            await announce_user_license(context, user_id, reserved_same_course.plan_id)

            # ✅ پیام: قبلی منقضی شد ولی رزرویِ همان کورس فعال شد
            msg = f"""
🔁 <b>فعال‌سازی خودکار اشتراک رزرو</b>

❌ <b>اشتراک منقضی‌شده</b>
📚 <b>دوره:</b>
<blockquote>{course_name}</blockquote>
📦 <b>پلن:</b>
<blockquote>{plan_name}</blockquote>

✅ <b>اشتراک جدید فعال شد</b>
📚 <b>دوره:</b>
<blockquote>{new_course_name}</blockquote>
📦 <b>پلن:</b>
<blockquote>{new_plan_name}</blockquote>

💡 <b>توضیح:</b>
<blockquote>اشتراک قبلی شما به پایان رسید؛ اما به دلیل داشتن اشتراک رزروی در همین دوره، دسترسی شما بدون وقفه ادامه یافت.</blockquote>
"""
            await context.bot.send_message(user_id, msg, parse_mode=ParseMode.HTML)

            # ❗ چون همان کورس دوباره فعال شد، نیازی به بن‌کردن از گروه این دوره نیست.
        else:
            # هیچ رزروی هم‌کورس وجود ندارد → محدودسازی لایسنس + پیام پایان اشتراک + بن از گروه
            await limit_user_license(context, sub.id)

            await context.bot.send_message(
                user_id,
                f"""
❌ <b>پایان اشتراک</b>

📚 <b>دوره:</b>
<blockquote>{course_name}</blockquote>

💡 <b>توضیح:</b>
<blockquote>کاربر گرامی، اشتراک شما به پایان رسیده و دسترسی به محتوای دوره قطع شده است. برای استفاده مجدد، لطفاً نسبت به تمدید اقدام فرمایید.</blockquote>
""",
                parse_mode=ParseMode.HTML
            )

            group_chat_id = getattr(course, "group_chat_id", None) if course else None
            if group_chat_id:
                try:
                    await context.bot.ban_chat_member(chat_id=int(group_chat_id), user_id=user_id)
                except Exception as e:
                    logging.error(
                        "❌ Failed to ban user %s from course group %s: %s",
                        user_id, group_chat_id, e, exc_info=True
                    )

    except Exception as e:
        session.rollback()
        logging.error("Error processing expired subscription: %s", e, exc_info=True)
    finally:
        session.close()


def format_day_hour_fa(delta: datetime.timedelta) -> str:
    """زمان باقی‌مانده به صورت «X روز و Y ساعت»؛ اگر روز=0 فقط ساعت/دقیقه."""
    total_seconds = int(delta.total_seconds())
    if total_seconds <= 0:
        return "منقضی شده"

    days = total_seconds // 86400
    rem = total_seconds % 86400

    if days > 0:
        # وقتی روز داریم، ساعت را 0..23 نشان بده (floor)
        hours = rem // 3600
        return f"{days} روز و {hours} ساعت"

    # وقتی روز=0، ساعت را ceil کنیم تا 59 دقیقه را «۱ ساعت» نکند
    hours = rem // 3600
    if hours > 0:
        return f"{hours} ساعت"

    minutes = math.ceil((rem % 3600) / 60) or 1
    return f"{minutes} دقیقه"

async def notify_expiring_sub(context, sub):
    try:
        # هم‌تراز کردن timezone تا ۰ روز نمایش داده نشود
        exp = sub.expiration_date
        now = datetime.datetime.now(tz=exp.tzinfo) if exp.tzinfo else datetime.datetime.now()
        delta = exp - now

        course_name = sub.plan.course.name if (sub.plan and sub.plan.course) else 'نامشخص'

        if delta.total_seconds() <= 0:
            await context.bot.send_message(
                sub.user_id,
                f'⛔ اشتراک دوره «<b>{course_name}</b>» شما منقضی شده است.',
                parse_mode=ParseMode.HTML
            )
            return

        time_left_text = format_day_hour_fa(delta)

        message = f"""
⏳ <b>یادآوری انقضای اشتراک</b>

📚 <b>دوره:</b>
<blockquote>{course_name}</blockquote>

⌛ <b>زمان باقی‌مانده:</b>
<blockquote>{time_left_text}</blockquote>

💡 <b>توضیح:</b>
<blockquote>اشتراک شما به زودی منقضی می‌شود. لطفاً برای جلوگیری از قطع دسترسی، در صورت تمایل نسبت به تمدید اقدام فرمایید.</blockquote>
""".strip()

        await context.bot.send_message(
            sub.user_id,
            message,
            parse_mode=ParseMode.HTML
        )

    except Exception as e:
        logging.error("Error notifying expiring subscription: %s", e, exc_info=True)

async def check_subscription_expiration(context):
    session = get_session()
    try:
        now = datetime.datetime.now()

        # ۱. گرفتن اشتراک‌هایی که منقضی شده‌اند
        expired_subs = session.query(Subscription).options(
            joinedload(Subscription.plan).joinedload(Plan.course)
        ).filter(
            Subscription.expiration_date < now,
            Subscription.status == SubscriptionStatusEnum.ACTIVE
        ).all()

        # ۲. گرفتن اشتراک‌هایی که تا ۲ روز آینده منقضی می‌شوند
        notify_subs = session.query(Subscription).options(
            joinedload(Subscription.plan).joinedload(Plan.course)
        ).filter(
            and_(
                Subscription.expiration_date >= now,
                Subscription.expiration_date <= (now + datetime.timedelta(days=2)),
                Subscription.status == SubscriptionStatusEnum.ACTIVE
            )
        ).all()

        # ۳. اجرای پردازش‌ها
        for sub in expired_subs:
            await process_expired_sub(context, sub.id)

        for sub in notify_subs:
            await notify_expiring_sub(context, sub)

    except Exception as e:
        logging.error("Error in check_subscription_expiration: %s", e, exc_info=True)
    finally:
        session.close()
