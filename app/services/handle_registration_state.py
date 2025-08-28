import logging
from telegram import Update
from telegram.ext import ContextTypes
from app.core.user.finalize_registration import finalize_registration
from app.services.process_user_input import process_user_input
from app.utils.text_loader import load_texts

texts = load_texts('fa')

async def handle_registration_state(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if context.user_data['first_name_state']:
            await process_user_input(update, context, 'first_name', texts.get("GET_LASTNAME"))
        elif context.user_data['last_name_state']:
            await process_user_input(update, context, 'last_name', texts.get("GET_NUMBER"))
        elif context.user_data['number_state']:
            await process_user_input(update, context, 'number' , texts.get("GET_EMAIL"))
        elif context.user_data['email_state']:
            await finalize_registration(update, context)
    except Exception as e:
        logging.error("Error from registry_state function: %s", e, exc_info=True)
