from app.database.models import get_session
import logging

async def update_user_sub_type(context, user_id, plan):
    try:
        session = get_session()
        context.bot_data[f'user_{user_id}'].sub_type = plan
        session.commit()
    except Exception as e:
        logging.error("Error from update_user_sub_type function: %s", e, exc_info=True)
