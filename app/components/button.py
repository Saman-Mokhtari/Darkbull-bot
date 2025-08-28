import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
import logging
from app.bot.handlers.start import start
from app.components.user_panel import user_panel
from app.core.transaction.process_transaction_action import process_transaction_action
from app.core.user.approve_user import approve_user
from app.components.default_menu import default_menu
from app.core.user.disapprove_user import disapprove_user
from app.core.user.edit_profile import edit_profile
from app.components.if_channel_joined import if_channel_joined
from app.core.license.user_license import user_license
from app.database.get_user_from_database import get_user_from_database
from app.database.models import  get_session
from app.components.subscribe import subscribe
from app.database.update_user_in_databse import update_user_in_database
from app.services.register import register
from app.services.handle_plan_selection import handle_plan_selection
from app.components.update_menu import update_menu
from app.services.handle_course_selection import handle_course_selection
from app.utils.text_loader import load_texts

texts = load_texts('fa')

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        session = get_session()
        query = update.callback_query
        await query.answer()
        context.user_data['data'] = query.data
        #entekhab khraide eshterak

        if context.user_data['data'] == 'subscribe':
            try:
                if(await register(update, context)):
                    context.user_data.pop('selected_plan', None)
                    context.user_data.pop('selected_course', None)
                    context.user_data.pop('plan', None)
                    if context.bot_data.get(f'{update.effective_user.id}_info', False):
                        try:
                            if context.bot_data[f'{update.effective_user.id}_info']:
                                await context.bot_data[f'{update.effective_user.id}_info'].delete()
                                context.bot_data.pop(f'{update.effective_user.id}_info')
                        except Exception as e:
                            logging.error("Error deleting info message: %s", e, exc_info=True)
                    await subscribe(update, context)
            except Exception as e:
                logging.error("Error from subscribe data: %s", e, exc_info=True)


        elif context.user_data['data'].startswith('course_'):
            course_id = context.user_data['data'].split('_')[-1]
            await handle_course_selection(update, context, course_id)


        elif context.user_data['data'].startswith("plan_"):
            await handle_plan_selection(update, context)

        #entehkabe eshterka silver


        elif context.user_data['data'].startswith('payment_plan_'):
            context.user_data['keyboard'] = [
                [InlineKeyboardButton('✖️ لغو', callback_data='cancel_payment')]
            ]
            context.user_data['reply_markup'] = InlineKeyboardMarkup(context.user_data['keyboard'])
            await update_menu(update, context, texts.get("SEND_SCREENSHOT"), context.user_data['reply_markup'])
            context.user_data[f'{context.user_data['data']}'] = True

        elif context.user_data['data'] == 'cancel_payment':
            await subscribe(update, context)

        #taide etelaate karbar
        elif context.user_data['data'] == 'verified':
            context.user_data.pop('registery_state', None)
            await update_user_in_database(update, context)
            if context.user_data.get('edit_profile', False):
                await update_menu(update, context, texts.get("SUCCESS_EDIT_PROFILE"))
                await asyncio.sleep(3)
                await user_panel(update, context)
            else:
                await update_menu(update, context, texts.get("SUCCESS_EDIT_PROFILE"))
                await asyncio.sleep(3)
                await subscribe(update, context)
        elif context.user_data['data'] == 'again':
            context.user_data.update({
                'first_name': None,
                'last_name': None,
                'number': None,
                'email': None,
                'first_name_state': True,
                'last_name_state': True,
                'number_state': True,
                'email_state': True,
                'registery_state': True,
            })
            await register(update, context)

        #approve kardane admin
        elif context.user_data['data'].startswith('approve_tx_'):
            transaction_id = int(context.user_data['data'].split('_')[-1])
            await process_transaction_action(context, transaction_id, action="approve")

        elif context.user_data['data'].startswith('reject_tx_'):
            transaction_id = int(context.user_data['data'].split('_')[-1])
            await process_transaction_action(context, transaction_id, action="reject")

        #namayeshe menu asli
        elif context.user_data['data'] == 'default_menu':
            await default_menu(update, context)
        elif context.user_data['data'] == 'my_sub':
            await user_panel(update, context)
        elif context.user_data['data'] == 'edit_profile':
            await edit_profile(update, context)
        elif context.user_data['data']  == 'my_license':
            await user_license(update, context)
        

        elif context.user_data['data'] == 'info':
            context.user_data['keyboard_markup'] = [
                [InlineKeyboardButton('بازگشت 🔄', callback_data="default_menu")]
            ]
            context.user_data['keyboard'] = InlineKeyboardMarkup(context.user_data['keyboard_markup'])
            text = """دارکبول چیه و چی ارائه میده؟ 🌟

آیا به دنبال یک تجربه آموزشی متفاوت و جامع در عرصه معاملات مالی هستید؟ "کامیونیتی دارکبول" منحصر به فرد و جذاب است. اینجا همه چیز برای شما فراهم شده تا به مسیر موفقیت در معاملات مالی بپیوندید، از آموزش‌های بیسیک تا ادونس، همه به شما کمک خواهند کرد تا اطلاعات و مهارت‌های لازم را به دست آورید.

دوره بیسیک 📘 ما با ارائه مفاهیم اساسی اسمارت مانی شروع می‌شود، در حالی که دوره ادونس 📈 با جزئیات بیشتر و کیفیت بالاتری آماده شده است. هر هفته، وبینارهایی برگزار می‌شود که به شما امکان می‌دهد سوالاتتان را مستقیماً از مدرسان بپرسید و به پاسخ‌هایی جامع دست پیدا کنید.

همچنین، با ویدیوهای تکمیلی، ریکپ ویدیو، تحلیل و برک‌داون، و مارک اپ، همیشه به اطلاعات به‌روز و دقیق دست خواهید یافت. همه اینها فقط یک بخش از خدماتی است که در کامیونیتی دارکبول برای شما فراهم شده است. جهت ثبت نام و اطلاعات بیشتر، از منو زیر گزینه ثبت‌نام را انتخاب کنید و در این ماجرا شریک شوید. 🚀"""
            await update_menu(update, context, text, context.user_data['keyboard'])

        elif context.user_data['data'] == 'expire':
            return
        elif context.user_data['data'] == 'reserved_subs':
            return
        elif context.user_data['data'] == 'active_sub':
            return
        elif context.user_data['data'] == 'inactive_sub':
            return


        elif context.user_data['data'] == 'discount':
            await update_menu(update, context, '🎟️ لطفا کد تخفیف خود را وارد کنید')
            context.user_data['discount_state'] = True

        #check kardane join bodane karbar
        elif context.user_data['data'] == "joined":
            await if_channel_joined(update, context, start_callback=start)

        
    except Exception as e:
        logging.error("Error from button function: %s", e, exc_info=True)
