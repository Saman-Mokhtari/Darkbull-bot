import logging
from telegram import Update
from telegram.ext import ContextTypes

from app.database.models import get_session, Plan
from app.services.handle_payment_photo_missing import handle_payment_photo_missing
from app.services.handle_payment_photo_received import handle_payment_photo_received

async def handle_payment(update: Update, context: ContextTypes.DEFAULT_TYPE, plan_id: int):
    try:
        session = get_session()
        selected_plan = session.query(Plan).filter(Plan.id == plan_id).first()
        if not selected_plan:
            # optionally send error message to user
            return

        if not update.message.photo:
            await handle_payment_photo_missing(update, context)
        else:
            # حذف فلگ از context.user_data در صورت وجود
            context.user_data.pop(f'payment_plan_{plan_id}', None)

            # حالا plan_name رو مستقیماً پاس می‌دیم
            await handle_payment_photo_received(update, context, plan_id)
    except Exception as e:
        logging.error("Error from handle_payment function: %s", e, exc_info=True)
