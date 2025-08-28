import asyncio
import logging

from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.constants import ParseMode


async def if_channel_joined(update, context, start_callback=None):
    try:
        context.user_data['member_of_channel'] = await context.bot.get_chat_member('@DARKBULLFX', update.effective_user.id)
        if context.user_data['member_of_channel'].status == 'member' or context.user_data['member_of_channel'].status == 'creator' or context.user_data['member_of_channel'].status == 'administrator':
            if context.user_data.get('joined_message') is None:
                return True
            else:
                try:
                    await context.user_data['joined_message'].delete()
                    await start_callback(update, context)
                except Exception as e:
                    logging.error("Error from deleting_joined_message function: %s", e, exc_info=True)
                # await context.user_data['joined_message'].delete()
                return True
        else:
            if 'joined_message' in context.user_data:
                context.user_data['AlertMessage'] = await context.bot.send_message(update.effective_user.id, "شما همچنان عضو چنل نیستید😔")
                await asyncio.sleep(3)
                await context.user_data['AlertMessage'].delete()
                return False
            else:
                context.user_data['keyboard'] = [
                    [InlineKeyboardButton('Darkbull Fx 📈', url='https://t.me/DARKBULLFX')],
                    [InlineKeyboardButton('✅ عضو شدم', callback_data='joined')],
                ]
                context.user_data['reply_markup'] = InlineKeyboardMarkup(context.user_data['keyboard'])
                context.user_data['joined_message'] = await update.message.reply_text("""<b>دوست گرامی آکادمی دارکبول</b>

👋🏼خوش آمدید

<blockquote>لطفا جهت استفاده از خدمات روبات در چنل تلگرامی ما عضو شوید</blockquote>""", reply_markup=context.user_data['reply_markup'], parse_mode = ParseMode.HTML)
                return False
    except Exception as e:
        logging.error("Error from if_channel_joined function: %s", e, exc_info=True)
