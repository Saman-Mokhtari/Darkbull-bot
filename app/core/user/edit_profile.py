import logging
from app.components.update_menu import update_menu
from app.utils.text_loader import load_texts

texts = load_texts("fa")  # فقط یک بار در ابتدای فایل لود کن

async def edit_profile(update, context):
    try:
        context.user_data.update({
            'first_name_state': True,
            'last_name_state': True,
            'number_state': True,
            'email_state': True,
            'registery_state': True,
            'edit_profile': True
        })
        await update_menu(update, context, texts.get("GET_FIRSTNAME", "🟢 لطفاً نام خود را وارد کنید."))
    except Exception as e:
        logging.error("Error from edit_profile function: %s", e, exc_info=True)
