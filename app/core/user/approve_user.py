import asyncio
import logging

from app.core.discount.invalidate_discount import invalidate_discount
from app.core.license.announce_user_license import announce_user_license
from app.core.license.check_if_user_has_license import check_if_user_has_license
from app.core.license.create_new_license import create_new_license
from app.core.license.update_user_license import update_user_license
from app.core.subscription.add_user_subscription import add_user_subscription
from app.core.transaction.approve_transaction import approve_transaction
from app.core.user.check_if_user_has_sub import check_if_user_has_sub
from app.utils.get_setting import get_setting

async def approve_user(context, user_id, plan_id):
    try:
        await approve_transaction(user_id, plan_id)

        has_sub = await check_if_user_has_sub(user_id, plan_id)

        if not has_sub:
            await add_user_subscription(context, user_id, plan_id)

            has_license = await check_if_user_has_license(user_id , plan_id)

            if not has_license:
                await create_new_license(context, user_id, plan_id)

                await invalidate_discount(context, user_id)

                await announce_user_license(context, user_id, plan_id)
            else:
                await update_user_license(context, user_id, plan_id)

                await invalidate_discount(context, user_id)

                await announce_user_license(context, user_id, plan_id)
        else:
            await add_user_subscription(context, user_id, plan_id)

            await invalidate_discount(context, user_id)

            await announce_user_license(context, user_id, plan_id)

        message = await context.bot.send_message(
            chat_id=int(get_setting('PAYMENT_REVIEW_GROUP_ID')),
            text="✅ با موفقیت انجام شد."
        )
        await asyncio.sleep(1)
        await message.delete()

    except Exception as e:
        logging.error("Error from approve_user function: %s", e, exc_info=True)
