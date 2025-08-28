import logging
from app.core.subscription.add_user_subscription import add_user_subscription
from app.database.models import get_session, Plan  # اضافه شده

async def update_user_sub(context, user_id, plan_id, course_id, reserved=False):
    try:
        # گرفتن course_id مرتبط با این plan_id
        session = get_session()
        await add_user_subscription(context, user_id, plan_id, course_id, reserved)
        

    except Exception as e:
        logging.error("Error from update_user_sub function: %s", e, exc_info=True)
        
