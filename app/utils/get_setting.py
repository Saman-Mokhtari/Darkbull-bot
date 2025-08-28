import json
from app.database.models import get_session, Setting

def get_setting(key, parse_json=False):
    session = get_session()
    setting = session.query(Setting).filter_by(key=key).first()
    if not setting:
        return None
    return json.loads(setting.value) if parse_json else setting.value
