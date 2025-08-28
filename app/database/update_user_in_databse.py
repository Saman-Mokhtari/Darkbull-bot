from app.database.models import get_session, User
import logging

async def update_user_in_database(update, context):
    try:
        session = get_session()

        # گرفتن id عددی از user آبجکت ذخیره‌شده
        raw_user = context.user_data.get("user")
        if not raw_user:
            logging.warning("No user object found in context.user_data")
            return

        # از روی آبجکت جداشده فقط id بگیر
        id = raw_user.id
        if not id:
            logging.warning("User object in context has no id")
            return

        # فچ جدید از session
        context.user_data['user'] = session.query(User).filter_by(id=int(id)).first()
        if not context.user_data['user']:
            logging.warning(f"User with id={id} not found in DB")
            return

        # آپدیت فیلدها
        context.user_data['user'].first_name = context.user_data.get('first_name', context.user_data['user'].first_name)
        context.user_data['user'].last_name = context.user_data.get('last_name', context.user_data['user'].last_name)
        context.user_data['user'].number = context.user_data.get('number', context.user_data['user'].number)
        context.user_data['user'].email = context.user_data.get('email', context.user_data['user'].email)

        session.commit()
        

    except Exception as e:
        logging.error("Error from update_user_in_database function: %s", e, exc_info=True)
