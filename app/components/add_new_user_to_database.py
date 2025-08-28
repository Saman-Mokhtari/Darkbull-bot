from app.database.models import get_session
from app.database.models import User
import datetime
from app.components.timezone import TIMEZONE
import logging

async def add_new_user_to_database(update, context):
    try:
        session = get_session()
        context.user_data['user'] = User(
            user_id     =   f'{update.effective_user.id}',
            user_name   =   f'{update.effective_user.username}',
            joined_at   =   datetime.datetime.now(TIMEZONE).strftime('%Y-%m-%d %H:%M:%S')
            )
        session.add(context.user_data['user'])
        session.commit()
    except Exception as e:
        logging.error("Error from add_new_user_to_database function: %s", e, exc_info=True)
