from app.database.models import get_session, User
import logging

async def check_if_admin(update, context):
    try:
        session = get_session()
        user = session.query(User).filter(User.user_id == update.effective_user.id).first()
        if not user:
            return False

        if (user.is_admin or user.is_ceo == True):
            return True
        else:
            return False
    except Exception as e:
        logging.error("Error from check_if_admin function: %s", e, exc_info=True)
