"""Customer page: /?table=N  (menu → cart → my order)."""
from __future__ import annotations

import html
from datetime import datetime

import streamlit as st

import menu_data as md
import storage
from styles import hero
from utils import RESTAURANT_NAME, bi, fmt_price

MAX_QTY = 20
NAV = {
    "menu": "📋 Menú 菜单",
    "cart": "🛒 Carrito 购物车",
    "orders": "🧾 Pedido 已点",
}


# ----------------------------------------------------------- cart state
def _cart(table: int) -> dict:
    """{dish_id: {"qty": int, "notes": str}} for this table (per browser)."""
    return st.session_state.setdefault(f"cart_{table}", {})


def _totals(cart: dict) -> tuple[int, int]:
    count = sum(line["qty"] for line in cart.values())
    cents = sum(line["qty"] * md.DISHES_BY_ID[d]["price"] for d, line in cart.items())
    return count, cents


def _add(table: int, dish_id: str) -> None:
    line = _cart(table).setdefault(dish_id, {"qty": 0, "notes": ""})
    line["qty"] = min(line["qty"] + 1, MAX_QTY)
    dish = md.DISHES_BY_ID[dish_id]
    st.toast(f"{dish['zh']} · {line['qty']}", icon="✅")


def _change(table: int, dish_id: str, delta: int) -> None:
    cart = _cart(table)
    if dish_id not in cart:
        return
    qty = min(cart[dish_id]["qty"] + delta, MAX_QTY)
    if qty <= 0:
        del cart[dish_id]
    else:
        cart[dish_id]["qty"] = qty


def _remove(table: int, dish_id: str) -> None:
    _cart(table).pop(dish_id, None)


def _clear(table: int) -> None:
    _cart(table).clear()


def _go(table: int, view: str) -> None:
    st.session_state[f"nav_{table}"] = view


def _send(table: int) -> None:
    cart = _cart(table)
    lines = []
    for dish_id, line in cart.items():
        dish = md.DISHES_BY_ID[dish_id]
        notes = st.session_state.get(f"note-{table}-{dish_id}", line["notes"])
        lines.append(
            {
                "dish_id": dish_id,
                "es": dish["es"],
                "zh": dish["zh"],
                "qty": line["qty"],
                "unit_price": dish["price"],
                "notes": notes,
            }
        )
    if not lines:
        return
    storage.add_items(table, lines)
    cart.clear()
    _go(table, "orders")
    st.toast("Pedido enviado a cocina · 已送到厨房", icon="🎉")


# ---------------------------------------------------------------- views
def _dish_card(table: int, dish: dict, in_cart: int) -> None:
    with st.container(key=f"dish-{dish['id']}"):
        c_img, c_txt, c_btn = st.columns([2, 5, 2], vertical_alignment="center")
        with c_img:
            path = md.image_path(dish)
            if path:
                st.image(str(path), width="stretch")
            else:
                st.markdown(f'<div class="noimg">{dish["icon"][:2]}</div>', unsafe_allow_html=True)
        with c_txt:
            spicy = '<span title="Picante · 辣">🌶️</span>' if dish["spicy"] else ""
            chip = f'<span class="chip">×{in_cart}</span>' if in_cart else ""
            desc = f'<div class="dish-desc">{html.escape(dish["desc"])}</div>' if dish["desc"] else ""
            st.markdown(
                f'<div class="dish-zh">{dish["zh"]}</div>'
                f'<div class="dish-es">{dish["es"]}</div>{desc}'
                f'<div class="meta"><span class="price">{fmt_price(dish["price"])}</span>{spicy}{chip}</div>',
                unsafe_allow_html=True,
            )
        with c_btn:
            st.button("＋", key=f"add-{dish['id']}", on_click=_add, args=(table, dish["id"]),
                      help="Añadir · 加入", width="stretch")


def _menu_view(table: int, cart: dict) -> None:
    query = st.text_input("Buscar", key=f"q-{table}", label_visibility="collapsed",
                          placeholder="🔍 Buscar plato… 搜索菜品")
    section_ids = ["all"] + [s["id"] for s in md.SECTIONS]
    names = {"all": "Todo 全部", **{s["id"]: f"{s['icon'][:1]} {s['es']}" for s in md.SECTIONS}}
    with st.container(key="cats"):
        chosen = st.pills("Categoría", section_ids, default="all", key=f"cat-{table}",
                          format_func=names.get, label_visibility="collapsed")

    shown = 0
    for section in md.SECTIONS:
        if not query.strip() and chosen not in (None, "all", section["id"]):
            continue
        dishes = [d for d in section["dishes"] if md.matches(d, query)]
        if not dishes:
            continue
        st.markdown(
            f'<div class="section-title">{section["icon"]} {section["es"]} '
            f'<small>· {section["zh"]}</small></div>',
            unsafe_allow_html=True,
        )
        for d in dishes:
            _dish_card(table, md.DISHES_BY_ID[d["id"]], cart.get(d["id"], {}).get("qty", 0))
            shown += 1
    if not shown:
        st.markdown('<div class="empty"><div class="big">🔎</div>Sin resultados · 没有找到</div>',
                    unsafe_allow_html=True)


