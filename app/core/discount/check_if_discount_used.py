
import logging
from sqlalchemy import and_
from app.database.models import UsedDiscountCode, get_session


async def check_if_discount_used(update, context, discount_code):
    try:
        session = get_session()
        context.user_data['check_discount'] = session.query(UsedDiscountCode).filter(
            and_(
                UsedDiscountCode.user_id == context.user_data['user'].user_id,
                UsedDiscountCode.discount_code_id == context.bot_data[f'discount_data_{update.effective_user.id}'].id
            )
            ).first()

        if context.user_data['check_discount']:
            return True
        else:
            return False
    except Exception as e:
        logging.error("Error from check_if_discount_used function: %s", e, exc_info=True)
