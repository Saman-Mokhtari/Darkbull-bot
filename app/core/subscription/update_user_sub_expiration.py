import datetime, logging
from app.database.models import get_session
async def update_user_sub_expiration(context, user_id, plan):
    try:
        session = get_session()
        if int(plan) == 1:
            context.bot_data[f'{user_id}_expiration_days'] = 30
        elif int(plan) == 2:
            context.bot_data[f'{user_id}_expiration_days'] = 90
        elif int(plan) == 3:
            context.bot_data[f'{user_id}_expiration_days'] = 180
        else:
            return
        if context.bot_data[f'user_{user_id}'].sub_expiration != None:
            context.bot_data[f'user_{user_id}'].sub_expiration = context.bot_data[f'user_{user_id}'].sub_expiration + datetime.timedelta(days = context.bot_data[f'{user_id}_expiration_days'])
            session.commit()
        else:
            context.bot_data[f'{user_id}_expiration'] = datetime.datetime.now() + datetime.timedelta(days = context.bot_data[f'{user_id}_expiration_days'])
            context.bot_data[f'user_{user_id}'].sub_expiration = context.bot_data[f'{user_id}_expiration'].strftime("%Y-%m-%d %H:%M:%S")
            session.commit()
    except Exception as e:
        logging.error("Error from update_user_sub_expiration function: %s", e, exc_info=True)
