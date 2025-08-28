import os
import requests
import logging
from app.core.license.insert_user_license import insert_user_license
from app.database.models import get_session, Plan, PlanSpot, User
from sqlalchemy.orm import joinedload

async def create_new_license(context, user_id, plan_id):
    try:
        session = get_session()

        # واکشی پلن
        plan = session.query(Plan).filter(Plan.id == plan_id).first()
        if not plan or not plan.course_id:
            return
        course_id = plan.course_id

        # دریافت همه Spot IDها
        all_spot_ids = list({
            ps.spot.identifier
            for p in session.query(Plan).filter_by(course_id=course_id).all()
            for ps in p.spots
            if ps.spot and ps.spot.identifier
        })

        selected_spot_ids = [
            ps.spot.identifier
            for ps in plan.spots
            if ps.spot and ps.spot.identifier
        ]

        limit_dict = {
            spot_id: "1-" if spot_id in selected_spot_ids else "0"
            for spot_id in all_spot_ids
        }

        # واکشی کاربر از دیتابیس
        user = session.query(User).filter_by(user_id=str(user_id)).first()
        if not user:
            return

        full_name = f"{user.first_name} {user.last_name}"
        phone_number = user.number

        # آماده‌سازی داده‌ها
        data = {
            "test": True,
            "course": all_spot_ids,
            "offline": 0,
            "name": full_name,
            "payload": "",
            "data": {
                "confs": 0,
                "limit": limit_dict
            },
            "watermark": {
                "position": 495,
                "reposition": 30,
                "margin": 48,
                "texts": [
                    {
                        "text": f"{full_name} \n {phone_number}",
                        "repeat": 1,
                        "font": 1,
                        "weight": 1,
                        "color": 2164260863,
                        "size": 48,
                        "stroke": {"color": 2164260863, "size": 1}
                    },
                ]
            },
            "device": {
                "p0": 2, "p1": 1, "p2": 0,
                "p3": 0, "p4": 1, "p5": 0, "p6": 0
            }
        }

        headers = {
            'Content-Type': 'application/json',
            '$API': os.getenv('API_KEY'),
            '$LEVEL': '-1'
        }

        response = requests.post(
            'https://panel.spotplayer.ir/license/edit/',
            headers=headers,
            json=data,
            timeout=30
        )

        if response.status_code == 200:
            fetched_license = response.json()
            await insert_user_license(context, user_id, course_id, fetched_license)
        else:
            logging.error("Error from create_new_license http error: %s", response.status_code, exc_info=True)

    except Exception as e:
        logging.error("Error from create_new_license function: %s", e, exc_info=True)
