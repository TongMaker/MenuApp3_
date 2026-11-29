"""Kitchen board: /?view=kitchen  (optional PIN via KITCHEN_PIN)."""
from __future__ import annotations

import hmac
import html
import os

import streamlit as st

import storage
from styles import hero
from utils import LATE_AFTER_MIN, bi, fmt_price, minutes_since, now

FILTERS = {"pending": "⏳ Pendientes 待做", "all": "📋 Todas 全部"}


def _pin() -> str:
    pin = os.environ.get("KITCHEN_PIN", "")
    if not pin:
        try:
            pin = str(st.secrets.get("KITCHEN_PIN", ""))
        except Exception:  # no secrets file configured
            pin = ""
    return pin


def _login(pin: str) -> bool:
    if st.session_state.get("kitchen_ok"):
        return True
    with st.form("pin-form"):
        typed = st.text_input("PIN", type="password", placeholder="PIN de cocina · 厨房密码")
        if st.form_submit_button(bi("Entrar", "进入"), width="stretch"):
            if hmac.compare_digest(typed, pin):
                st.session_state["kitchen_ok"] = True
                st.rerun()
            st.error("PIN incorrecto · 密码错误")
    return False


# -------------------------------------------------------------- actions
def _set_closing(table: str, value: bool) -> None:
    st.session_state[f"closing-{table}"] = value


def _close_table(table: str) -> None:
    storage.clear_table(int(table))
    st.session_state[f"closing-{table}"] = False


# ---------------------------------------------------------------- board
def _ticket(table: str, items: list[dict]) -> None:
    pending = [i for i in items if i["status"] == storage.PENDING]
    total = sum(i["qty"] * i["unit_price"] for i in items)

    with st.container(border=True):
        if pending:
            age = minutes_since(min(i["created_at"] for i in pending))
            late = " late" if age >= LATE_AFTER_MIN else ""
            ago = f'<span class="ago{late}">⏱ {age} min</span>'
        else:
            ago = '<span class="status done">✅ Todo listo 全部出餐</span>'
        st.markdown(f'<div class="ticket-head"><span class="t">🪑 Mesa {table} · 桌 {table}</span>{ago}</div>',
                    unsafe_allow_html=True)

        for it in items:
            done = it["status"] == storage.DONE
            with st.container(key=f"item-{it['id']}"):
                c_btn, c_txt = st.columns([1, 6], vertical_alignment="center")
                c_btn.button("↩️" if done else "✅", key=f"tg-{it['id']}", width="stretch",
                             help="Deshacer · 撤销" if done else "Marcar listo · 出餐",
                             on_click=storage.set_status,
                             args=(int(table), it["id"], storage.PENDING if done else storage.DONE))
                note = f'<div class="note">📝 {html.escape(it["notes"])}</div>' if it["notes"] else ""
                cls = "done-text" if done else ""
                c_txt.markdown(
                    f'<div class="{cls}"><span class="k-qty">{it["qty"]}×</span> '
                    f'<span class="k-zh">{it["zh"]}</span><div class="k-es">{it["es"]}</div></div>{note}',
                    unsafe_allow_html=True,
                )

        c1, c2 = st.columns(2)
        if pending:
            c1.button("✅ Todo listo · 全部出餐", key=f"all-{table}", width="stretch",
                      on_click=storage.set_all_status, args=(int(table), storage.DONE))
        if st.session_state.get(f"closing-{table}"):
            st.warning(f"¿Cerrar la mesa {table}? Se borrarán sus pedidos. · 确认关桌？")
            y, n = st.columns(2)
            y.button("Sí, cerrar 是", key=f"yes-{table}", type="primary", width="stretch",
                     on_click=_close_table, args=(table,))
            n.button("No 否", key=f"no-{table}", width="stretch", on_click=_set_closing, args=(table, False))
        else:
            c2.button("🧹 Cerrar mesa · 关桌", key=f"close-{table}", width="stretch",
                      on_click=_set_closing, args=(table, True))
        st.caption(f"Total: {fmt_price(total)}")


@st.fragment(run_every=3)
def _board(filter_key: str) -> None:
    """Auto-refreshing part only: the rest of the page is not re-run."""
    data = {t: items for t, items in storage.load_all().items() if items}
    pending_items = sum(i["qty"] for items in data.values() for i in items if i["status"] == storage.PENDING)

    previous = st.session_state.get("kitchen_prev_pending")
    if previous is not None and pending_items > previous:
        st.toast("Nuevo pedido · 新订单", icon="🔔")
    st.session_state["kitchen_prev_pending"] = pending_items

    c1, c2, c3 = st.columns(3)
    c1.metric("Mesas activas 活跃桌", len(data))
    c2.metric("Pendientes 待做", pending_items)
    c3.metric("Hora 时间", now().strftime("%H:%M"))

    tickets = []
    for table, items in data.items():
        pend = [i["created_at"] for i in items if i["status"] == storage.PENDING]
        if filter_key == "pending" and not pend:
            continue
        # Tables with the oldest waiting dish first; fully served tables last.
        tickets.append(((0, min(pend)) if pend else (1, ""), int(table), table, items))
    tickets.sort(key=lambda t: (t[0], t[1]))

    if not tickets:
        st.markdown('<div class="empty"><div class="big">😌</div>Sin pedidos pendientes<br>没有待做的订单</div>',
                    unsafe_allow_html=True)
        if data:
            st.caption("Las mesas ya servidas están en «Todas», donde se pueden cerrar. · "
                       "已出餐的桌在“全部”中，可在那里关桌。")
        return

    left, right = st.columns(2)
    for n, (_, _, table, items) in enumerate(tickets):
        with (left if n % 2 == 0 else right):
            _ticket(table, items)


def render() -> None:
    hero("🔥 COCINA · 厨房", subtitle="Pulsa ✅ cuando el plato esté listo · 做好后点 ✅", kitchen=True)
    pin = _pin()
    if pin and not _login(pin):
        return
    filter_key = st.segmented_control("Filtro", list(FILTERS), default="pending", key="kitchen_filter",
                                      format_func=FILTERS.get, label_visibility="collapsed") or "pending"
    _board(filter_key)
