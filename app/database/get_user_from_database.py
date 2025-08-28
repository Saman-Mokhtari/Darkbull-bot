import logging
from app.database.models import get_session, User
async def get_user_from_database(context, user_id):
    try:
        session = get_session()
        context.bot_data[f'user_{user_id}'] = session.query(User).filter(User.user_id == f'{user_id}').first()
    except Exception as e:
        logging.error("Error from get_user_from_database function: %s", e, exc_info=True)
