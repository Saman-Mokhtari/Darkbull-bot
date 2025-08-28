import logging
import os
import requests
from app.database.models import get_session, Plan, User
from sqlalchemy.orm import joinedload

async def update_user_license(context, user_id, plan_id):
    try:
        session = get_session()

        # گرفتن پلن و course_id
        plan = session.query(Plan).filter(Plan.id == plan_id).first()
        if not plan:

            return
        if not plan.course_id:

            return

        course_id = plan.course_id

        # گرفتن تمام spot IDهای مربوط به همه پلن‌های این course
        all_spot_ids = list({
            ps.spot.identifier
            for p in session.query(Plan).filter_by(course_id=course_id).all()
            for ps in p.spots
            if ps.spot and ps.spot.identifier
        })

        # گرفتن spot IDهای همین پلن
        selected_spot_ids = [
            ps.spot.identifier
            for ps in plan.spots
            if ps.spot and ps.spot.identifier
        ]

        # ساخت دیکشنری limit
        limit_dict = {
            spot_id: "1-" if spot_id in selected_spot_ids else "0"
            for spot_id in all_spot_ids
        }

        # دریافت کاربر و لایسنس‌ها از دیتابیس (نه از context)
        user = session.query(User).options(joinedload(User.licenses)).filter_by(user_id=str(user_id)).first()
        if not user:

            return
        if not user.licenses:

            return

        matched_license = next((lic for lic in user.licenses if lic.course_id == course_id), None)
        if not matched_license:

            return

        license_id = matched_license.license_id

        # آماده‌سازی درخواست
        URL = f'https://panel.spotplayer.ir/license/edit/{license_id}'
        headers = {
            'Content-Type': 'application/json',
            '$API': os.getenv('API_KEY'),
            '$LEVEL': '-1'
        }
        data = {
            "data": {
                "limit": limit_dict
            }
        }

        response = requests.post(URL, headers=headers, json=data, timeout=30)

    except Exception as e:
        logging.error("Error from update_user_license function: %s", e, exc_info=True)
