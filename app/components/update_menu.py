from telegram import InputMediaPhoto
import logging
from telegram.constants import ParseMode

async def update_menu(update, context, text, reply_markup=None, photo=None, parse_mode=None):
    try:
        # Delete the old message if it exists
        if 'menu' in context.user_data and context.user_data['menu']:
            try:
                await context.bot.delete_message(
                    chat_id=update.effective_user.id,
                    message_id=context.user_data['menu'].message_id
                )
            except Exception as e:
                logging.warning("Could not delete previous message: %s", e)

        # Send new message (photo or text depending on `photo`)
        if photo:
            # Send photo with caption
            sent = await context.bot.send_photo(
                chat_id=update.effective_user.id,
                photo=photo,
                caption=text,
                reply_markup=reply_markup,
                parse_mode=parse_mode or ParseMode.HTML
            )
        else:
            # Send text message
            sent = await context.bot.send_message(
                chat_id=update.effective_user.id,
                text=text,
                reply_markup=reply_markup,
                parse_mode=parse_mode or ParseMode.HTML
            )

        # Save the new message so it can be updated/deleted later
        context.user_data['menu'] = sent

    except Exception as e:
        logging.error("Error from update_menu function: %s", e, exc_info=True)