def _cart_view(table: int, cart: dict) -> None:
    if not cart:
        st.markdown('<div class="empty"><div class="big">🛒</div>Tu carrito está vacío<br>'
                    "购物车是空的</div>", unsafe_allow_html=True)
        st.button(bi("Ver el menú", "查看菜单"), on_click=_go, args=(table, "menu"), width="stretch")
        return

    st.markdown('<div class="section-title">🛒 Tu pedido <small>· 你的订单</small></div>',
                unsafe_allow_html=True)
    for dish_id, line in list(cart.items()):
        dish = md.DISHES_BY_ID[dish_id]
        with st.container(key=f"line-{dish_id}"):
            st.markdown(f'<div class="dish-zh">{dish["zh"]}</div><div class="dish-es">{dish["es"]}</div>',
                        unsafe_allow_html=True)
            c_minus, c_qty, c_plus, c_del, c_sum = st.columns([1, 1, 1, 1, 2], vertical_alignment="center")
            c_minus.button("−", key=f"minus-{dish_id}", on_click=_change, args=(table, dish_id, -1),
                           width="stretch")
            c_qty.markdown(f'<div class="qty">{line["qty"]}</div>', unsafe_allow_html=True)
            c_plus.button("＋", key=f"plus-{dish_id}", on_click=_change, args=(table, dish_id, 1),
                          width="stretch", disabled=line["qty"] >= MAX_QTY)
            c_del.button("🗑️", key=f"del-{dish_id}", on_click=_remove, args=(table, dish_id),
                         help="Quitar · 删除", width="stretch")
            c_sum.markdown(f'<div style="text-align:right"><span class="price">'
                           f'{fmt_price(line["qty"] * dish["price"])}</span></div>', unsafe_allow_html=True)
            line["notes"] = st.text_input(
                "Notas", value=line["notes"], key=f"note-{table}-{dish_id}", max_chars=120,
                placeholder="Notas: sin cilantro… 备注：不要香菜…",
                label_visibility="collapsed",
            )

    count, cents = _totals(cart)
    st.markdown(f'<div class="total"><small>TOTAL · {count} platos 道菜</small>{fmt_price(cents)}</div>',
                unsafe_allow_html=True)
    with st.container(key="send"):
        st.button("✅ Enviar pedido a cocina · 确认下单", type="primary", key="send-btn",
                  on_click=_send, args=(table,), width="stretch")
    st.button("Vaciar carrito · 清空", key="clear-cart", on_click=_clear, args=(table,), width="stretch")
    st.caption("El pedido llega directamente a la cocina. · 订单将直接送到厨房。")


@st.fragment(run_every=5)
def _orders_view(table: int) -> None:
    """Confirmed orders for this table; refreshes by itself every 5 s."""
    items = storage.table_items(table)
    if not items:
        st.markdown('<div class="empty"><div class="big">🧾</div>Todavía no has pedido nada<br>'
                    "还没有点菜</div>", unsafe_allow_html=True)
        st.button(bi("Ver el menú", "查看菜单"), key="orders-to-menu", on_click=_go,
                  args=(table, "menu"), width="stretch")
        return

    batches: dict[str, list] = {}
    for it in items:
        batches.setdefault(it["batch"], []).append(it)

    for batch, rows in batches.items():
        try:
            when = datetime.fromisoformat(batch).strftime("%H:%M")
        except ValueError:
            when = ""
        st.markdown(f'<div class="section-title">Pedido de las {when} <small>· {when} 下单</small></div>',
                    unsafe_allow_html=True)
        for it in rows:
            done = it["status"] == storage.DONE
            badge = ('<span class="status done">✅ Listo 已出餐</span>' if done
                     else '<span class="status pending">👨‍🍳 Preparando 制作中</span>')
            note = f'<div class="dish-desc">📝 {html.escape(it["notes"])}</div>' if it["notes"] else ""
            st.markdown(
                f'<div class="row"><div class="l"><b>{it["qty"]}× {it["zh"]}</b>'
                f'<div class="dish-es">{it["es"]}</div>{note}{badge}</div>'
                f'<div class="r">{fmt_price(it["qty"] * it["unit_price"])}</div></div>',
                unsafe_allow_html=True,
            )

    total = sum(it["qty"] * it["unit_price"] for it in items)
    pending = sum(it["qty"] for it in items if it["status"] == storage.PENDING)
    st.markdown(f'<div class="total"><small>TOTAL MESA · 本桌合计</small>{fmt_price(total)}</div>',
                unsafe_allow_html=True)
    if pending:
        st.caption(f"👨‍🍳 {pending} en preparación · {pending} 份制作中")
    else:
        st.caption("✅ Todo listo · 全部出餐")
    st.caption("Para pedir la cuenta, avisa al camarero. · 结账请呼叫服务员。")


# ----------------------------------------------------------------- page
def render(table: int) -> None:
    hero(f"🔥 {RESTAURANT_NAME}", badge=f"🪑 Mesa {table} · 桌号 {table}")

    cart = _cart(table)
    count, cents = _totals(cart)

    nav_key = f"nav_{table}"
    st.session_state.setdefault(nav_key, "menu")
    view = st.segmented_control(
        "Navegación", list(NAV), key=nav_key, label_visibility="collapsed", width="stretch",
        format_func=lambda k: NAV[k] + (f" ({count})" if k == "cart" and count else ""),
    )
    view = view or "menu"  # tapping the active tab again deselects it

    if view == "menu":
        _menu_view(table, cart)
    elif view == "cart":
        _cart_view(table, cart)
    else:
        _orders_view(table)

    if count and view != "cart":
        with st.container(key="cartbar"):
            st.button(f"🛒 Ver carrito · {count} · {fmt_price(cents)}  ·  查看购物车",
                      key="cartbar-btn", on_click=_go, args=(table, "cart"), type="primary", width="stretch")
