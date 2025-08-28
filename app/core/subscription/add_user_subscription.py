import datetime, logging
from sqlalchemy.orm import joinedload
from app.components.timezone import TIMEZONE
from app.database.models import get_session, Subscription, User, Plan, SubscriptionStatusEnum

async def add_user_subscription(context, user_id, plan_id, reserved=False):
    try:
        session = get_session()

        plan = session.query(Plan).options(joinedload(Plan.course)).filter_by(id=plan_id).first()
        if not plan:
            logging.warning("Plan with ID %s not found", plan_id)
            return

        user = session.query(User).options(joinedload(User.subscriptions)).filter_by(user_id=str(user_id)).first()
        if not user:
            logging.warning("User with ID %s not found", user_id)
            return

        now = datetime.datetime.now(TIMEZONE)
        duration = int(plan.duration) * 30 if plan.duration else 3650  # 10 سال

        start_date = now
        if not reserved:
            # پیدا کردن آخرین تاریخ انقضای اشتراک‌های همین دوره با وضعیت ACTIVE یا RESERVED
            start_date = max(
                [sub.expiration_date for sub in user.subscriptions 
                 if sub.course_id == plan.course_id and sub.status in [SubscriptionStatusEnum.ACTIVE, SubscriptionStatusEnum.RESERVED]],
                default=now
            )

        # بررسی وجود اشتراک فعال برای همین دوره
        has_active = any(
            sub.course_id == plan.course_id and sub.status == SubscriptionStatusEnum.ACTIVE
            for sub in user.subscriptions
        )

        status = SubscriptionStatusEnum.RESERVED if has_active else SubscriptionStatusEnum.ACTIVE

        session.add(Subscription(
            user_id=str(user_id),
            course_id=plan.course_id,
            plan_id=plan.id,
            start_date=start_date,
            expiration_date=start_date + datetime.timedelta(days=duration),
            status=status
        ))
        session.commit()


    except Exception as e:
        logging.error("❌ Error from add_user_subscription function: %s", e, exc_info=True)
