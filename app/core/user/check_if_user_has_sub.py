from sqlalchemy.orm import joinedload
from app.database.models import SubscriptionStatusEnum, get_session, User, Plan

async def check_if_user_has_sub(user_id, plan_id):
    try:
        session = get_session()

        # دریافت course_id از روی plan
        plan = session.query(Plan).filter_by(id=plan_id).first()
        if not plan or not plan.course_id:
            return False
        course_id = plan.course_id

        # دریافت اطلاعات کاربر و اشتراک‌ها
        user = session.query(User)\
            .options(joinedload(User.subscriptions))\
            .filter_by(user_id=user_id)\
            .first()

        
        if not user or not user.subscriptions:
            return False

        # بررسی اشتراک‌های فعال یا رزرو شده برای course_id مورد نظر
        return any(
            sub.course_id == course_id and sub.status in [SubscriptionStatusEnum.ACTIVE, SubscriptionStatusEnum.RESERVED]
            for sub in user.subscriptions
        )

    except Exception:
        return False
