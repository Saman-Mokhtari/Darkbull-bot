from sqlalchemy.orm import joinedload
from app.database.models import get_session, Plan, User

async def check_if_user_has_license(user_id, plan_id):
    try:
        session = get_session()

        plan = session.query(Plan).filter_by(id=plan_id).first()
        if not plan or not plan.course_id:
            return False

        user = session.query(User).options(joinedload(User.licenses)).filter_by(user_id=str(user_id)).first()
        if not user or not user.licenses:
            return False

        return any(license.course_id == plan.course_id for license in user.licenses)

    except:
        return False
