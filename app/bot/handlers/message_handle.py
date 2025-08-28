import asyncio
import logging
from telegram import Update
from telegram.ext import ContextTypes
from app.core.discount.apply_discount import apply_discount
from app.database.models import get_session
from app.services.handle_payment import handle_payment
from app.services.handle_registration_state import handle_registration_state
async def message_handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        session = get_session()

        if context.user_data.get('registery_state', False):
            await handle_registration_state(update, context)


        elif context.user_data.get('data', '').startswith("payment_plan_"):
            plan_id = int(context.user_data['data'].split('_')[-1])
            await handle_payment(update, context, plan_id)


        elif context.user_data.get('discount_state', False):
            try:
                if not update.message.text:
                    await update.message.delete()
                    await asyncio.sleep(0.15)
                    context.user_data['unsopported_format_discount'] = await context.bot.send_message(update.effective_user.id, 'لطفا کد تخفیف خود را در قالب متن ارسال کنید')
                    await asyncio.sleep(3)
                    await context.user_data['unsopported_format_discount'].delete()
                else:
                    await apply_discount(update, context, update.message.text.lower())
            except Exception as e:
                logging.error("Error from discount_state function: %s", e, exc_info=True)


    except Exception as e:
        logging.error("Error from message_handle function: %s", e, exc_info=True)



