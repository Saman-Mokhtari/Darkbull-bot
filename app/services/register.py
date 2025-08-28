import logging

from app.components.update_menu import update_menu
from app.utils.text_loader import load_texts
from app.database.models import User, get_session

texts = load_texts("fa")  # یا هر زبان دلخواه

async def register(update, context):
    try:
        session = get_session()
        user_id = str(update.effective_user.id)
        user = session.query(User).filter_by(user_id=user_id).first()

        if user and user.first_name:
            return True

        context.user_data.update({
            'first_name_state': True,
            'last_name_state': True,
            'number_state': True,
            'email_state': True,
            'registery_state': True,
        })

        await update_menu(update, context, texts.get("GET_FIRSTNAME", "🟢 لطفاً نام خود را وارد کنید."))
        return False

    except Exception as e:
        logging.error("Error from register function: %s", e, exc_info=True)
        return False
