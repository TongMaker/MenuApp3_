"""Dark red-and-gold theme, mobile first."""
import streamlit as st

CSS = """
<style>
:root {
    --red: #FF4444;
    --gold: #FFB800;
    --green: #10B981;
    --card: #141414;
    --line: rgba(255,255,255,.08);
    --muted: rgba(255,255,255,.55);
}

/* Hide Streamlit chrome */
header[data-testid="stHeader"], [data-testid="stToolbar"],
[data-testid="stDecoration"], #MainMenu, footer { display: none !important; }

.block-container {
    max-width: 760px !important;
    padding: 0 12px 110px !important;   /* room for the fixed cart bar */
}
body:has(.kitchen-page) .block-container { max-width: 1200px !important; padding-bottom: 40px !important; }

/* Never wrap columns on phones: image | text | button must stay in one row */
[class*="st-key-dish-"] [data-testid="stHorizontalBlock"],
[class*="st-key-line-"] [data-testid="stHorizontalBlock"],
[class*="st-key-item-"] [data-testid="stHorizontalBlock"] {
    flex-wrap: nowrap !important; gap: .6rem !important; align-items: center !important;
}
[class*="st-key-dish-"] [data-testid="stColumn"],
[class*="st-key-line-"] [data-testid="stColumn"],
[class*="st-key-item-"] [data-testid="stColumn"] { min-width: 0 !important; }

/* ── Headers ── */
.hero {
    margin: 0 -12px 12px; padding: 22px 16px 18px; text-align: center; position: relative;
    background: radial-gradient(ellipse at 50% 0%, rgba(255,68,68,.18), transparent 65%), #120707;
    border-bottom: 2px solid transparent;
    border-image: linear-gradient(90deg, transparent, var(--red) 25%, var(--gold) 75%, transparent) 1;
}
.hero.kitchen { background: radial-gradient(ellipse at 50% 0%, rgba(255,184,0,.14), transparent 65%), #120d02; }
.hero h1 {
    margin: 0; font-size: 1.5rem; font-weight: 900; letter-spacing: -.3px;
    background: linear-gradient(135deg, #FF6666, var(--gold));
    -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent;
}
.hero .badge {
    display: inline-block; margin-top: 10px; padding: 4px 16px; border-radius: 20px; font-weight: 700;
    font-size: .85rem; color: #FF9999; background: rgba(255,68,68,.1); border: 1px solid rgba(255,68,68,.3);
}
.hero p { margin: 8px 0 0; color: var(--muted); font-size: .85rem; }

/* ── Navigation (segmented control) & pills ── */
button[data-variant="segmented_control"] { min-height: 46px; font-weight: 700; font-size: .78rem; padding: 0 4px; }
.st-key-cats [role="radiogroup"] { flex-wrap: nowrap; overflow-x: auto; padding: 2px 0 6px; scrollbar-width: none; }
.st-key-cats [role="radiogroup"]::-webkit-scrollbar { display: none; }
.st-key-cats button[data-variant="pills"] { flex: 0 0 auto; min-height: 38px; font-size: .85rem; padding: 0 12px; }
.section-title {
    color: var(--gold); font-size: .78rem; font-weight: 800; letter-spacing: 1.6px; text-transform: uppercase;
    padding: 16px 2px 6px; border-bottom: 1px solid rgba(255,184,0,.15); margin-bottom: 8px;
}
.section-title small { color: var(--muted); font-weight: 600; letter-spacing: .5px; text-transform: none; }

/* ── Dish card ── */
[data-testid="stVerticalBlockBorderWrapper"]:has([class*="st-key-dish-"]),
[class*="st-key-dish-"], [class*="st-key-line-"], [class*="st-key-item-"] {
    background: var(--card); border-radius: 14px;
}
[class*="st-key-dish-"] { border: 1px solid var(--line); padding: 8px; margin-bottom: 8px; }
[class*="st-key-dish-"]:hover { border-color: rgba(255,68,68,.3); }
[class*="st-key-dish-"] [data-testid="stImage"] img {
    border-radius: 10px; aspect-ratio: 1/1; object-fit: contain; background: #000; width: 100%;
}
.noimg {
    aspect-ratio: 1/1; border-radius: 10px; display: flex; align-items: center; justify-content: center;
    font-size: 1.6rem; background: linear-gradient(135deg, #1f1f1f, #161616); border: 1px dashed var(--line);
}
.dish-zh { font-weight: 800; font-size: 1rem; line-height: 1.25; }
.dish-es { color: var(--muted); font-size: .82rem; line-height: 1.3; }
.dish-desc { color: rgba(255,255,255,.4); font-size: .74rem; line-height: 1.3; margin-top: 2px; }
.price {
    display: inline-block; padding: 1px 9px; border-radius: 12px; font-weight: 800;
    font-size: .85rem; color: #1a1000; background: linear-gradient(135deg, var(--gold), #E88A00);
}
.chip {
    display: inline-block; padding: 1px 8px; border-radius: 12px; font-size: .72rem;
    font-weight: 800; color: #fff; background: var(--green);
}

[class*="st-key-dish-"] [data-testid="stMarkdownContainer"],
[class*="st-key-item-"] [data-testid="stMarkdownContainer"] { padding-bottom: .7rem; }
.meta { display: flex; align-items: center; gap: 6px; margin-top: 6px; flex-wrap: wrap; }
.meta .price, .meta .chip { margin: 0; }

/* ── Buttons ── */
.stButton button {
    min-height: 44px; border-radius: 12px; font-weight: 700; border: 1px solid var(--line);
    transition: transform .12s ease;
}
.stButton button:active { transform: scale(.97); }
.stButton button[data-testid="stBaseButton-primary"] {
    background: linear-gradient(135deg, var(--red), #CC1111); border: none; color: #fff;
    box-shadow: 0 4px 14px rgba(255,68,68,.3);
}
/* The round "+" add button on each dish */
[class*="st-key-dish-"] .stButton button {
    min-height: 48px; width: 100%; font-size: 1.5rem; padding: 0;
    background: linear-gradient(135deg, var(--green), #047857); border: none; color: #fff;
}
.st-key-send .stButton button { min-height: 54px; font-size: 1.05rem; }
.st-key-send .stButton button {
    background: linear-gradient(135deg, var(--green), #047857); box-shadow: 0 6px 18px rgba(16,185,129,.35);
}

/* ── Fixed cart bar ── */
.st-key-cartbar {
    position: fixed; left: 0; right: 0; bottom: 0; z-index: 1000; padding: 10px 12px calc(10px + env(safe-area-inset-bottom));
    background: linear-gradient(180deg, transparent, #080808 35%);
}
.st-key-cartbar > div { max-width: 736px; margin: 0 auto; }
.st-key-cartbar .stButton button {
    min-height: 56px; font-size: 1.05rem; background: linear-gradient(135deg, var(--red), #C80D0D);
    border: none; color: #fff; box-shadow: 0 8px 24px rgba(255,68,68,.45);
}

/* ── Cart lines & totals ── */
[class*="st-key-line-"] { border: 1px solid rgba(255,68,68,.25); border-left: 3px solid var(--red); padding: 10px; margin-bottom: 8px; }
.qty { text-align: center; font-weight: 900; font-size: 1.15rem; }
.total {
    margin: 12px 0; padding: 14px; border-radius: 14px; text-align: center; font-size: 1.4rem; font-weight: 900;
    background: linear-gradient(135deg, var(--red), #B50000); box-shadow: 0 6px 20px rgba(255,68,68,.3);
}
.total small { display: block; font-size: .72rem; font-weight: 700; opacity: .8; letter-spacing: 1px; }
.empty { text-align: center; color: var(--muted); padding: 40px 10px; }
.empty .big { font-size: 2.6rem; }

/* ── Order status ── */
.status { display: inline-block; padding: 1px 9px; border-radius: 12px; font-size: .72rem; font-weight: 800; white-space: nowrap; }
.status.pending { color: #FFB84D; background: rgba(255,184,0,.12); border: 1px solid rgba(255,184,0,.3); }
.status.done { color: #34D399; background: rgba(16,185,129,.12); border: 1px solid rgba(16,185,129,.3); }
.row { display: flex; justify-content: space-between; gap: 10px; padding: 8px 2px; border-bottom: 1px solid var(--line); }
.row .l { min-width: 0; } .row .r { text-align: right; white-space: nowrap; font-weight: 700; }

/* ── Kitchen ── */
[class*="st-key-item-"] { padding: 4px 6px; margin: 4px 0; border: 1px solid var(--line); }
.ticket-head { display: flex; justify-content: space-between; align-items: baseline; gap: 8px; }
.ticket-head .t { font-size: 1.2rem; font-weight: 900; color: var(--gold); }
.ago { font-size: .8rem; color: var(--muted); font-weight: 700; }
.ago.late { color: #fff; background: var(--red); padding: 1px 8px; border-radius: 10px; }
.k-qty { color: var(--gold); font-weight: 900; font-size: 1.1rem; }
.k-zh { font-weight: 800; } .k-es { color: var(--muted); font-size: .78rem; }
.note { margin-top: 2px; padding: 2px 8px; border-radius: 8px; font-weight: 700; font-size: .85rem; color: #FFD27A; background: rgba(255,184,0,.12); }
.done-text { text-decoration: line-through; opacity: .5; }
[data-testid="stMetric"] { background: var(--card); border: 1px solid var(--line); border-radius: 12px; padding: 10px; text-align: center; }

@media (max-width: 480px) { .hero h1 { font-size: 1.3rem; } .dish-zh { font-size: .95rem; } }
</style>
"""


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def hero(title: str, badge: str = "", subtitle: str = "", kitchen: bool = False) -> None:
    badge_html = f'<div class="badge">{badge}</div>' if badge else ""
    sub_html = f"<p>{subtitle}</p>" if subtitle else ""
    cls = "hero kitchen" if kitchen else "hero"
    marker = '<span class="kitchen-page"></span>' if kitchen else ""
    st.markdown(f'<div class="{cls}">{marker}<h1>{title}</h1>{badge_html}{sub_html}</div>', unsafe_allow_html=True)
