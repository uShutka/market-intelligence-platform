import re


def normalize_product_name(name: str) -> str:
    normalized = name.casefold()
    normalized = re.sub(r"[^a-zа-я0-9]+", " ", normalized)
    return re.sub(r"\s+", " ", normalized).strip()
