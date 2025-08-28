import logging
import os
import requests
from app.database.models import get_session, Subscription, License, Plan, PlanSpot

async def limit_user_license(context, sub_id: int):
    try:
        session = get_session()

        # 1. گرفتن اشتراک
        subscription = session.query(Subscription).filter_by(id=sub_id).first()
        if not subscription:
            logging.warning("❌ Subscription with id=%s not found", sub_id)
            return

        course_id = subscription.course_id
        user_id = subscription.user_id

        # 2. یافتن لایسنس مربوط به این کاربر و این دوره
        license = session.query(License).filter_by(course_id=course_id, user_id=user_id).first()
        if not license:
            logging.warning("❌ License not found for user_id=%s and course_id=%s", user_id, course_id)
            return

        # 3. یافتن تمام پلن‌های دوره
        plans = session.query(Plan).filter_by(course_id=course_id).all()
        plan_ids = [p.id for p in plans]

        # 4. یافتن تمامی spot_id ها از PlanSpot
        plan_spots = session.query(PlanSpot).filter(PlanSpot.plan_id.in_(plan_ids)).all()
        spot_ids = [ps.spot.identifier for ps in plan_spots if ps.spot and ps.spot.identifier]

        if not spot_ids:
            logging.warning("⚠️ No spot_ids found for course_id=%s", course_id)
            return

        # 5. تنظیم URL و Header
        URL = f'https://panel.spotplayer.ir/license/edit/{license.license_id}'
        headers = {
            'Content-Type': 'application/json',
            '$API': os.getenv('API_KEY'),
            '$LEVEL': '-1'
        }

        # 6. ساخت Payload
        limit_data = {spot_id: "0" for spot_id in spot_ids}
        payload = {
            "data": {
                "limit": limit_data
            }
        }

        # 7. ارسال درخواست
        response = requests.post(URL, headers=headers, json=payload, timeout=30)
        response.raise_for_status()

    except requests.exceptions.RequestException as req_err:
        logging.error("HTTP error in limit_user_license: %s", req_err, exc_info=True)
    except Exception as e:
        logging.error("Unexpected error in limit_user_license: %s", e, exc_info=True)
