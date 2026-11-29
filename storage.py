"""Order storage.

Orders live in one JSON file: {"<table>": [item, ...]}.

Every change is a read-modify-write done under a lock and saved atomically
(temp file + rename), so two tables ordering at the same moment, or the
kitchen ticking a dish while a customer confirms, can no longer overwrite
each other (the old version saved a stale copy of everything).

An item looks like:
    {"id", "dish_id", "es", "zh", "qty", "unit_price" (cents), "notes",
     "status" ("pending" | "done"), "created_at", "batch"}
"""
from __future__ import annotations

import json
import os
import tempfile
import threading
import uuid

from utils import NUM_TABLES, ORDERS_FILE, now, parse_price

PENDING = "pending"
DONE = "done"

_lock = threading.RLock()


def _empty() -> dict[str, list]:
    return {str(i): [] for i in range(1, NUM_TABLES + 1)}


def _normalize(data: dict) -> dict[str, list]:
    """Fill in missing fields so files from MenuApp2 still load."""
    out = _empty()
    for table, items in data.items():
        clean = []
        for it in items or []:
            it = dict(it)
            it.setdefault("id", uuid.uuid4().hex[:10])
            it.setdefault("dish_id", "")
            it.setdefault("notes", "")
            it.setdefault("created_at", now().isoformat())
            it.setdefault("batch", it["created_at"])
            it["status"] = DONE if it.get("status") == DONE else PENDING
            if "unit_price" not in it:
                it["unit_price"] = parse_price(it.get("price", 0))
            it.pop("price", None)
            clean.append(it)
        out[str(table)] = clean
    return out


def _read() -> dict[str, list]:
    try:
        with open(ORDERS_FILE, encoding="utf-8") as f:
            return _normalize(json.load(f))
    except FileNotFoundError:
        return _empty()
    except (json.JSONDecodeError, AttributeError):
        # Keep the unreadable file for inspection instead of losing it.
        os.replace(ORDERS_FILE, f"{ORDERS_FILE}.corrupt")
        return _empty()


def _write(data: dict[str, list]) -> None:
    ORDERS_FILE.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=ORDERS_FILE.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp, ORDERS_FILE)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


# ----------------------------------------------------------------- reads
def load_all() -> dict[str, list]:
    with _lock:
        return _read()


def table_items(table: int) -> list[dict]:
    return load_all().get(str(table), [])


# ---------------------------------------------------------------- writes
def add_items(table: int, lines: list[dict]) -> int:
    """Append a confirmed order. `lines` hold dish_id, es, zh, qty,
    unit_price and notes. Returns the number of items saved."""
    stamp = now().isoformat()
    new = [
        {
            "id": uuid.uuid4().hex[:10],
            "dish_id": ln["dish_id"],
            "es": ln["es"],
            "zh": ln["zh"],
            "qty": int(ln["qty"]),
            "unit_price": int(ln["unit_price"]),
            "notes": (ln.get("notes") or "").strip(),
            "status": PENDING,
            "created_at": stamp,
            "batch": stamp,
        }
        for ln in lines
        if int(ln["qty"]) > 0
    ]
    with _lock:
        data = _read()
        data[str(table)].extend(new)
        _write(data)
    return len(new)


def set_status(table: int, item_id: str, status: str) -> None:
    with _lock:
        data = _read()
        for it in data[str(table)]:
            if it["id"] == item_id:
                it["status"] = status
        _write(data)


def set_all_status(table: int, status: str) -> None:
    with _lock:
        data = _read()
        for it in data[str(table)]:
            it["status"] = status
        _write(data)


def clear_table(table: int) -> None:
    """Close a table: remove all of its orders."""
    with _lock:
        data = _read()
        data[str(table)] = []
        _write(data)
