import subprocess, logging
from app.database.models import get_session
def init():
    try:
        subprocess.run(["python", "app/database/models.py"])
        global session
        session = get_session()
    except Exception as e:
        logging.error("Error from init function: %s", e, exc_info=True)
