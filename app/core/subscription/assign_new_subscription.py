import logging
from app.core.license.limit_user_license import limit_user_license
from app.core.license.update_user_license import update_user_license

async def assign_new_subscription(context, sub):
    try:
        await limit_user_license(context, sub)
        context.bot_data[f'user_{sub.user_id}'] = sub.user
        await update_user_license(context, sub.user_id, sub.sub_type, True)
    except Exception as e:
        logging.error("❌ Error in assign_new_subscription: %s", e, exc_info=True)
