from app.database.models import get_session
from app.database.models import User
import logging
async def reset_user_data(update, context):
    try:
        session = get_session()
        context.user_data.clear()
        context.user_data['user'] = session.query(User).filter(User.user_id == update.effective_user.id).first()
    except Exception as e:
        logging.error("Error from reest_user_data function: %s", e, exc_info=True)
