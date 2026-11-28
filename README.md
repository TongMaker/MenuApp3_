# MenuApp3 · Xi'an Gastronomía

Table-side ordering app for the restaurant, in **Spanish + Chinese**. Customers scan the
QR code on their table, build an order on their phone and send it to the kitchen, which
sees it live on a tablet. An improved rebuild of MenuApp2 (same menu, photos and look).

## Run it

```bash
pip install -r requirements.txt
streamlit run app.py
```

| URL | Who | What |
|---|---|---|
| `/?table=7` | Customers | Menu → cart → order status for table 7. Put this URL in each table's QR code. |
| `/?view=kitchen` | Kitchen | Live board of orders. Tick a dish when it is ready; close a table when it has paid. |
| `/` | Anyone | Table picker (also used if a table number is invalid). |

## Settings (environment variables)

| Variable | Default | Purpose |
|---|---|---|
| `KITCHEN_PIN` | _(none)_ | If set, the kitchen board asks for this PIN. Can also go in `.streamlit/secrets.toml`. |
| `NUM_TABLES` | `30` | Number of tables. |
| `ORDERS_FILE` | `data/orders.json` | Where orders are stored. |

## What changed from MenuApp2

**Customers**
- Tap **＋** on a dish to add it (the old quantity box and ✓ button are gone). A bottom bar always shows the cart total.
- Cart with − / ＋ / delete per dish, a note per dish, and one clear **Send order** button.
- **My order** screen shows each dish as *Preparing* or *Ready*, updating by itself.
- Search, scrollable category chips, 🌶️ marks, bigger tap targets, works on small phones.
- Orders survive a page reload (they are read back from the server).

**Kitchen**
- Oldest waiting table first, with minutes waiting (red after 10 min), notes highlighted, a "new order" alert.
- One tap to mark a dish ready, "all ready" per table, and a confirm step before closing a table.
- Only the board refreshes (every 3 s); the whole page no longer reloads.
- Optional PIN.

**Bugs fixed**
- `?table=12` was read as table `1` (it took the first character). Table numbers are now validated.
- The kitchen saved a stale copy of *all* orders, so simultaneous actions could erase each other's changes. Writes are now locked, atomic and per-item.
- The teriyaki photo was a 6.8 MB `.JPG` that never matched its `.jpg` reference; it is now a 90 KB `.jpg`.
- Notes typed by customers are escaped before being shown (no HTML injection).
- Menu data fixes: *Arroz con pato asado* had another dish's description; "Acuarius" → "Aquarius".

**Code:** one 1,000-line `app.py` became small modules (`customer.py`, `kitchen.py`, `storage.py`, `menu_data.py`, `styles.py`, `utils.py`); 20 dependencies became 1; added tests.

## Editing the menu
Edit `menu_data.py`. Prices are in cents (`1295` = 12,95 €). Put a photo in `images/` and set
`"img": "images/name.jpg"`; dishes without a photo show an icon instead. 17 food dishes still
need a photo (their files were missing in MenuApp2 too); the 17 drinks never had one.

## Tests
```bash
pip install -r requirements-dev.txt
pytest
```

## Hosting and privacy
Orders are stored in a local JSON file, so run **one** copy of the app and keep `data/` on a
disk that persists. Streamlit Community Cloud wipes the disk on restart, so it is not suitable
for real orders. For a private setup, run it on a small server or the restaurant's own PC and
reach it over the local network or Tailscale.
