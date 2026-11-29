---
name: menuapp3
description: Work on MenuApp3, the bilingual (Spanish + Chinese) Streamlit table-ordering app for Xi'an Gastronomía. Use when changing the menu, customer or kitchen screens, order storage, styling, tests or deployment of this repo.
---

# MenuApp3 · Xi'an Gastronomía

An improved rebuild of **MenuApp2**. Customers scan a QR code on their table, build an order on
their phone and send it to the kitchen, which sees it live on a tablet. The UI is **bilingual:
Spanish first, Chinese second** (`Añadir · 加入`). Keep every new label bilingual. Style is a
dark theme with red (`#FF4444`) and gold (`#FFB800`) accents, and green for "add / send".

## Routes

| URL | Screen | Code |
|---|---|---|
| `/?table=N` | Customer: menu, cart, my order | `customer.py` |
| `/?view=kitchen` | Kitchen board (optional PIN) | `kitchen.py` |
| `/` or invalid table | Table picker | `table_picker()` in `app.py` |

`app.py` only routes. Table numbers go through `utils.parse_table()` (1..`NUM_TABLES`).
Never index `st.query_params[...]` with `[0]`: it returns a string, and MenuApp2 read `"12"` as `"1"`.

## Files

```
app.py            router + page config
customer.py       menu, cart, order-status views (session-state cart)
kitchen.py        auto-refreshing board, PIN, close-table confirm
storage.py        orders JSON: lock + atomic writes, per-item updates
menu_data.py      SECTIONS list (prices in cents) + helpers (image_path, matches)
styles.py         all CSS + hero() header helper
utils.py          constants, price/time helpers, bi() bilingual label
.streamlit/config.toml   dark theme, hides toolbar
images/           dish photos (referenced from menu_data.py)
tests/            pytest: storage + AppTest page flows
data/orders.json  created at runtime, git-ignored
```

## Data model

**Menu** (`menu_data.SECTIONS`): sections `{id, icon, es, zh, dishes}`; dishes
`{id, es, zh, desc, price (cents), img, spicy}`. Ids are `s<section>d<dish>` (`s2d1`) and are
used as widget keys, cart keys and in stored orders, so **never renumber them**. Dishes with
`img: ""` or a missing file show an icon placeholder. The Spanish text is used for search too.

**Order item** (`storage.py`): `{id, dish_id, es, zh, qty, unit_price (cents), notes,
status ("pending"|"done"), created_at, batch}`. Stored as `{"<table>": [item, ...]}`.
`unit_price` is copied at order time so later menu price changes don't alter old orders.
Old MenuApp2 files (items with `"price": "5,95 €"`, no id) are migrated on load by `_normalize()`.

## Behaviour to preserve

**Customer**
- Cart lives in `st.session_state["cart_<table>"] = {dish_id: {"qty", "notes"}}`. Sending writes
  it to storage, clears it and switches to the "Pedido" view.
- Navigation is a `st.segmented_control` keyed `nav_<table>` (`menu`/`cart`/`orders`); it returns
  `None` when the active tab is tapped again, so `view = view or "menu"`.
- Add/±/delete/send use `on_click` callbacks. Callbacks may set widget state; code after a widget
  may not.
- The fixed "Ver carrito" bar is `st.container(key="cartbar")` styled via `.st-key-cartbar`.
- "Mi pedido" is a `@st.fragment(run_every=5)` so it refreshes without disturbing typing elsewhere.
- Customer notes are rendered with `html.escape()`. Keep escaping anything user-typed that goes
  into `unsafe_allow_html` markdown.

**Kitchen**
- Board is `@st.fragment(run_every=3)`; do not use full-page autorefresh.
- Tickets sort oldest waiting dish first; fully served tables go last and are hidden under the
  default "Pendientes" filter (shown under "Todas", where they can be closed).
- Waiting time turns red after `LATE_AFTER_MIN` (10). A toast fires when the pending count grows.
- Closing a table is two-step (`closing-<table>` flag). `KITCHEN_PIN` (env or `st.secrets`) gates
  the board using `hmac.compare_digest`.

## Storage rules (important)

