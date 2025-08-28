import logging
from app.database.models import get_session, License, User
from sqlalchemy.orm import joinedload

async def insert_user_license(context, user_id, course_id, license):
    try:
        session = get_session()

        # fetch user with licenses relationship
        user = session.query(User).options(joinedload(User.licenses)).filter_by(user_id=str(user_id)).first()

        if not user:
            logging.warning(f"User with user_id={user_id} not found")

            return

        # create license object
        new_license = License(
            user_id=str(user_id),
            course_id=course_id,
            license_id=str(license['_id']),
            license_key=str(license['key'])
        )

        # append license to user and commit
        user.licenses.append(new_license)
        session.add(user)
        session.commit()

    except Exception as e:
        logging.error("Error from insert_user_license function: %s", e, exc_info=True)
