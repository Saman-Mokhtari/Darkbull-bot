import httpx
import logging
import os
from dotenv import load_dotenv

# بارگذاری فایل .env
load_dotenv()

async def fetch_dollar_price() -> int | None:
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        API_KEY = os.getenv("BRS_API_KEY")
        API_URL = f"https://BrsApi.ir/Api/Market/Gold_Currency.php?key={API_KEY}"

        async with httpx.AsyncClient(timeout=4) as client:
            response = await client.get(API_URL, headers=headers)

            # بررسی اینکه پاسخ واقعاً JSON هست
            if response.status_code != 200 or not response.text.strip().startswith('{'):
                logging.warning("❌ پاسخ نامعتبر از API دلار: %s", response.text[:300])
                return None

            data = response.json()

        currencies = data.get("currency", [])
        for item in currencies:
            if item.get("symbol") == "USD":
                return int(item.get("price"))

        logging.warning("⚠️ دلار در پاسخ API پیدا نشد.")
        return None

    except Exception:
        logging.warning("⛔ خطا در دریافت اطلاعات دلار از API.")
        return None
