from app.database.models import get_session, UsedDiscountCode
import logging

async def invalidate_discount(context, user_id):
    try:
        discount = context.bot_data.get(f'discount_data_{user_id}', False)
        if discount:
            # INSERT_YOUR_CODE
            session = get_session()
            used_discount = UsedDiscountCode(user_id=user_id, discount_code_id=discount.id)
            session.add(used_discount)
            session.commit()
    except Exception as e:
        logging.error("Error from invalidate_discount function: %s", e, exc_info=True)
        