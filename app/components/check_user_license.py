import logging
from app.database.models import License, User, get_session


async def check_user_license(context):
    try:
        session = get_session()
        check_user = session.query(License).filter(User.user_id == context.user_data['new_user_id'])
        if check_user:
            return True
        else:
            return False
    except Exception as e:
        logging.error("Error from check_user_llicense function: %s", e, exc_info=True)
