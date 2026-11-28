"""Shared constants and small helpers."""
from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

BASE_DIR = Path(__file__).resolve().parent
TZ = ZoneInfo("Europe/Madrid")
RESTAURANT_NAME = "XI'AN GASTRONOMÍA"
NUM_TABLES = int(os.environ.get("NUM_TABLES", "30"))
ORDERS_FILE = Path(os.environ.get("ORDERS_FILE", BASE_DIR / "data" / "orders.json"))

# Minutes after which a pending order is highlighted in the kitchen.
LATE_AFTER_MIN = 10


def now() -> datetime:
    return datetime.now(TZ)


def fmt_price(cents: int) -> str:
    """1295 -> '12,95 €' (Spanish format)."""
    return f"{cents / 100:.2f}".replace(".", ",") + " €"


def parse_price(text: str | int | float) -> int:
    """'12,95 €' -> 1295. Numbers are treated as euros."""
    if isinstance(text, (int, float)):
        return round(float(text) * 100)
    cleaned = str(text).replace("€", "").replace(",", ".").strip()
    return round(float(cleaned) * 100)


def minutes_since(iso_ts: str) -> int:
    """Whole minutes elapsed since an ISO timestamp (0 if unparsable)."""
    try:
        then = datetime.fromisoformat(iso_ts)
    except (TypeError, ValueError):
        return 0
    if then.tzinfo is None:
        then = then.replace(tzinfo=TZ)
    return max(0, int((now() - then).total_seconds() // 60))


def parse_table(raw) -> int | None:
    """Validate a ?table= value. Returns the table number or None."""
    if isinstance(raw, list):
        raw = raw[0] if raw else None
    try:
        n = int(str(raw).strip())
    except (TypeError, ValueError):
        return None
    return n if 1 <= n <= NUM_TABLES else None


def bi(es: str, zh: str) -> str:
    """Bilingual label: 'Añadir · 加入'."""
    return f"{es} · {zh}"
