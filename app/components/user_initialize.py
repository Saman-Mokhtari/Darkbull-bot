import asyncio
import logging

from app.components.add_new_user_to_database import add_new_user_to_database
from app.core.admin.check_if_admin import check_if_admin
from app.core.user.check_user_identity import check_user_identity
from app.components.reset_user_data import reset_user_data
from telegram import ReplyKeyboardRemove


async def user_initialize(update, context):
    try:
        if not await check_user_identity(update, context):
            await add_new_user_to_database(update, context)
            await reset_user_data(update, context)

    except Exception as e:
        logging.error("Error from user_initiallize function: %s", e, exc_info=True)
