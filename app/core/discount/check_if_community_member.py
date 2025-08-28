from telegram.error import BadRequest

from app.utils.get_setting import get_setting

async def check_if_community_member(update, context):
    try:
        user_id = update.effective_user.id
        group_chat_id = int(get_setting("COMMUNITY_GROUP_ID"))

        member = await context.bot.get_chat_member(chat_id=group_chat_id, user_id=user_id)

        # وضعیت‌های معتبر عضویت: member، administrator، creator
        if member.status in ["member", "administrator", "creator"]:
            return True
        else:
            return False

    except BadRequest as e:
        # اگر کاربر عضو نباشد یا ربات به گروه دسترسی نداشته باشد
        return False
    except Exception as e:
        # لاگ خطا برای بررسی‌های بعدی
        import logging
        logging.error("Error in check_if_community_member: %s", e, exc_info=True)
        return False