Every change goes through `storage.py` functions (`add_items`, `set_status`, `set_all_status`,
`clear_table`). Each does read → modify → atomic write (`tempfile` + `os.replace`) under a
process-wide `RLock`. Never load the whole file in a page, change it and save it back: MenuApp2
did that and concurrent actions overwrote each other. A corrupt file is renamed to
`orders.json.corrupt` instead of being lost. This design assumes **one running app process**.

## Streamlit styling pitfalls (learned the hard way)

- The real `<button>` is nested inside `.stButton` wrappers: use `.stButton button`, never
  `.stButton > button`. Primary buttons are `button[data-testid="stBaseButton-primary"]`.
- `st.container(key="x")` adds class `st-key-x`; styling hooks use prefixes `st-key-dish-`,
  `st-key-line-`, `st-key-item-`, `st-key-cats`, `st-key-cartbar`, `st-key-send`. Keep widget
  keys that must not match those prefixes distinct (e.g. `add-…`, `tg-…`).
- Streamlit stacks columns on phones. The dish card, cart line and kitchen item rows force
  `flex-wrap: nowrap` and `min-width: 0` on their columns so image | text | button stay in one row.
- Markdown blocks inside cards need extra `padding-bottom`, otherwise Streamlit's negative margin
  lets text spill over the card border.
- Category pills sit in `.st-key-cats [role="radiogroup"]` made horizontally scrollable.
- `st.image` and buttons use `width="stretch"` (`use_container_width` is deprecated).
  `requirements.txt` needs `streamlit>=1.50`.
- A running `streamlit run` keeps imported modules cached; after editing `styles.py` or
  `customer.py`, restart the server before judging a screenshot.

## Common tasks

- **Add or change a dish:** edit `menu_data.py` (price in cents, new unique id), drop the photo in
  `images/` and set `img`. Use real `.jpg` extensions in lower case (Linux paths are case-sensitive)
  and keep photos around 900 px / under about 100 KB.
- **Change the number of tables:** set `NUM_TABLES` (default 30). QR codes point to `/?table=N`.
- **Add a UI string:** write it with `utils.bi("Español", "中文")` or inline `Español · 中文`.
- **Change colours:** edit the `:root` variables in `styles.py` and `.streamlit/config.toml`.
- **Move the orders file:** set `ORDERS_FILE`.

## Testing and verification

```bash
pip install -r requirements-dev.txt
pytest            # 21 tests, ~1 s
streamlit run app.py
```

- `tests/test_storage.py`: add/status/clear, no cross-table clobbering, MenuApp2 file migration,
  corrupt-file recovery, price and table parsing.
- `tests/test_app.py`: Streamlit `AppTest` flows: table picker, invalid table, `table=12` not
  truncated, add → cart → note → send, quantity controls, kitchen tick/close, PIN.
- Test files must set `ORDERS_FILE` to a temp path (see the autouse fixtures) so they never touch
  real orders.
- For visual checks, run the app with a temporary `ORDERS_FILE` and screenshot with Playwright at
  an iPhone viewport (customer) and about 1024×768 (kitchen).

## Deployment and privacy

- Orders are a local JSON file, so run **one** instance and keep `data/` on persistent disk.
  Streamlit Community Cloud resets its disk and is not suitable for real orders.
- For a private setup, run it on the restaurant's PC or a small server and reach it over the local
  network or Tailscale. Set `KITCHEN_PIN` so only staff open the kitchen board.
- Never commit `data/orders.json` or `.streamlit/secrets.toml` (both are in `.gitignore`).

## Differences from MenuApp2

- One 1,000-line `app.py` became small modules; about 20 dependencies became one.
- Tap-to-add menu, fixed cart bar, editable cart with per-dish notes, live order status for the
  customer, search and category chips.
- Kitchen: ordering by wait time, highlighted notes, one-tap ready, confirm before closing, PIN,
  partial refresh instead of full reload.
- Fixed: `?table=12` read as table 1; stale whole-file saves overwriting orders; a 6.8 MB `.JPG`
  that never matched its `.jpg` reference (now 90 KB); unescaped customer notes; the duck-rice
  description and the "Aquarius" typo.
- Known gaps: 17 food dishes still have no photo (the files were also missing in MenuApp2) and the
  17 drinks never had one.
