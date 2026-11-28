import json

import pytest

import storage
import utils


@pytest.fixture(autouse=True)
def orders_file(tmp_path, monkeypatch):
    path = tmp_path / "orders.json"
    monkeypatch.setattr(storage, "ORDERS_FILE", path)
    return path


LINE = {"dish_id": "s2d1", "es": "Rougamo", "zh": "肉夹馍", "qty": 2, "unit_price": 595, "notes": " sin cilantro "}


def test_add_and_read():
    assert storage.add_items(5, [LINE]) == 1
    (item,) = storage.table_items(5)
    assert item["qty"] == 2 and item["notes"] == "sin cilantro" and item["status"] == storage.PENDING
    assert storage.table_items(6) == []


def test_zero_quantity_lines_are_dropped():
    assert storage.add_items(1, [{**LINE, "qty": 0}]) == 0


def test_status_changes_do_not_clobber_other_tables():
    storage.add_items(1, [LINE])
    storage.add_items(2, [LINE])
    item_id = storage.table_items(1)[0]["id"]
    storage.set_status(1, item_id, storage.DONE)
    storage.add_items(2, [LINE])  # new order arrives afterwards
    assert storage.table_items(1)[0]["status"] == storage.DONE
    assert len(storage.table_items(2)) == 2


def test_set_all_and_clear():
    storage.add_items(3, [LINE, LINE])
    storage.set_all_status(3, storage.DONE)
    assert {i["status"] for i in storage.table_items(3)} == {storage.DONE}
    storage.clear_table(3)
    assert storage.table_items(3) == []


def test_loads_menuapp2_format(orders_file):
    orders_file.write_text(json.dumps({"4": [{"zh": "肉夹馍", "es": "Rougamo", "qty": 1, "price": "5,95 €"}]}),
                           encoding="utf-8")
    (item,) = storage.table_items(4)
    assert item["unit_price"] == 595 and item["status"] == storage.PENDING and item["id"]


def test_corrupt_file_is_kept_and_replaced(orders_file):
    orders_file.write_text("{not json", encoding="utf-8")
    assert storage.table_items(1) == []
    assert orders_file.with_name("orders.json.corrupt").exists()


def test_price_helpers():
    assert utils.fmt_price(1295) == "12,95 €"
    assert utils.parse_price("12,95 €") == 1295
    assert utils.parse_price("3,00 €") == 300


@pytest.mark.parametrize("raw,expected", [("7", 7), ("12", 12), ("0", None), ("31", None), ("abc", None), (None, None), ("1; drop", None)])
def test_parse_table(raw, expected):
    assert utils.parse_table(raw) == expected
