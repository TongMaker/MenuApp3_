"""Xi'an Gastronomía – ordering app (Spanish + Chinese).

    /?table=7        customer page for table 7 (put this in each table's QR code)
    /?view=kitchen   kitchen board
    /                table picker
"""
import streamlit as st

import customer
import kitchen
from styles import hero, inject_css
from utils import NUM_TABLES, RESTAURANT_NAME, bi, parse_table

st.set_page_config(
    page_title="Xi'an Gastronomía",
    page_icon="🔥",
    layout="centered",
    initial_sidebar_state="collapsed",
)
inject_css()


def table_picker(error: str = "") -> None:
    hero(f"🔥 {RESTAURANT_NAME}", subtitle="Bienvenido · 欢迎光临")
    if error:
        st.warning(error)
    number = st.number_input(bi("¿En qué mesa estás?", "您在几号桌？"), min_value=1,
                             max_value=NUM_TABLES, value=1, step=1)
    if st.button(bi("Ver el menú", "查看菜单"), type="primary", width="stretch"):
        st.query_params["table"] = str(int(number))
        st.rerun()
    st.markdown('<div style="text-align:center;margin-top:28px;opacity:.5;font-size:.8rem">'
                '<a href="?view=kitchen" target="_self" style="color:inherit">Personal · 员工入口</a></div>',
                unsafe_allow_html=True)


view = st.query_params.get("view")
raw_table = st.query_params.get("table")
table = parse_table(raw_table)

if view == "kitchen":
    kitchen.render()
elif table:
    customer.render(table)
else:
    table_picker("Mesa no válida · 桌号无效" if raw_table else "")
