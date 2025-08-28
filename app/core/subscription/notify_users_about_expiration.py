import datetime, logging
from app.database.models import get_session, User
from sqlalchemy import and_
async def notify_users_about_expiration(context):
    try:
        session = get_session()
        # Get current datetime
        current_datetime = datetime.datetime.now()

        # Calculate datetime one day from now
        one_day_from_now = current_datetime + datetime.timedelta(days=1)

        # Query users whose subscription will expire one day from now
        users_to_notify = session.query(User).filter(and_(
            User.sub_expiration != None,
            User.sub_expiration < one_day_from_now
        )).all()

        # Send notification to users
        for user in users_to_notify:
            # Send notification to user (You need to implement this)
            # For example, you can send a message using your bot
            await context.bot.send_message(user.user_id, '🔚 تنها یک‌روز تا پایان اشتراک شما باقی‌مانده است. \n لطفا در صورت تمایل به استفاده از سرویس نسبت به تمدید اشتراک اقدام فرمایید.')
    except Exception as e:
        logging.error("Error from notify_users_about_expiration function: %s", e, exc_info=True)
