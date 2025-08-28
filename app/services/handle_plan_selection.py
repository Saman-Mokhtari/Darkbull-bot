from app.core.discount.check_if_community_member import check_if_community_member
from app.database.models import get_session, Plan, Course, DiscountCode, UsedDiscountCode
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from app.components.update_menu import update_menu
from app.services.fetch_dollar_price import fetch_dollar_price
import logging

async def handle_plan_selection(update, context):
    try:
        session = get_session()
        data = context.user_data.get('data')

        if not data or not data.startswith("plan_"):
            return

        plan_id = int(data.split("_")[1])
        selected_plan = session.query(Plan).filter(Plan.id == plan_id).first()
        if not selected_plan:
            return

        course = session.query(Course).filter(Course.id == selected_plan.course_id).first()
        if not course:
            return

        context.user_data['selected_plan'] = data

        plan_name = selected_plan.name
        plan_price = selected_plan.price  # قیمت به دلار
        course_name = course.name
        course_id = selected_plan.course_id
        user_id = update.effective_user.id

        # بررسی عضویت در کامیونیتی
        is_member = await check_if_community_member(update, context)

        # بررسی استفاده قبلی از تخفیف
        used_discount_ids = session.query(UsedDiscountCode.discount_code_id).filter_by(user_id=user_id).all()
        used_ids = [id for (id,) in used_discount_ids]

        applied_discount = None

        # اعمال CommunityAutomatic در اولویت
        if is_member:
            community_discount = session.query(DiscountCode).filter(
                DiscountCode.course_id == course_id,
                DiscountCode.type == "CommunityAutomatic",
                ~DiscountCode.id.in_(used_ids)
            ).first()
            if community_discount:
                applied_discount = community_discount

        # در غیر اینصورت، PublicAutomatic
        if not applied_discount:
            public_discount = session.query(DiscountCode).filter(
                DiscountCode.course_id == course_id,
                DiscountCode.type == "PublicAutomatic",
                ~DiscountCode.id.in_(used_ids)
            ).first()
            if public_discount:
                applied_discount = public_discount

        # محاسبه قیمت نهایی دلاری
        final_price_usd = plan_price
        if applied_discount:
            discount_amount = applied_discount.discount_amount
            final_price_usd = int(plan_price - ((plan_price / 100) * discount_amount))

        # دریافت قیمت لحظه‌ای دلار
        dollar_price = await fetch_dollar_price()
        if dollar_price:
            rounded_dollar_price = dollar_price - (dollar_price % 1000)  # رند به پایین
            final_price_irt = final_price_usd * rounded_dollar_price
        else:
            rounded_dollar_price = None
            final_price_irt = None

        # ساخت پیام نهایی
        price_details = f"<b>💡 دوره انتخابی:</b>\n<blockquote>{course_name}</blockquote>\n"
        price_details += f"<b>📦 پلن انتخابی:</b>\n<blockquote>{plan_name}</blockquote>\n"
        price_details += f"<b>💵 قیمت پلن:</b>\n<blockquote>{format(plan_price, ',')} دلار</blockquote>\n"

        if applied_discount:
            price_details += f"<b>🎁 تخفیف:</b>\n<blockquote>{int(discount_amount)}٪</blockquote>\n"
            price_details += f"<b>💸 قیمت نهایی دلاری:</b>\n<blockquote>{format(final_price_usd, ',')} دلار</blockquote>\n"

        if dollar_price:
            price_details += f"<b>📊 قیمت لحظه‌ای دلار:</b>\n<blockquote>{format(dollar_price, ',')} تومان</blockquote>\n"
            price_details += f"<b>💰 معادل ریالی:</b>\n<blockquote>{format(final_price_irt, ',')} تومان</blockquote>\n\n"

        # اطلاعات پرداخت
        price_details += """
<b>💳 شماره کارت جهت واریز:</b>
<code>6219861924893836</code>
به نام: <b>دانیال مظفرقدیرلی</b>

<b>🪙 آدرس تتر (TRC20):</b>
<code>TAe91dcbUM9Fo6Eu6gRF12LE3n7YiZ1ShG</code>

<b>🪙 آدرس تتر (BEP20):</b>
<code>0x113A096ADA712A42f5D1443c556331E3BD4DD6F8</code>
""".strip()

        # ذخیره تخفیف در context
        if applied_discount:
            context.bot_data[f'discount_data_{user_id}'] = applied_discount

        # ساخت کیبورد
        context.user_data['keyboard'] = [
            [InlineKeyboardButton('📤 ارسال رسید پرداخت', callback_data=f"payment_plan_{selected_plan.id}")]
        ]

        if not applied_discount:
            context.user_data['keyboard'].append(
                [InlineKeyboardButton('🎟️ کد تخفیف دارم', callback_data="discount")]
            )

        context.user_data['keyboard'].append(
            [InlineKeyboardButton('🔄 بازگشت', callback_data=f"course_{context.user_data['selected_course']}")]
        )

        context.user_data['reply_markup'] = InlineKeyboardMarkup(context.user_data['keyboard'])
        context.user_data['message'] = price_details

        await update_menu(update, context, price_details, context.user_data['reply_markup'])

    except Exception as e:
        logging.error("Error from handle_plan_selection function: %s", e, exc_info=True)
