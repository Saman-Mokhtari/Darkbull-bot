import logging

from dotenv import load_dotenv


def configure():
    try:
        load_dotenv()
    except Exception as e:
        logging.error("Error from configure function: %s", e, exc_info=True)
