import datetime
from app.database.models import get_session, DiscountCode
import logging

async def check_discount_code_expiration(context):
    try:
        session = get_session()
        current_datetime = datetime.datetime.now()

        expired_codes = session.query(DiscountCode).filter(
            DiscountCode.expiry_date < current_datetime
        ).all()

        if expired_codes:
            for code in expired_codes:
                session.delete(code)

        session.commit()

    except Exception as e:
        logging.error("Error from check_discount_code_expiration function: %s", e, exc_info=True)
