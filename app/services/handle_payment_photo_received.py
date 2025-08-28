import datetime
import logging
import os
from uuid import uuid4
from telegram import Update
from telegram.ext import ContextTypes
from app.database.models import Plan, DiscountCode, Transaction, TransactionStatusEnum, User, get_session
from app.services.send_pending_transaction_to_admin_group import send_pending_transaction_to_admin_group

# Ensure image directory exists
os.makedirs("app/images/transactions", exist_ok=True)

async def handle_payment_photo_received(update: Update, context: ContextTypes.DEFAULT_TYPE, plan_id: int):
    try:
        session = get_session()
        user_id = update.effective_user.id

        # Fetch plan with required fields
        plan = session.query(Plan).filter(Plan.id == plan_id).first()
        if not plan:
            logging.warning(f"Plan not found with id={plan_id}")
            return
        plan_price = plan.price
        plan_name = plan.name
        plan_id_value = plan.id

        # Fetch user
        user_obj = session.query(User).filter(User.user_id == str(user_id)).first()
        if not user_obj:
            logging.warning(f"User not found with user_id={user_id}")
            return

        # Handle discount
        discount_code_value = None
        discount_amount_value = None
        discount = context.bot_data.get(f'discount_data_{user_id}')
        if discount and isinstance(discount, DiscountCode):
            discount_code_value = discount.code
            discount_amount_value = discount.discount_amount

        # Download photo
        photo = update.message.photo[-1]
        file = await photo.get_file()
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"transaction_{user_id}_{plan_id_value}_{timestamp}_{uuid4().hex[:6]}.jpg"
        path = os.path.join("app/images/transactions", filename)
        await file.download_to_drive(path)

        # Save transaction
        new_transaction = Transaction(
            user_id=str(user_id),
            plan_id=plan_id_value,
            image_path=path,
            discount_code=discount_code_value,
            discount_amount=discount_amount_value,
            status=TransactionStatusEnum.PENDING
        )
        session.add(new_transaction)
        session.commit()

        # Send to admin group
        await send_pending_transaction_to_admin_group(context, user_id=user_id)

        # Mark the user state
        context.user_data[f'payment_plan_{plan_id_value}'] = False

        # Confirmation message
        await context.bot.send_message(
            chat_id=user_id,
            text="✅ <b>خرید شما با موفقیت ثبت شد!</b>\n\n"
                 "اشتراک شما بلافاصله بعد از تایید ادمین مجموعه ارسال خواهد شد.",
            parse_mode="HTML"
        )

    except Exception as e:
        logging.error("Error from handle_payment_photo_received: %s", e, exc_info=True)
