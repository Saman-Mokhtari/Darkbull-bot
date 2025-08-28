import json

def load_texts(language="fa"):
    try:
        with open(f"app/texts/{language}.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}
