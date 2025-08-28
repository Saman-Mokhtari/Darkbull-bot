import logging
from app.database.models import get_session
from app.database.models import User

async def check_user_identity(update, context):
    try:
        session = get_session()
        context.user_data['user'] = session.query(User).filter(User.user_id == update.effective_user.id).first()
        if context.user_data['user'] is None:
            text = """دارکبول چیه و چی ارائه میده؟ 🌟

آیا به دنبال یک تجربه آموزشی متفاوت و جامع در عرصه معاملات مالی هستید؟ "کامیونیتی دارکبول" منحصر به فرد و جذاب است. اینجا همه چیز برای شما فراهم شده تا به مسیر موفقیت در معاملات مالی بپیوندید، از آموزش‌های بیسیک تا ادونس، همه به شما کمک خواهند کرد تا اطلاعات و مهارت‌های لازم را به دست آورید.

دوره بیسیک 📘 ما با ارائه مفاهیم اساسی اسمارت مانی شروع می‌شود، در حالی که دوره ادونس 📈 با جزئیات بیشتر و کیفیت بالاتری آماده شده است. هر هفته، وبینارهایی برگزار می‌شود که به شما امکان می‌دهد سوالاتتان را مستقیماً از مدرسان بپرسید و به پاسخ‌هایی جامع دست پیدا کنید.

همچنین، با ویدیوهای تکمیلی، ریکپ ویدیو، تحلیل و برک‌داون، و مارک اپ، همیشه به اطلاعات به‌روز و دقیق دست خواهید یافت. همه اینها فقط یک بخش از خدماتی است که در کامیونیتی دارکبول برای شما فراهم شده است. جهت ثبت نام و اطلاعات بیشتر، از منو زیر گزینه ثبت‌نام را انتخاب کنید و در این ماجرا شریک شوید. 🚀"""
            context.bot_data[f'{update.effective_user.id}_info'] = await context.bot.send_message(update.effective_user.id, text)
            return False
        return True
    except Exception as e:
        logging.error("Error from check_user_identity function: %s", e, exc_info=True)
