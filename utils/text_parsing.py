import re


def extract_price_amount(text: str) -> str:
    return re.sub(r"[^\d]", "", text)


def extract_floor_area(text: str) -> str:
    m = re.search(r"(\d+)\s*m²", text)
    return m.group(1) if m else ""


def normalize_address(text: str) -> str:
    return text.strip()
