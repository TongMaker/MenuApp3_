"""End-to-end checks of the Streamlit pages using Streamlit's AppTest."""
import pytest
from streamlit.testing.v1 import AppTest

import storage

ROOT = __file__.rsplit("/tests/", 1)[0]


@pytest.fixture(autouse=True)
def orders_file(tmp_path, monkeypatch):
    monkeypatch.setenv("ORDERS_FILE", str(tmp_path / "orders.json"))
    monkeypatch.delenv("KITCHEN_PIN", raising=False)
    import importlib, utils
    importlib.reload(utils); importlib.reload(storage)


def run(query):
    at = AppTest.from_file(f"{ROOT}/app.py", default_timeout=30)
    at.query_params.update(query)
    return at.run()


def test_table_picker_when_no_table():
    at = run({})
    assert not at.exception
    assert any("mesa" in n.label.lower() for n in at.number_input)


def test_invalid_table_shows_warning():
    at = run({"table": "99"})
    assert not at.exception and at.warning


def test_two_digit_table_is_not_truncated():
    """MenuApp2 read table "12" as "1"; make sure we show 12."""
    at = run({"table": "12"})
    assert not at.exception
    assert any("Mesa 12" in m.value for m in at.markdown)


def test_add_to_cart_and_send_order():
    at = run({"table": "5"})
    at.button(key="add-s2d1").click().run()
    at.button(key="add-s2d1").click().run()
    assert not at.exception
    assert at.session_state["cart_5"]["s2d1"]["qty"] == 2
    at.button(key="cartbar-btn").click().run()
    assert at.session_state["nav_5"] == "cart"
    at.text_input(key="note-5-s2d1").set_value("sin cilantro").run()
    at.button(key="send-btn").click().run()
    assert not at.exception
    (item,) = storage.table_items(5)
    assert (item["zh"], item["qty"], item["notes"], item["unit_price"]) == ("肉夹馍", 2, "sin cilantro", 595)
    assert at.session_state["cart_5"] == {}
    assert at.session_state["nav_5"] == "orders"


def test_cart_quantity_controls():
    at = run({"table": "3"})
    at.button(key="add-s1d1").click().run()
    at.button(key="cartbar-btn").click().run()
    at.button(key="plus-s1d1").click().run()
    assert at.session_state["cart_3"]["s1d1"]["qty"] == 2
    at.button(key="minus-s1d1").click().run()
    at.button(key="minus-s1d1").click().run()
    assert not at.exception and at.session_state["cart_3"] == {}


def test_kitchen_marks_item_done_and_closes_table():
    storage.add_items(8, [{"dish_id": "s2d1", "es": "Rougamo", "zh": "肉夹馍", "qty": 1, "unit_price": 595, "notes": "<b>x</b>"}])
    at = run({"view": "kitchen"})
    assert not at.exception
    item_id = storage.table_items(8)[0]["id"]
    at.button(key=f"tg-{item_id}").click().run()
    assert storage.table_items(8)[0]["status"] == storage.DONE
    # A fully served table leaves the "Pendientes" view; closing it happens under "Todas".
    assert not [b for b in at.button if b.key == "close-8"]
    at.session_state["kitchen_filter"] = "all"
    at.run()
    at.button(key="close-8").click().run()
    at.button(key="yes-8").click().run()
    assert storage.table_items(8) == []


def test_kitchen_pin(monkeypatch):
    monkeypatch.setenv("KITCHEN_PIN", "1234")
    at = run({"view": "kitchen"})
    assert not at.exception and at.text_input[0].label == "PIN"
    at.text_input[0].set_value("0000"); at.button[0].click().run()
    assert at.error
    at.text_input[0].set_value("1234"); at.button[0].click().run()
    assert at.session_state["kitchen_ok"] is True
