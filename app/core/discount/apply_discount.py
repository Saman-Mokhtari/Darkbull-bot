import asyncio
import logging
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from app.core.discount.check_if_discount_used import check_if_discount_used
from app.components.subscribe import subscribe
from app.components.update_menu import update_menu
from app.database.models import DiscountCode, Plan, get_session
from app.core.discount.check_if_community_member import check_if_community_member

async def apply_discount(update, context, discount_code):
    try:
        session = get_session()
        user_id = update.effective_user.id

        # 🎟 دریافت کد تخفیف
        discount = session.query(DiscountCode).filter(DiscountCode.code == discount_code).first()
        context.bot_data[f'discount_data_{user_id}'] = discount

        if not discount:
            await update.message.delete()
            await asyncio.sleep(0.15)
            await update_menu(update, context, '😔 متاسفانه کد تخفیف وارد شده معتبر نمی‌باشد.')
            await asyncio.sleep(2)
            await subscribe(update, context)
            return

        # 🧪 بررسی اینکه کد تخفیف مربوط به کورس انتخاب‌شده هست یا نه
        selected_course_id = context.user_data.get('selected_course')
        if int(selected_course_id) != int(discount.course_id):
            course_name = discount.course.name if discount.course else "نامشخص"
            await update.message.delete()
            await asyncio.sleep(0.15)
            await update_menu(update, context, f"⛔ این کد تخفیف مربوط به «{course_name}» است.")
            await asyncio.sleep(2)
            await subscribe(update, context)
            return

        # ⛔ بررسی مصرف قبلی
        if await check_if_discount_used(update, context, discount_code):
            await update.message.delete()
            await asyncio.sleep(0.15)
            await update_menu(update, context, '😉 شما قبلا از این کد استفاده کردید.')
            await asyncio.sleep(2)
            await subscribe(update, context)
            return

        # بررسی نوع تخفیف و شرایط اعمال
        discount_type = discount.type
        if discount_type.endswith("Automatic"):
            await update.message.delete()
            await asyncio.sleep(0.15)
            await update_menu(update, context, "✅ این کد تخفیف به صورت خودکار اعمال شده است.")
            await asyncio.sleep(2)
            await subscribe(update, context)
            return
        elif discount_type == "CommunityMannual":
            is_member = await check_if_community_member(update, context)
            if not is_member:
                await update.message.delete()
                await asyncio.sleep(0.15)
                await update_menu(update, context, "⛔ فقط اعضای کامیونیتی دارک‌بول می‌توانند از این کد استفاده کنند.")
                await asyncio.sleep(2)
                await subscribe(update, context)
                return
        elif discount_type != "PublicMannual":
            await update.message.delete()
            await asyncio.sleep(0.15)
            await update_menu(update, context, "⛔ نوع تخفیف پشتیبانی نمی‌شود.")
            await asyncio.sleep(2)
            await subscribe(update, context)
            return

        # ✅ اعمال تخفیف
        context.bot_data[f'user_discount_{user_id}'] = True
        context.user_data.pop('discount_state', None)
        await update.message.delete()
        await asyncio.sleep(0.15)

        # 🎯 واکشی plan_id از context
        selected_plan_key = context.user_data.get('selected_plan', '')
        if not selected_plan_key or not selected_plan_key.startswith('plan_'):
            await update_menu(update, context, '⛔ خطا در انتخاب پلن. لطفا مجددا تلاش کنید.')
            return

        plan_id = int(selected_plan_key.split('_')[-1])
        plan = session.query(Plan).filter(Plan.id == plan_id).first()
        if not plan:
            await update_menu(update, context, '⛔ پلن انتخاب‌شده یافت نشد.')
            return

        original_price = plan.price
        discount_amount = discount.discount_amount
        final_price = int(original_price - ((original_price / 100) * discount_amount))
        saved_amount = original_price - final_price

        # 💬 پیام موفقیت با تخفیف
        alert_message = f"""<b>🤩 کد تخفیف شما با موفقیت اعمال شد</b>

مبلغ قابل پرداخت <blockquote>{final_price:,} دلار</blockquote>

💸 سود شما از این خرید : <b>{saved_amount:,} دلار</b>

شماره کارت جهت واریز مبلغ

<code>6219861924893836</code>
<b>دانیال مظفرقدیرلی</b>

آدرس والت جهت پرداخت با تتر در شبکه TRC20

<code>TAe91dcbUM9Fo6Eu6gRF12LE3n7YiZ1ShG</code>

آدرس والت جهت پرداخت با تتر در شبکه BEP20

<code>0x113A096ADA712A42f5D1443c556331E3BD4DD6F8</code>
"""

        # 🎛 کیبورد پرداخت
        keyboard = [
            [InlineKeyboardButton('📤 ارسال رسید پرداخت', callback_data=f"payment_plan_{plan_id}")],
            [InlineKeyboardButton('🔄 بازگشت ', callback_data="subscribe")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await update_menu(update, context, alert_message, reply_markup)

    except Exception as e:
        logging.error("Error from apply_discount function: %s", e, exc_info=True)
