import logging
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.constants import ParseMode
from app.components.update_menu import update_menu
from app.core.admin.check_if_admin import check_if_admin  # Import the update_menu function

async def default_menu(update, context):
    try:
        # Define the keyboard layout
        context.user_data['keyboard'] = []

        if await check_if_admin(update, context):
            context.user_data['keyboard'].append([InlineKeyboardButton('دسترسی به پنل مدیریت 👤', url='https://google.com')])

        context.user_data['keyboard'].append([InlineKeyboardButton('تهیه اشتراک 💡', callback_data="subscribe")])
        context.user_data['keyboard'].append([
            InlineKeyboardButton('دارکبول چیه 🔍', callback_data="info"),
            InlineKeyboardButton('اشتراک‌های من 📚', callback_data="my_sub")
        ])
        context.user_data['keyboard'].append([InlineKeyboardButton('پشتیبانی 💬', url='https://t.me/DARKBULLFXManager')])

        context.user_data['reply_markup'] = InlineKeyboardMarkup(context.user_data['keyboard'])

        # Check if a menu message already exists
        if 'menu' in context.user_data and context.user_data['menu']:
            # Use update_menu to edit the latest message
            await update_menu(update, context, "<blockquote><b>📎 آیتم مورد نظر خود را از منو پایین انتخاب فرمایید</b></blockquote>", context.user_data['reply_markup'])
        else:
            # Send a new message if no menu exists
            context.user_data['menu'] = await context.bot.send_message(
                update.effective_user.id,
                "<blockquote><b>📎 آیتم مورد نظر خود را از منو پایین انتخاب فرمایید</b></blockquote>",
                reply_markup=context.user_data['reply_markup'],
                parse_mode=ParseMode.HTML
            )
    except Exception as e:
        logging.error("Error from default_menu function: %s", e, exc_info=True)
