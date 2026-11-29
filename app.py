"""
MedCycle BD — Medicine Take-Back & Safe Disposal Network
Conceptual dashboard UI for an academic poster (CSE Business Management System course).

ALL DATA IN THIS APP IS FICTIONAL DEMONSTRATION DATA.
This is a conceptual UI mockup, not a live medical-waste tracking system.

Run:
    pip install -r requirements.txt
    streamlit run app.py
"""

import math

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="MedCycle BD — Medicine Recovery Dashboard",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Brand palette
# ---------------------------------------------------------------------------
NAVY = "#163B65"
NAVY_DARK = "#0F2A4A"
EMERALD = "#16A085"
EMERALD_LIGHT = "#4FC3A1"
MINT = "#E8F6F1"
MINT_2 = "#D4EFE5"
GREY_BG = "#F5F7FA"
GREY_CARD = "#F8FAFC"
TEXT = "#1E293B"
MUTED = "#64748B"
AMBER = "#F2A541"
BLUE = "#3B82F6"
VIOLET = "#7C6FD8"

CAT_COLORS = {
    "Tablets": NAVY,
    "Capsules": EMERALD,
    "Syrups": EMERALD_LIGHT,
    "Injections": AMBER,
    "Other Medicines": "#94A3B8",
}

STATUS_STYLE = {
    "Collected": ("#E0ECFF", "#1D4ED8", "fa-box-archive"),
    "Under Verification": ("#FEF3C7", "#B45309", "fa-magnifying-glass"),
    "Sent for Processing": ("#EDE9FE", "#6D28D9", "fa-truck"),
    "Safely Processed": ("#DCFCE7", "#15803D", "fa-circle-check"),
}

DEMO_DATE = "Saturday, 28 November 2026"
PLOT_CONFIG = {
    "displaylogo": False,
    "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d", "toggleSpikelines"],
    # Camera icon in the chart toolbar exports a 3x high-resolution PNG (great for Canva)
    "toImageButtonOptions": {"format": "png", "scale": 3, "filename": "medcycle_chart"},
}

# ---------------------------------------------------------------------------
# Fictional sample data (embedded)
# ---------------------------------------------------------------------------
MONTHS = [
    "Dec 2025", "Jan 2026", "Feb 2026", "Mar 2026", "Apr 2026", "May 2026",
    "Jun 2026", "Jul 2026", "Aug 2026", "Sep 2026", "Oct 2026", "Nov 2026",
]
MONTHS_SHORT = [m.split()[0] for m in MONTHS]

# Monthly collected units (sum = 12,850)
MONTH_TOTALS = [700, 760, 820, 880, 940, 1010, 1080, 1150, 1230, 1310, 1440, 1530]
# Monthly safely processed units (sum = 10,420)
MONTH_PROCESSED = [480, 560, 640, 700, 770, 840, 900, 970, 1040, 1110, 1180, 1230]
# Cumulative registered pharmacy partners (ends at 245)
PARTNERS_CUM = [120, 128, 137, 147, 158, 168, 179, 191, 204, 218, 234, 245]
# Active collection centers (ends at 38)
CENTERS_CUM = [12, 14, 16, 18, 21, 23, 26, 28, 31, 33, 36, 38]
# Participating households per month (sum = 4,760)
HOUSEHOLDS = [180, 210, 245, 280, 320, 365, 410, 455, 505, 560, 590, 640]
# Properly documented disposal batches per month (sum = 186)
BATCHES = [6, 7, 9, 10, 12, 13, 15, 17, 19, 22, 25, 31]

CAT_SHARE = {"Tablets": 0.42, "Capsules": 0.24, "Syrups": 0.18, "Injections": 0.09, "Other Medicines": 0.07}


def build_monthly_category_df() -> pd.DataFrame:
    """Split monthly totals across categories with a small, deterministic seasonal drift."""
    rows = []
    for i, (month, total) in enumerate(zip(MONTHS, MONTH_TOTALS)):
        drift = {
            "Tablets": 0.0,
            "Capsules": 0.006 * math.cos(i / 2.0),
            "Syrups": 0.018 * math.sin((i + 1) / 1.9),  # seasonal cough/cold syrups
            "Injections": 0.004 * math.sin(i / 3.0),
            "Other Medicines": 0.003 * math.cos(i / 2.5),
        }
        shares = {k: CAT_SHARE[k] + drift[k] for k in CAT_SHARE}
        norm = sum(shares.values())
        units = {k: int(round(total * v / norm)) for k, v in shares.items()}
        units["Tablets"] += total - sum(units.values())  # keep exact monthly total
        for cat, u in units.items():
            rows.append({"Month": month, "MonthShort": MONTHS_SHORT[i], "Category": cat, "Units": u})
    return pd.DataFrame(rows)


MONTHLY_CAT = build_monthly_category_df()
CAT_TOTALS = MONTHLY_CAT.groupby("Category", sort=False)["Units"].sum().reindex(list(CAT_COLORS))

CITIES = pd.DataFrame(
    {
        "City": ["Dhaka", "Chattogram", "Sylhet", "Rajshahi", "Khulna"],
        "Lat": [23.8103, 22.3569, 24.8949, 24.3745, 22.8456],
        "Lon": [90.4125, 91.7832, 91.8687, 88.6042, 89.5403],
        "Centers": [14, 9, 5, 5, 5],               # sum = 38
        "Pharmacies": [98, 56, 31, 30, 30],        # sum = 245
        "Collected": [5420, 3180, 1390, 1460, 1400],  # sum = 12,850
        "Processed": [4450, 2560, 1120, 1180, 1110],  # sum = 10,420
        "Label": ["middle right", "bottom center", "top center", "top center", "bottom center"],
    }
)

CENTER_LIST = pd.DataFrame(
    [
        ("CC-DHK-01", "Dhanmondi Community Hub", "Dhaka", 1240, "Operational"),
        ("CC-DHK-02", "Mirpur 10 Collection Point", "Dhaka", 1085, "Operational"),
        ("CC-DHK-03", "Uttara Sector 7 Hub", "Dhaka", 960, "Operational"),
        ("CC-DHK-04", "Motijheel Pharmacy Cluster", "Dhaka", 715, "Operational"),
        ("CC-CTG-01", "Agrabad Collection Point", "Chattogram", 1010, "Operational"),
        ("CC-CTG-02", "GEC Circle Hub", "Chattogram", 880, "Operational"),
        ("CC-CTG-03", "Halishahar Point", "Chattogram", 540, "Onboarding"),
        ("CC-SYL-01", "Zindabazar Collection Point", "Sylhet", 610, "Operational"),
        ("CC-SYL-02", "Amberkhana Hub", "Sylhet", 420, "Operational"),
        ("CC-RAJ-01", "Shaheb Bazar Collection Point", "Rajshahi", 640, "Operational"),
        ("CC-RAJ-02", "Uposhohor Hub", "Rajshahi", 455, "Onboarding"),
        ("CC-KHL-01", "Sonadanga Collection Point", "Khulna", 590, "Operational"),
        ("CC-KHL-02", "Boyra Hub", "Khulna", 430, "Operational"),
    ],
    columns=["Center ID", "Center Name", "City", "Units Collected", "Status"],
)

RECENT_ACTIVITY = pd.DataFrame(
    [
        ("MC-2611-0482", "Dhanmondi Community Hub, Dhaka", "Tablets", 148, "28 Nov 2026", "Collected"),
        ("MC-2611-0481", "Agrabad Collection Point, Chattogram", "Syrups", 64, "28 Nov 2026", "Under Verification"),
        ("MC-2611-0479", "Zindabazar Collection Point, Sylhet", "Capsules", 92, "27 Nov 2026", "Under Verification"),
        ("MC-2611-0476", "Mirpur 10 Collection Point, Dhaka", "Injections", 37, "27 Nov 2026", "Sent for Processing"),
        ("MC-2611-0473", "Shaheb Bazar Collection Point, Rajshahi", "Tablets", 121, "26 Nov 2026", "Sent for Processing"),
        ("MC-2611-0470", "Sonadanga Collection Point, Khulna", "Other Medicines", 45, "26 Nov 2026", "Safely Processed"),
        ("MC-2611-0466", "GEC Circle Hub, Chattogram", "Capsules", 86, "25 Nov 2026", "Safely Processed"),
        ("MC-2611-0461", "Uttara Sector 7 Hub, Dhaka", "Syrups", 58, "24 Nov 2026", "Safely Processed"),
    ],
    columns=["Collection ID", "Collection Center", "Medicine Category", "Quantity", "Collection Date", "Processing Status"],
)

# Current status of all 12,850 collected units
STATUS_COUNTS = {"Collected": 640, "Under Verification": 890, "Sent for Processing": 900, "Safely Processed": 10420}

DISPOSAL_BATCHES = pd.DataFrame(
    [
        ("BT-2611-31", "Dhaka", "Authorized Handler A (demo)", 412, "27 Nov 2026", "In Transit"),
        ("BT-2611-30", "Chattogram", "Authorized Handler B (demo)", 296, "26 Nov 2026", "Disposed & Certified"),
        ("BT-2611-29", "Dhaka", "Authorized Handler A (demo)", 388, "24 Nov 2026", "Disposed & Certified"),
        ("BT-2611-28", "Sylhet", "Authorized Handler C (demo)", 154, "22 Nov 2026", "Disposed & Certified"),
        ("BT-2611-27", "Rajshahi", "Authorized Handler D (demo)", 171, "20 Nov 2026", "Disposed & Certified"),
        ("BT-2611-26", "Khulna", "Authorized Handler D (demo)", 163, "18 Nov 2026", "Disposed & Certified"),
    ],
    columns=["Batch ID", "Origin", "Waste Handler", "Units", "Dispatch Date", "Status"],
)

PARTNER_LIST = pd.DataFrame(
    [
        ("Green Leaf Pharmacy", "Dhanmondi, Dhaka", "Retail Pharmacy", 412, "Gold"),
        ("Nirapod Pharma Point", "Agrabad, Chattogram", "Retail Pharmacy", 356, "Gold"),
        ("Shastho Seba Pharmacy", "Mirpur, Dhaka", "Retail Pharmacy", 331, "Gold"),
        ("City Care Hospital Pharmacy", "Uttara, Dhaka", "Hospital Pharmacy", 298, "Silver"),
        ("Arogya Drug House", "Zindabazar, Sylhet", "Retail Pharmacy", 244, "Silver"),
        ("Jibon Medicine Corner", "Shaheb Bazar, Rajshahi", "Retail Pharmacy", 221, "Silver"),
        ("Proshanti Clinic Dispensary", "Sonadanga, Khulna", "Clinic Dispensary", 187, "Bronze"),
    ],
    columns=["Partner", "Location", "Type", "Units Received", "Tier"],
)
PARTNER_TYPES = {"Retail Pharmacy": 182, "Hospital Pharmacy": 34, "Clinic Dispensary": 21, "Pharma Company Outlet": 8}

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def html(markup: str) -> None:
    """Render HTML safely: collapse indentation/newlines so Markdown never treats it as a code block."""
    st.markdown("".join(line.strip() for line in markup.splitlines()), unsafe_allow_html=True)


def fmt(n) -> str:
    return f"{n:,.0f}"


def style_fig(fig: go.Figure, title: str | None = None, subtitle: str | None = None,
              height: int = 360, legend: bool = True) -> go.Figure:
    layout = dict(
        template="plotly_white",
        height=height,
        margin=dict(l=12, r=12, t=64 if title else 16, b=12),
        font=dict(family="Inter, Segoe UI, sans-serif", size=13, color="#334155"),
        paper_bgcolor="white",
        plot_bgcolor="white",
        hoverlabel=dict(bgcolor="white", bordercolor=MINT_2, font=dict(size=13, color=TEXT)),
        showlegend=legend,
        legend=dict(orientation="h", yanchor="top", y=-0.1, xanchor="center", x=0.5,
                    font=dict(size=12), bgcolor="rgba(0,0,0,0)"),
    )
    if title:
        text = f"<b>{title}</b>"
        if subtitle:
            text += f"<br><span style='font-size:12px;color:{MUTED}'>{subtitle}</span>"
        layout["title"] = dict(text=text, x=0.015, y=0.95, yanchor="top", font=dict(size=17, color=NAVY))
    fig.update_layout(**layout)
    fig.update_xaxes(showgrid=False, linecolor="#E2E8F0", tickfont=dict(color=MUTED))
    fig.update_yaxes(gridcolor="#EEF2F6", zeroline=False, tickfont=dict(color=MUTED))
    return fig


def show(fig: go.Figure) -> None:
    st.plotly_chart(fig, use_container_width=True, config=PLOT_CONFIG)


def logo_svg(size: int = 42) -> str:
    return f"""
<svg width="{size}" height="{size}" viewBox="0 0 48 48" xmlns="http://www.w3.org/2000/svg">
<defs>
<linearGradient id="mcg{size}" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="{NAVY}"/><stop offset="1" stop-color="{EMERALD}"/>
</linearGradient>
<clipPath id="cap{size}"><rect x="10" y="19" width="28" height="12" rx="6"/></clipPath>
</defs>
<rect width="48" height="48" rx="13" fill="url(#mcg{size})"/>
<g transform="rotate(-40 24 25)">
<g clip-path="url(#cap{size})">
<rect x="10" y="19" width="28" height="12" fill="#FFFFFF"/>
<rect x="24" y="19" width="14" height="12" fill="#9FE3CF"/>
</g>
</g>
<path d="M35 8c-6 0-9.5 3.4-9.5 8.2 4.9 0 9.5-2.6 9.5-8.2z" fill="#BFF0DF"/>
<path d="M26.2 15.6c2.2-2 4.6-3.6 7.2-4.8" stroke="{EMERALD}" stroke-width="1.2" fill="none" stroke-linecap="round"/>
</svg>"""


def section_title(icon: str, title: str, subtitle: str = "") -> None:
    sub = f"<p>{subtitle}</p>" if subtitle else ""
    html(f"""
<div class="section-title">
<div class="st-icon"><i class="fa-solid {icon}"></i></div>
<div><h3>{title}</h3>{sub}</div>
</div>""")


def demo_note(text: str = "Illustrative demo metrics — fictional data for academic demonstration only.") -> None:
    html(f'<div class="demo-note"><i class="fa-solid fa-circle-info"></i>{text}</div>')


# ---------------------------------------------------------------------------
# Global CSS
# ---------------------------------------------------------------------------
CSS = f"""
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css">
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, .stApp, .stApp p, .stApp div, .stApp span, .stApp label, button, input {{ font-family: 'Inter', 'Segoe UI', sans-serif; }}
[data-testid="stIconMaterial"], .material-symbols-rounded {{ font-family: 'Material Symbols Rounded' !important; }}
.fa-solid, .fa-regular, .fa-brands {{ font-family: 'Font Awesome 6 Free' !important; }}
.fa-brands {{ font-family: 'Font Awesome 6 Brands' !important; }}
.stApp {{ background: linear-gradient(180deg, #FFFFFF 0%, {GREY_BG} 100%); color: {TEXT}; }}

/* Hide Streamlit chrome for clean screenshots */
#MainMenu, footer, [data-testid="stDecoration"], [data-testid="stStatusWidget"] {{ display: none !important; }}
/* Keep Streamlit's header available so the sidebar can be reopened after collapse.
   The collapse/expand control lives in this header area. */
header[data-testid="stHeader"] {{
  background: transparent;
  height: 3.5rem;
  min-height: 3.5rem;
  visibility: visible !important;
}}
[data-testid="stSidebarCollapsedControl"],
[data-testid="stSidebarCollapseButton"],
header[data-testid="stHeader"] button,
[data-testid="stSidebarHeader"] button {{
  visibility: visible !important;
  opacity: 1 !important;
  pointer-events: auto !important;
}}
[data-testid="stSidebarHeader"] {{
  min-height: 3rem !important;
}}

.block-container, [data-testid="stMainBlockContainer"] {{
  padding-top: 1.3rem !important; padding-bottom: 2rem !important;
  padding-left: 2.2rem !important; padding-right: 2.2rem !important; max-width: 100% !important;
}}

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] {{
  background: linear-gradient(185deg, {NAVY} 0%, {NAVY_DARK} 100%);
  border-right: none;
}}
[data-testid="stSidebar"] > div:first-child {{ padding-top: 0.4rem; }}
[data-testid="stSidebarContent"] {{ padding: 0 0.9rem; }}
[data-testid="stSidebarHeader"] {{ min-height: 3rem !important; padding: 0.4rem 0.5rem 0 0.5rem; }}
[data-testid="stSidebar"] * {{ color: #E2E8F0; }}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {{ gap: 0.28rem; }}

.brand {{ display:flex; align-items:center; gap:12px; padding: 6px 4px 18px 4px; border-bottom: 1px solid rgba(255,255,255,0.10); margin-bottom: 14px; }}
.brand-name {{ font-size: 1.42rem; font-weight: 800; color: #FFFFFF !important; letter-spacing: -0.02em; line-height: 1.05; }}
.brand-name span {{ color: #6EE7C8 !important; }}
.brand-tag {{ font-size: 0.7rem; color: #A7C4DE !important; margin-top: 3px; letter-spacing: 0.02em; }}
.nav-label {{ font-size: 0.68rem; font-weight: 700; letter-spacing: 0.12em; color: #7FA3C6 !important; text-transform: uppercase; margin: 4px 6px 10px 6px; }}

[data-testid="stSidebar"] .stButton > button {{
  width: 100%; justify-content: flex-start; text-align: left;
  border-radius: 11px; padding: 0.55rem 0.85rem; min-height: 2.6rem;
  border: 1px solid transparent; font-weight: 500; font-size: 0.93rem;
  transition: all .15s ease;
}}
[data-testid="stSidebar"] .stButton > button div,
[data-testid="stSidebar"] .stButton > button p {{ justify-content: flex-start; text-align: left; font-size: 0.93rem; }}
[data-testid="stSidebar"] .stButton > button[kind="secondary"],
[data-testid="stSidebar"] [data-testid="stBaseButton-secondary"] {{
  background: transparent; color: #CBD9E8;
}}
[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover,
[data-testid="stSidebar"] [data-testid="stBaseButton-secondary"]:hover {{
  background: rgba(255,255,255,0.07); border-color: rgba(255,255,255,0.08); color: #FFFFFF;
}}
[data-testid="stSidebar"] .stButton > button[kind="primary"],
[data-testid="stSidebar"] [data-testid="stBaseButton-primary"] {{
  background: linear-gradient(90deg, {EMERALD} 0%, #1BB394 100%); color: #FFFFFF; font-weight: 600;
  box-shadow: 0 6px 16px rgba(22,160,133,0.35);
}}
[data-testid="stSidebar"] .stButton > button[kind="primary"] *,
[data-testid="stSidebar"] [data-testid="stBaseButton-primary"] * {{ color: #FFFFFF !important; }}

.loc-card {{ margin-top: 18px; background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.10); border-radius: 14px; padding: 14px; }}
.loc-row {{ display:flex; align-items:center; gap:10px; }}
.loc-flag {{ width: 34px; height: 22px; border-radius: 4px; background:#006A4E; position:relative; flex-shrink:0; box-shadow: 0 2px 6px rgba(0,0,0,.25); }}
.loc-flag:after {{ content:''; position:absolute; width:12px; height:12px; border-radius:50%; background:#F42A41; top:5px; left:10px; }}
.loc-title {{ font-weight:700; color:#FFFFFF !important; font-size:0.92rem; }}
.loc-sub {{ font-size:0.72rem; color:#A7C4DE !important; }}
.loc-cities {{ display:flex; flex-wrap:wrap; gap:5px; margin-top:10px; }}
.loc-cities span {{ font-size:0.68rem; padding:3px 8px; border-radius:20px; background: rgba(110,231,200,0.13); color:#A7F3D9 !important; }}
.demo-badge {{ margin-top: 12px; font-size: 0.7rem; color:#FCD9A0 !important; background: rgba(242,165,65,0.13); border:1px solid rgba(242,165,65,0.3); padding:8px 10px; border-radius:10px; line-height:1.4; }}
.demo-badge i {{ color:#FCD9A0 !important; margin-right:6px; }}

/* ---------- Header ---------- */
.topbar {{ display:flex; justify-content:space-between; align-items:center; gap:20px; margin-bottom: 18px; flex-wrap: wrap; }}
.eyebrow {{ display:inline-flex; align-items:center; gap:7px; font-size:0.72rem; font-weight:700; letter-spacing:0.08em; text-transform:uppercase; color:{EMERALD}; background:{MINT}; padding:5px 11px; border-radius:20px; margin-bottom:8px; }}
.topbar h1 {{ font-size: 2.05rem; font-weight: 800; color: {NAVY}; margin: 0; padding: 0; letter-spacing: -0.03em; line-height: 1.15; }}
.topbar p {{ color: {MUTED}; margin: 4px 0 0 0; font-size: 0.98rem; }}
.topbar-right {{ display:flex; align-items:center; gap:12px; flex-wrap: wrap; }}
.search {{ display:flex; align-items:center; gap:10px; background:#FFFFFF; border:1px solid #E2E8F0; border-radius:12px; padding:10px 14px; width: 330px; white-space:nowrap; color:#94A3B8; font-size:0.88rem; box-shadow: 0 1px 2px rgba(15,42,74,0.04); }}
.search kbd {{ margin-left:auto; flex-shrink:0; font-size:0.7rem; background:{GREY_BG}; border:1px solid #E2E8F0; border-radius:6px; padding:1px 6px; color:{MUTED}; font-family: inherit; }}
.date-chip {{ display:flex; align-items:center; gap:8px; background:#FFFFFF; border:1px solid #E2E8F0; border-radius:12px; padding:10px 14px; font-size:0.86rem; color:{TEXT}; font-weight:500; }}
.date-chip i {{ color:{EMERALD}; }}
.icon-btn {{ position:relative; width:42px; height:42px; border-radius:12px; background:#FFFFFF; border:1px solid #E2E8F0; display:flex; align-items:center; justify-content:center; color:{NAVY}; font-size:1.02rem; }}
.icon-btn .dot {{ position:absolute; top:-5px; right:-5px; background:#EF4444; color:#fff; font-size:0.62rem; font-weight:700; min-width:18px; height:18px; border-radius:9px; display:flex; align-items:center; justify-content:center; border:2px solid #fff; }}
.profile {{ display:flex; align-items:center; gap:10px; background:#FFFFFF; border:1px solid #E2E8F0; border-radius:12px; padding:5px 12px 5px 5px; }}
.avatar {{ width:34px; height:34px; border-radius:10px; background: linear-gradient(135deg, {NAVY}, {EMERALD}); color:#fff; font-weight:700; font-size:0.8rem; display:flex; align-items:center; justify-content:center; }}
.profile b {{ display:block; font-size:0.85rem; color:{TEXT}; line-height:1.1; }}
.profile small {{ font-size:0.7rem; color:{MUTED}; }}

/* ---------- Demo banner ---------- */
.demo-banner {{ display:flex; align-items:center; gap:10px; background: linear-gradient(90deg, {MINT} 0%, #F1FAF7 100%); border:1px solid {MINT_2}; color:#0F5E4F; border-radius:12px; padding:9px 14px; font-size:0.84rem; margin-bottom:18px; }}
.demo-banner i {{ color:{EMERALD}; }}
.demo-note {{ display:flex; align-items:center; gap:8px; font-size:0.78rem; color:{MUTED}; margin: 2px 0 10px 2px; }}
.demo-note i {{ color:{EMERALD}; }}

/* ---------- KPI cards ---------- */
.kpi-grid {{ display:grid; grid-template-columns: repeat(4, minmax(0,1fr)); gap:18px; margin-bottom: 20px; }}
.kpi {{ background:#FFFFFF; border:1px solid #EAEFF5; border-radius:18px; padding:20px 22px; box-shadow: 0 1px 2px rgba(15,42,74,0.04), 0 8px 24px rgba(15,42,74,0.06); position:relative; overflow:hidden; }}
.kpi:before {{ content:''; position:absolute; left:0; top:0; bottom:0; width:4px; background: var(--accent); }}
.kpi-top {{ display:flex; justify-content:space-between; align-items:center; margin-bottom:14px; }}
.kpi-icon {{ width:48px; height:48px; border-radius:14px; display:flex; align-items:center; justify-content:center; font-size:1.25rem; background: var(--soft); color: var(--accent); }}
.kpi-delta {{ font-size:0.78rem; font-weight:700; padding:4px 9px; border-radius:20px; background:#DCFCE7; color:#15803D; }}
.kpi-label {{ font-size:0.88rem; color:{MUTED}; font-weight:600; }}
.kpi-value {{ font-size:2.25rem; font-weight:800; color:{NAVY}; letter-spacing:-0.03em; line-height:1.15; margin-top:2px; }}
.kpi-value span {{ font-size:0.95rem; font-weight:600; color:{MUTED}; letter-spacing:0; margin-left:4px; }}
.kpi-desc {{ font-size:0.78rem; color:#94A3B8; margin-top:6px; }}

/* ---------- Charts as cards ---------- */
[data-testid="stPlotlyChart"], .stPlotlyChart {{
  background:#FFFFFF; border:1px solid #EAEFF5; border-radius:18px; padding:10px 10px 6px 10px;
  box-shadow: 0 1px 2px rgba(15,42,74,0.04), 0 8px 24px rgba(15,42,74,0.06); overflow:hidden;
}}

/* ---------- Generic card / table ---------- */
.card {{ background:#FFFFFF; border:1px solid #EAEFF5; border-radius:18px; padding:18px 20px; box-shadow: 0 1px 2px rgba(15,42,74,0.04), 0 8px 24px rgba(15,42,74,0.06); margin-bottom: 16px; }}
.card-head {{ display:flex; justify-content:space-between; align-items:center; margin-bottom:12px; }}
.card-head h4 {{ margin:0; padding:0; font-size:1.05rem; font-weight:700; color:{NAVY}; }}
.card-head .link {{ font-size:0.8rem; color:{EMERALD}; font-weight:600; }}
.card-sub {{ font-size:0.8rem; color:{MUTED}; margin-top:-8px; margin-bottom:10px; }}

table.mc {{ width:100%; border-collapse: separate; border-spacing:0; font-size:0.86rem; }}
table.mc th {{ text-align:left; font-size:0.72rem; text-transform:uppercase; letter-spacing:0.06em; color:{MUTED}; font-weight:700; padding:10px 12px; background:{GREY_CARD}; border-bottom:1px solid #EAEFF5; }}
table.mc th:first-child {{ border-top-left-radius:10px; }}
table.mc th:last-child {{ border-top-right-radius:10px; }}
table.mc td {{ padding:11px 12px; border-bottom:1px solid #F1F5F9; color:{TEXT}; }}
table.mc tr:last-child td {{ border-bottom:none; }}
table.mc tr:hover td {{ background:#FAFCFD; }}
td.id {{ font-weight:700; color:{NAVY}; font-family: 'JetBrains Mono', ui-monospace, monospace; font-size:0.8rem; }}
td.num {{ font-weight:700; text-align:right; }}
th.num {{ text-align:right !important; }}
.pill {{ display:inline-flex; align-items:center; gap:6px; padding:4px 10px; border-radius:20px; font-size:0.75rem; font-weight:600; white-space:nowrap; }}
.cat-dot {{ display:inline-block; width:9px; height:9px; border-radius:50%; margin-right:7px; vertical-align:middle; }}

/* ---------- Section titles ---------- */
.section-title {{ display:flex; align-items:center; gap:12px; margin: 10px 0 14px 0; }}
.st-icon {{ width:38px; height:38px; border-radius:11px; background:{MINT}; color:{EMERALD}; display:flex; align-items:center; justify-content:center; font-size:1rem; }}
.section-title h3 {{ margin:0; padding:0; font-size:1.25rem; font-weight:700; color:{NAVY}; }}
.section-title p {{ margin:0; font-size:0.84rem; color:{MUTED}; }}

/* ---------- Disposal pipeline ---------- */
.pipeline {{ display:flex; align-items:stretch; gap:0; background: linear-gradient(135deg, {NAVY} 0%, #1B4F7A 55%, {EMERALD} 130%); border-radius:20px; padding:26px 22px; box-shadow: 0 12px 30px rgba(22,59,101,0.25); margin-bottom: 18px; flex-wrap: nowrap; }}
.step {{ flex:1; text-align:center; position:relative; padding: 0 6px; }}
.step-icon {{ width:64px; height:64px; margin:0 auto 12px auto; border-radius:20px; background: rgba(255,255,255,0.12); border:1px solid rgba(255,255,255,0.22); display:flex; align-items:center; justify-content:center; font-size:1.55rem; color:#FFFFFF; position:relative; backdrop-filter: blur(4px); }}
.step:last-child .step-icon {{ background:{EMERALD}; border-color:#6EE7C8; box-shadow: 0 0 0 6px rgba(110,231,200,0.18); }}
.step-num {{ position:absolute; top:-8px; right:-8px; width:22px; height:22px; border-radius:50%; background:#6EE7C8; color:{NAVY_DARK}; font-size:0.7rem; font-weight:800; display:flex; align-items:center; justify-content:center; }}
.step-title {{ color:#FFFFFF; font-weight:700; font-size:0.95rem; line-height:1.25; }}
.step-desc {{ color:#B9D3EA; font-size:0.76rem; margin-top:5px; line-height:1.35; }}
.step-arrow {{ display:flex; align-items:center; justify-content:center; color:#6EE7C8; font-size:1.15rem; padding-bottom: 46px; min-width: 26px; }}
.pipeline.compact {{ padding:18px 14px; }}
.pipeline.compact .step-icon {{ width:50px; height:50px; font-size:1.2rem; border-radius:15px; margin-bottom:8px; }}
.pipeline.compact .step-title {{ font-size:0.84rem; }}
.pipeline.compact .step-desc {{ display:none; }}
.pipeline.compact .step-arrow {{ padding-bottom: 26px; }}
.no-reuse {{ display:flex; align-items:center; gap:12px; background:#FFF7ED; border:1px solid #FED7AA; color:#9A3412; border-radius:14px; padding:12px 16px; font-size:0.88rem; margin-bottom:18px; }}
.no-reuse i {{ font-size:1.2rem; color:#EA580C; }}

/* ---------- Mini stat tiles ---------- */
.tiles {{ display:grid; grid-template-columns: repeat(4, minmax(0,1fr)); gap:16px; margin-bottom: 18px; }}
.tile {{ background:#FFFFFF; border:1px solid #EAEFF5; border-radius:16px; padding:16px 18px; box-shadow: 0 6px 18px rgba(15,42,74,0.05); }}
.tile .t-head {{ display:flex; align-items:center; gap:10px; color:{MUTED}; font-size:0.82rem; font-weight:600; }}
.tile .t-head i {{ width:32px; height:32px; border-radius:10px; background:{MINT}; color:{EMERALD}; display:flex; align-items:center; justify-content:center; }}
.tile .t-val {{ font-size:1.7rem; font-weight:800; color:{NAVY}; margin-top:8px; letter-spacing:-0.02em; }}
.tile .t-foot {{ font-size:0.74rem; color:#94A3B8; margin-top:2px; }}
.tag-illus {{ display:inline-block; font-size:0.62rem; font-weight:700; letter-spacing:0.06em; text-transform:uppercase; color:#B45309; background:#FEF3C7; padding:2px 7px; border-radius:6px; margin-left:auto; }}

.city-card {{ background:#FFFFFF; border:1px solid #EAEFF5; border-radius:16px; padding:14px 16px; box-shadow: 0 6px 18px rgba(15,42,74,0.05); }}
.city-card .c-name {{ display:flex; align-items:center; gap:8px; font-weight:700; color:{NAVY}; font-size:1rem; }}
.city-card .c-name i {{ color:{EMERALD}; }}
.city-card .c-grid {{ display:grid; grid-template-columns: 1fr 1fr; gap:6px; margin-top:10px; }}
.city-card .c-grid div {{ font-size:0.72rem; color:{MUTED}; }}
.city-card .c-grid b {{ display:block; font-size:1.05rem; color:{TEXT}; }}
.bar-bg {{ height:6px; background:#EEF2F6; border-radius:4px; margin-top:10px; overflow:hidden; }}
.bar-fg {{ height:6px; background: linear-gradient(90deg, {NAVY}, {EMERALD}); border-radius:4px; }}

/* ---------- Poster preview ---------- */
.poster-hero {{ display:flex; justify-content:space-between; align-items:center; gap:24px; background: linear-gradient(120deg, {NAVY_DARK} 0%, {NAVY} 45%, #12806C 100%); border-radius:22px; padding:24px 30px; margin-bottom:16px; box-shadow: 0 14px 34px rgba(22,59,101,0.28); flex-wrap: wrap; }}
.poster-brand {{ display:flex; align-items:center; gap:18px; }}
.poster-brand h1 {{ color:#FFFFFF; font-size:2.7rem; font-weight:800; margin:0; padding:0; letter-spacing:-0.03em; line-height:1; }}
.poster-brand h1 span {{ color:#6EE7C8; }}
.poster-brand .tagline {{ color:#CFE3F5; font-size:1.05rem; margin-top:6px; font-weight:500; }}
.poster-brand .pb-badge {{ display:inline-block; margin-top:9px; font-size:0.7rem; font-weight:700; letter-spacing:0.08em; text-transform:uppercase; color:{NAVY_DARK}; background:#6EE7C8; padding:4px 10px; border-radius:20px; }}
.poster-kpis {{ display:grid; grid-template-columns: repeat(4, auto); gap:12px; }}
.pk {{ background: rgba(255,255,255,0.10); border:1px solid rgba(255,255,255,0.18); border-radius:16px; padding:12px 18px; min-width: 150px; }}
.pk i {{ color:#6EE7C8; font-size:1rem; }}
.pk .v {{ color:#FFFFFF; font-size:1.75rem; font-weight:800; letter-spacing:-0.02em; margin-top:4px; }}
.pk .l {{ color:#B9D3EA; font-size:0.74rem; font-weight:500; }}
.stake {{ display:flex; flex-wrap:wrap; gap:10px; align-items:center; justify-content:center; background:#FFFFFF; border:1px solid #EAEFF5; border-radius:16px; padding:14px; box-shadow: 0 6px 18px rgba(15,42,74,0.05); }}
.stake .s-lab {{ font-size:0.75rem; font-weight:700; color:{MUTED}; letter-spacing:0.08em; text-transform:uppercase; margin-right:6px; }}
.stake span.chip {{ display:inline-flex; align-items:center; gap:7px; font-size:0.84rem; font-weight:600; color:{NAVY}; background:{MINT}; padding:7px 13px; border-radius:20px; }}
.stake span.chip i {{ color:{EMERALD}; }}
.poster-foot {{ text-align:center; color:#94A3B8; font-size:0.76rem; margin-top:12px; }}

/* ---------- Streamlit widgets ---------- */
[data-testid="stMultiSelect"] label, [data-testid="stSelectbox"] label, [data-testid="stTextInput"] label {{ font-weight:600; color:{NAVY}; }}
.stDownloadButton button {{ background:{NAVY}; color:#fff; border-radius:10px; border:none; font-weight:600; }}
.stDownloadButton button:hover {{ background:{EMERALD}; color:#fff; }}
span[data-baseweb="tag"] {{ background-color: {EMERALD} !important; border-radius: 8px !important; }}
span[data-baseweb="tag"] * {{ color: #FFFFFF !important; }}
[data-testid="stSlider"] [role="slider"] {{ background-color: {EMERALD} !important; box-shadow: 0 0 0 4px rgba(22,160,133,0.2) !important; }}
[data-testid="stSliderThumbValue"], [data-testid="stSliderTickBarMin"], [data-testid="stSliderTickBarMax"] {{ color: {NAVY} !important; font-weight:600; }}
[data-testid="stDataFrame"] {{ border-radius:14px; overflow:hidden; border:1px solid #EAEFF5; }}

/* ---------- Responsive ---------- */
@media (max-width: 1200px) {{
  .kpi-grid, .tiles {{ grid-template-columns: repeat(2, minmax(0,1fr)); }}
  .poster-kpis {{ grid-template-columns: repeat(2, auto); }}
  .search {{ width: 220px; }}
}}
@media (max-width: 760px) {{
  .kpi-grid, .tiles {{ grid-template-columns: 1fr; }}
  .pipeline {{ flex-direction: column; gap: 14px; }}
  .step-arrow {{ transform: rotate(90deg); padding-bottom: 0; }}
  .topbar h1 {{ font-size: 1.6rem; }}
  .block-container, [data-testid="stMainBlockContainer"] {{ padding-left: 1rem !important; padding-right: 1rem !important; }}
}}
</style>
"""
html(CSS)

# ---------------------------------------------------------------------------
# Reusable components
# ---------------------------------------------------------------------------

def header(title: str = "Medicine Recovery Dashboard",
           subtitle: str = "Monitor medicine collection, partner pharmacies, disposal activities and environmental impact.") -> None:
    html(f"""
<div class="topbar">
<div>
<div class="eyebrow"><i class="fa-solid fa-flask-vial"></i> Conceptual Demonstration · Fictional Data</div>
<h1>{title}</h1>
<p>{subtitle}</p>
</div>
<div class="topbar-right">
<div class="search"><i class="fa-solid fa-magnifying-glass"></i>Search centers, partners, IDs…<kbd>Ctrl K</kbd></div>
<div class="date-chip"><i class="fa-regular fa-calendar"></i>{DEMO_DATE}</div>
<div class="icon-btn"><i class="fa-regular fa-bell"></i><span class="dot">3</span></div>
<div class="profile"><div class="avatar">AD</div><div><b>Admin User</b><small>System Administrator</small></div></div>
</div>
</div>""")


def kpi_cards() -> None:
    cards = [
        ("fa-pills", "Total Medicines Collected", "12,850", "units", "▲ 6.3%", "1,530 units this month", NAVY, "#E6EDF6"),
        ("fa-store", "Registered Pharmacy Partners", "245", "", "▲ 4.7%", "11 new partners onboarded", EMERALD, MINT),
        ("fa-location-dot", "Active Collection Centers", "38", "", "▲ 2 new", "Across 5 demo divisions", "#2F7FC1", "#E4F0FA"),
        ("fa-shield-halved", "Medicines Safely Processed", "10,420", "units", "81.1%", "Of all collected units", "#0E8C73", "#DDF5EC"),
    ]
    blocks = []
    for icon, label, value, unit, delta, desc, accent, soft in cards:
        unit_html = f"<span>{unit}</span>" if unit else ""
        blocks.append(f"""
<div class="kpi" style="--accent:{accent}; --soft:{soft};">
<div class="kpi-top"><div class="kpi-icon"><i class="fa-solid {icon}"></i></div><span class="kpi-delta">{delta}</span></div>
<div class="kpi-label">{label}</div>
<div class="kpi-value">{value}{unit_html}</div>
<div class="kpi-desc">{desc}</div>
</div>""")
    html(f'<div class="kpi-grid">{"".join(blocks)}</div>')


def pipeline(compact: bool = False) -> None:
    steps = [
        ("fa-house-chimney-medical", "Household Medicine Return", "Families drop expired & unused medicines at a partner point"),
        ("fa-prescription-bottle-medical", "Pharmacy Collection", "Partner pharmacy logs the return in sealed, labelled bins"),
        ("fa-clipboard-check", "Sorting & Verification", "Items sorted by category & hazard class, then documented"),
        ("fa-truck", "Authorized Waste Handler", "Licensed handler collects batches with a tracked manifest"),
        ("fa-shield-halved", "Safe Final Disposal", "Destroyed via approved treatment; disposal certificate issued"),
    ]
    parts = []
    for i, (icon, title, desc) in enumerate(steps, start=1):
        parts.append(f"""
<div class="step">
<div class="step-icon"><i class="fa-solid {icon}"></i><span class="step-num">{i}</span></div>
<div class="step-title">{title}</div>
<div class="step-desc">{desc}</div>
</div>""")
        if i < len(steps):
            parts.append('<div class="step-arrow"><i class="fa-solid fa-chevron-right"></i></div>')
    cls = "pipeline compact" if compact else "pipeline"
    html(f'<div class="{cls}">{"".join(parts)}</div>')


def status_pill(status: str) -> str:
    bg, fg, icon = STATUS_STYLE.get(status, ("#F1F5F9", MUTED, "fa-circle"))
    return f'<span class="pill" style="background:{bg};color:{fg};"><i class="fa-solid {icon}"></i>{status}</span>'


def activity_table(df: pd.DataFrame, title: str = "Recent Collection Activity") -> None:
    rows = []
    for _, r in df.iterrows():
        color = CAT_COLORS.get(r["Medicine Category"], MUTED)
        rows.append(f"""
<tr>
<td class="id">{r['Collection ID']}</td>
<td>{r['Collection Center']}</td>
<td><span class="cat-dot" style="background:{color}"></span>{r['Medicine Category']}</td>
<td class="num">{fmt(r['Quantity'])}</td>
<td>{r['Collection Date']}</td>
<td>{status_pill(r['Processing Status'])}</td>
</tr>""")
    html(f"""
<div class="card">
<div class="card-head"><h4>{title}</h4><span class="link">View all <i class="fa-solid fa-arrow-right"></i></span></div>
<table class="mc">
<thead><tr><th>Collection ID</th><th>Collection Center</th><th>Medicine Category</th><th class="num">Quantity</th><th>Collection Date</th><th>Processing Status</th></tr></thead>
<tbody>{''.join(rows)}</tbody>
</table>
</div>""")


# ---------------------------------------------------------------------------
# Charts
# ---------------------------------------------------------------------------

def fig_monthly_trend(df: pd.DataFrame, height: int = 400, title: str = "Monthly Medicine Collection",
                      subtitle: str = "Units collected by category · Dec 2025 – Nov 2026 (demo data)") -> go.Figure:
    fig = go.Figure()
    for cat in [c for c in CAT_COLORS if c in df["Category"].unique()]:
        d = df[df["Category"] == cat]
        fig.add_trace(go.Bar(
            x=d["MonthShort"], y=d["Units"], name=cat, marker_color=CAT_COLORS[cat],
            marker_line_width=0, hovertemplate=f"<b>{cat}</b><br>%{{x}}: %{{y:,}} units<extra></extra>",
        ))
    totals = df.groupby("MonthShort", sort=False)["Units"].sum().reindex(MONTHS_SHORT).dropna()
    fig.add_trace(go.Scatter(
        x=totals.index, y=totals.values, name="Total", mode="lines+markers+text",
        line=dict(color=NAVY_DARK, width=2.5, shape="spline"),
        marker=dict(size=8, color="white", line=dict(color=NAVY_DARK, width=2.5)),
        text=[fmt(v) for v in totals.values], textposition="top center",
        textfont=dict(size=11, color=NAVY_DARK), hovertemplate="<b>Total</b><br>%{x}: %{y:,} units<extra></extra>",
    ))
    fig.update_layout(barmode="stack", bargap=0.32)
    style_fig(fig, title, subtitle, height)
    fig.update_yaxes(title_text="Units", range=[0, max(totals.values) * 1.18])
    return fig


def fig_category_donut(values: pd.Series, height: int = 400, title: str = "Category Distribution",
                       subtitle: str = "Share of total units collected") -> go.Figure:
    fig = go.Figure(go.Pie(
        labels=values.index, values=values.values, hole=0.64, sort=False,
        marker=dict(colors=[CAT_COLORS[c] for c in values.index], line=dict(color="white", width=3)),
        textinfo="percent", textfont=dict(size=12, color="white"),
        hovertemplate="<b>%{label}</b><br>%{value:,} units (%{percent})<extra></extra>",
    ))
    fig.add_annotation(text=f"<b style='font-size:26px;color:{NAVY}'>{fmt(values.sum())}</b><br>"
                            f"<span style='font-size:12px;color:{MUTED}'>units collected</span>",
                       x=0.5, y=0.5, showarrow=False)
    style_fig(fig, title, subtitle, height)
    fig.update_layout(legend=dict(y=-0.04))
    return fig


def fig_bd_map(height: int = 430, title: str = "Proposed Collection Center Network",
               subtitle: str = "Proposed demonstration centers · bubble size = units collected") -> go.Figure:
    fig = go.Figure()
    # Highlight Bangladesh
    fig.add_trace(go.Choropleth(
        locations=["BGD"], z=[1], locationmode="ISO-3",
        colorscale=[[0, "#DDF3EA"], [1, "#DDF3EA"]], showscale=False,
        marker_line_color=EMERALD, marker_line_width=1.6, hoverinfo="skip",
    ))
    size = (CITIES["Collected"] / CITIES["Collected"].max()) ** 0.5 * 46 + 12
    # Soft halo
    fig.add_trace(go.Scattergeo(
        lat=CITIES["Lat"], lon=CITIES["Lon"], mode="markers",
        marker=dict(size=size * 1.55, color="rgba(22,160,133,0.16)", line=dict(width=0)),
        hoverinfo="skip", showlegend=False,
    ))
    fig.add_trace(go.Scattergeo(
        lat=CITIES["Lat"], lon=CITIES["Lon"], mode="markers+text",
        marker=dict(size=size, color=[NAVY, EMERALD, EMERALD, EMERALD, EMERALD],
                    line=dict(color="white", width=2.5), opacity=0.95),
        text=[f"<b>{c}</b> · {n} centers" for c, n in zip(CITIES["City"], CITIES["Centers"])],
        textposition=CITIES["Label"].tolist(), textfont=dict(size=12.5, color=NAVY_DARK),
        customdata=CITIES[["Centers", "Pharmacies", "Collected"]].values,
        hovertemplate="<b>%{text}</b><br>Proposed demo centers: %{customdata[0]}"
                      "<br>Partner pharmacies: %{customdata[1]}<br>Units collected: %{customdata[2]:,}<extra></extra>",
        showlegend=False,
    ))
    fig.update_geos(
        projection_type="mercator", resolution=50,
        lataxis_range=[20.5, 26.75], lonaxis_range=[87.6, 93.0],
        showland=True, landcolor="#F3F5F8", showocean=True, oceancolor="#EAF3FA",
        showcountries=True, countrycolor="#CBD5E1", countrywidth=0.8,
        showcoastlines=True, coastlinecolor="#B6C7D8", coastlinewidth=0.6,
        showlakes=False, showrivers=True, rivercolor="#CFE4F3", riverwidth=0.8,
        showframe=False, bgcolor="white",
    )
    style_fig(fig, title, subtitle, height, legend=False)
    fig.update_layout(margin=dict(l=4, r=4, t=64, b=4))
    fig.add_annotation(text="Bay of Bengal", x=0.62, y=0.06, xref="paper", yref="paper", showarrow=False,
                       font=dict(size=11, color="#7FA3C6"))
    return fig


def fig_status_bar(height: int = 340) -> go.Figure:
    labels = list(STATUS_COUNTS)
    vals = list(STATUS_COUNTS.values())
    colors = [STATUS_STYLE[s][1] for s in labels]
    fig = go.Figure(go.Bar(
        y=labels, x=vals, orientation="h", marker_color=colors, text=[fmt(v) for v in vals],
        textposition="outside", textfont=dict(size=12, color=TEXT),
        hovertemplate="<b>%{y}</b>: %{x:,} units<extra></extra>",
    ))
    style_fig(fig, "Current Processing Status", "All collected units by pipeline stage", height, legend=False)
    fig.update_yaxes(autorange="reversed", gridcolor="rgba(0,0,0,0)")
    fig.update_xaxes(range=[0, max(vals) * 1.18], showgrid=True, gridcolor="#EEF2F6")
    return fig


def fig_funnel(height: int = 340) -> go.Figure:
    stages = ["Returned & Collected", "Entered Verification", "Dispatched to Handler", "Safely Disposed"]
    vals = [12850, 12210, 11320, 10420]
    fig = go.Figure(go.Funnel(
        y=stages, x=vals, textinfo="value+percent initial",
        marker=dict(color=[NAVY, "#2F6596", "#1F8E8B", EMERALD]),
        connector=dict(line=dict(color="#E2E8F0", width=1)),
        hovertemplate="<b>%{y}</b><br>%{x:,} units<extra></extra>",
    ))
    style_fig(fig, "Disposal Pipeline Funnel", "Cumulative units passing each stage", height, legend=False)
    return fig


def fig_partner_growth(height: int = 340) -> go.Figure:
    fig = go.Figure(go.Scatter(
        x=MONTHS_SHORT, y=PARTNERS_CUM, mode="lines+markers", fill="tozeroy",
        line=dict(color=EMERALD, width=3, shape="spline"), fillcolor="rgba(22,160,133,0.12)",
        marker=dict(size=7, color="white", line=dict(color=EMERALD, width=2.5)),
        hovertemplate="%{x}: %{y} partners<extra></extra>", name="Partners",
    ))
    style_fig(fig, "Partner Pharmacy Growth", "Cumulative registered partners (illustrative)", height, legend=False)
    return fig


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------

def page_overview() -> None:
    header()
    kpi_cards()

    c1, c2 = st.columns([1.75, 1], gap="medium")
    with c1:
        show(fig_monthly_trend(MONTHLY_CAT, height=410))
    with c2:
        show(fig_category_donut(CAT_TOTALS, height=410))

    c3, c4 = st.columns([1, 1.75], gap="medium")
    with c3:
        show(fig_bd_map(height=470))
    with c4:
        activity_table(RECENT_ACTIVITY)

    section_title("fa-route", "Safe Disposal Journey", "From household return to certified destruction — never resale or redistribution")
    pipeline()
    html('<div class="demo-banner"><i class="fa-solid fa-circle-info"></i><span><b>Conceptual demonstration.</b> '
         'MedCycle BD is a proposed system. All figures, centers and partners shown are fictional sample data, '
         'not a live operational network.</span></div>')


def page_collection() -> None:
    header("Medicine Collection", "Explore collected medicine volumes by month and category.")
    f1, f2 = st.columns([2, 1])
    with f1:
        cats = st.multiselect("Medicine categories", list(CAT_COLORS), default=list(CAT_COLORS))
    with f2:
        rng = st.select_slider("Month range", options=MONTHS_SHORT, value=(MONTHS_SHORT[0], MONTHS_SHORT[-1]))
    i0, i1 = MONTHS_SHORT.index(rng[0]), MONTHS_SHORT.index(rng[1])
    sel_months = MONTHS_SHORT[i0:i1 + 1]
    df = MONTHLY_CAT[MONTHLY_CAT["Category"].isin(cats) & MONTHLY_CAT["MonthShort"].isin(sel_months)]
    if df.empty:
        st.info("Select at least one category to display data.")
        return

    totals = df.groupby("Category", sort=False)["Units"].sum().reindex([c for c in CAT_COLORS if c in cats])
    tiles = "".join(
        f"""<div class="tile"><div class="t-head"><i class="fa-solid fa-capsules" style="color:{CAT_COLORS[c]}"></i>{c}</div>
<div class="t-val">{fmt(v)}</div><div class="t-foot">{v / totals.sum() * 100:.1f}% of selection</div></div>"""
        for c, v in totals.items()
    )
    html(f'<div class="tiles" style="grid-template-columns: repeat({min(len(totals), 5)}, minmax(0,1fr));">{tiles}</div>')

    c1, c2 = st.columns([1.75, 1], gap="medium")
    with c1:
        show(fig_monthly_trend(df, height=420, subtitle=f"Units collected by category · {rng[0]} – {rng[1]} (demo data)"))
    with c2:
        show(fig_category_donut(totals, height=420, subtitle="Share of selected units"))

    # Category trend lines
    fig = go.Figure()
    for cat in totals.index:
        d = df[df["Category"] == cat]
        fig.add_trace(go.Scatter(x=d["MonthShort"], y=d["Units"], name=cat, mode="lines+markers",
                                 line=dict(color=CAT_COLORS[cat], width=3, shape="spline"), marker=dict(size=6)))
    style_fig(fig, "Category Trend Lines", "Month-wise trend per medicine category", 360)
    show(fig)
    demo_note()


def page_centers() -> None:
    header("Collection Centers", "Proposed demonstration collection points across five major divisions of Bangladesh.")
    c1, c2 = st.columns([1.15, 1], gap="medium")
    with c1:
        show(fig_bd_map(height=600))
    with c2:
        cards = []
        max_c = CITIES["Collected"].max()
        for _, r in CITIES.iterrows():
            pct = r["Collected"] / max_c * 100
            cards.append(f"""
<div class="city-card">
<div class="c-name"><i class="fa-solid fa-location-dot"></i>{r['City']}<span class="tag-illus">Proposed</span></div>
<div class="c-grid">
<div><b>{r['Centers']}</b>Demo centers</div>
<div><b>{r['Pharmacies']}</b>Partner pharmacies</div>
<div><b>{fmt(r['Collected'])}</b>Units collected</div>
<div><b>{r['Processed'] / r['Collected'] * 100:.0f}%</b>Processed</div>
</div>
<div class="bar-bg"><div class="bar-fg" style="width:{pct:.0f}%"></div></div>
</div>""")
        html(f'<div style="display:grid; grid-template-columns:1fr 1fr; gap:14px;">{"".join(cards)}</div>')

    st.write("")
    rows = "".join(
        f"""<tr><td class="id">{r['Center ID']}</td><td>{r['Center Name']}</td><td>{r['City']}</td>
<td class="num">{fmt(r['Units Collected'])}</td>
<td>{status_pill('Safely Processed').replace('Safely Processed', 'Operational') if r['Status'] == 'Operational'
     else '<span class="pill" style="background:#FEF3C7;color:#B45309;"><i class="fa-solid fa-hourglass-half"></i>Onboarding</span>'}</td></tr>"""
        for _, r in CENTER_LIST.iterrows()
    )
    html(f"""<div class="card"><div class="card-head"><h4>Featured Demonstration Centers</h4><span class="link">13 of 38 shown</span></div>
<table class="mc"><thead><tr><th>Center ID</th><th>Center Name</th><th>City</th><th class="num">Units Collected</th><th>Status</th></tr></thead>
<tbody>{rows}</tbody></table></div>""")
    demo_note("All center names and locations are proposed demonstration points, not existing facilities.")


def page_disposal() -> None:
    header("Disposal Tracking", "Every returned medicine follows a documented, one-way path to safe destruction.")
    pipeline()
    html('<div class="no-reuse"><i class="fa-solid fa-ban"></i><span><b>Collection & disposal only.</b> '
         'Returned medicines are never resold, reused or redistributed — every unit is routed to an authorized '
         'medical-waste handler for safe final disposal.</span></div>')
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        show(fig_funnel(370))
    with c2:
        show(fig_status_bar(370))

    rows = []
    for _, r in DISPOSAL_BATCHES.iterrows():
        pill = status_pill("Safely Processed").replace("Safely Processed", r["Status"]) if r["Status"].startswith("Disposed") \
            else status_pill("Sent for Processing").replace("Sent for Processing", r["Status"])
        rows.append(f"""<tr><td class="id">{r['Batch ID']}</td><td>{r['Origin']}</td><td>{r['Waste Handler']}</td>
<td class="num">{fmt(r['Units'])}</td><td>{r['Dispatch Date']}</td>
<td><span class="pill" style="background:{MINT};color:#0F766E;"><i class="fa-solid fa-file-circle-check"></i>Manifest on file</span></td>
<td>{pill}</td></tr>""")
    html(f"""<div class="card"><div class="card-head"><h4>Recent Disposal Batches</h4><span class="link">186 documented batches</span></div>
<table class="mc"><thead><tr><th>Batch ID</th><th>Origin</th><th>Waste Handler</th><th class="num">Units</th><th>Dispatch Date</th><th>Documentation</th><th>Status</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></div>""")
    demo_note("Handlers are placeholder names; in a real deployment only government-authorized medical-waste partners would be used.")


def page_partners() -> None:
    header("Pharmacy Partners", "Pharmacies, hospital dispensaries and clinics acting as trusted return points.")
    html(f"""<div class="tiles">
<div class="tile"><div class="t-head"><i class="fa-solid fa-store"></i>Registered partners</div><div class="t-val">245</div><div class="t-foot">+104% since Dec 2025</div></div>
<div class="tile"><div class="t-head"><i class="fa-solid fa-hospital"></i>Hospital pharmacies</div><div class="t-val">34</div><div class="t-foot">14% of network</div></div>
<div class="tile"><div class="t-head"><i class="fa-solid fa-user-plus"></i>New this month</div><div class="t-val">11</div><div class="t-foot">Onboarding in progress</div></div>
<div class="tile"><div class="t-head"><i class="fa-solid fa-box-open"></i>Avg. units / partner</div><div class="t-val">52</div><div class="t-foot">Cumulative, all time</div></div>
</div>""")
    c1, c2, c3 = st.columns([1.3, 1, 1], gap="medium")
    with c1:
        show(fig_partner_growth(360))
    with c2:
        fig = go.Figure(go.Bar(x=CITIES["City"], y=CITIES["Pharmacies"], marker_color=[NAVY, EMERALD, EMERALD_LIGHT, "#2F7FC1", AMBER],
                               text=CITIES["Pharmacies"], textposition="outside", hovertemplate="%{x}: %{y} partners<extra></extra>"))
        style_fig(fig, "Partners by City", "Registered pharmacy partners", 360, legend=False)
        fig.update_yaxes(range=[0, 115])
        show(fig)
    with c3:
        fig = go.Figure(go.Pie(labels=list(PARTNER_TYPES), values=list(PARTNER_TYPES.values()), hole=0.6, sort=False,
                               marker=dict(colors=[NAVY, EMERALD, EMERALD_LIGHT, AMBER], line=dict(color="white", width=3)),
                               textinfo="percent", textfont=dict(color="white")))
        style_fig(fig, "Partner Types", "Network composition", 360)
        show(fig)

    tier_col = {"Gold": ("#FEF3C7", "#B45309"), "Silver": ("#EEF2F6", "#475569"), "Bronze": ("#FFEDD5", "#C2410C")}
    rows = "".join(
        f"""<tr><td><b style="color:{NAVY}">{r['Partner']}</b></td><td>{r['Location']}</td><td>{r['Type']}</td>
<td class="num">{fmt(r['Units Received'])}</td>
<td><span class="pill" style="background:{tier_col[r['Tier']][0]};color:{tier_col[r['Tier']][1]};"><i class="fa-solid fa-award"></i>{r['Tier']}</span></td></tr>"""
        for _, r in PARTNER_LIST.iterrows()
    )
    html(f"""<div class="card"><div class="card-head"><h4>Top Partner Pharmacies</h4><span class="link">Fictional partners</span></div>
<table class="mc"><thead><tr><th>Partner</th><th>Location</th><th>Type</th><th class="num">Units Received</th><th>Partner Tier</th></tr></thead>
<tbody>{rows}</tbody></table></div>""")
    demo_note("Partner names are fictional and used only for UI demonstration.")


def page_impact() -> None:
    header("Environmental Impact", "Illustrative indicators of programme reach and responsible disposal practice.")
    html(f"""<div class="demo-banner"><i class="fa-solid fa-triangle-exclamation"></i><span><b>Illustrative demo metrics only.</b>
These indicators describe programme activity (units, participation, documentation). They are not scientific
estimates of pollution reduction.</span></div>""")
    tiles = [
        ("fa-pills", "Medicine units recovered", "12,850", "Kept out of household bins & drains"),
        ("fa-people-roof", "Participating households", "4,760", "Unique returns over 12 months"),
        ("fa-arrow-trend-up", "Partner pharmacy growth", "+104%", "120 → 245 registered partners"),
        ("fa-file-shield", "Documented disposal batches", "186", "Each with handler manifest"),
    ]
    html('<div class="tiles">' + "".join(
        f"""<div class="tile"><div class="t-head"><i class="fa-solid {i}"></i>{l}<span class="tag-illus">Illustrative</span></div>
<div class="t-val">{v}</div><div class="t-foot">{f}</div></div>""" for i, l, v, f in tiles) + "</div>")

    c1, c2, c3 = st.columns([1, 1.2, 1.2], gap="medium")
    with c1:
        fig = go.Figure(go.Indicator(
            mode="gauge+number", value=81.1, number=dict(suffix="%", font=dict(size=46, color=NAVY)),
            gauge=dict(axis=dict(range=[0, 100], tickcolor=MUTED), bar=dict(color=EMERALD, thickness=0.32),
                       bgcolor=GREY_BG, borderwidth=0,
                       steps=[dict(range=[0, 100], color="#EEF2F6")],
                       threshold=dict(line=dict(color=NAVY, width=3), thickness=0.8, value=90)),
        ))
        style_fig(fig, "Safe Processing Rate", "10,420 of 12,850 units · target 90%", 340, legend=False)
        fig.update_layout(margin=dict(l=30, r=30, t=80, b=10))
        show(fig)
    with c2:
        fig = go.Figure(go.Bar(x=MONTHS_SHORT, y=HOUSEHOLDS, marker=dict(color=HOUSEHOLDS, colorscale=[[0, MINT_2], [1, EMERALD]]),
                               hovertemplate="%{x}: %{y} households<extra></extra>"))
        style_fig(fig, "Collection Participation", "Households returning medicines per month", 340, legend=False)
        show(fig)
    with c3:
        fig = go.Figure()
        fig.add_trace(go.Bar(x=MONTHS_SHORT, y=BATCHES, name="Batches / month", marker_color=NAVY,
                             hovertemplate="%{x}: %{y} batches<extra></extra>"))
        cum = pd.Series(BATCHES).cumsum()
        fig.add_trace(go.Scatter(x=MONTHS_SHORT, y=cum, name="Cumulative", yaxis="y2", mode="lines+markers",
                                 line=dict(color=EMERALD, width=3, shape="spline"), marker=dict(size=6)))
        style_fig(fig, "Documented Disposal Batches", "Monthly and cumulative", 340)
        fig.update_layout(yaxis2=dict(overlaying="y", side="right", showgrid=False, tickfont=dict(color=EMERALD)))
        show(fig)

    rec = pd.DataFrame({"MonthShort": MONTHS_SHORT, "Collected": MONTH_TOTALS, "Processed": MONTH_PROCESSED})
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=rec["MonthShort"], y=rec["Collected"].cumsum(), name="Cumulative units recovered",
                             fill="tozeroy", line=dict(color=NAVY, width=3, shape="spline"), fillcolor="rgba(22,59,101,0.08)"))
    fig.add_trace(go.Scatter(x=rec["MonthShort"], y=rec["Processed"].cumsum(), name="Cumulative units safely processed",
                             fill="tozeroy", line=dict(color=EMERALD, width=3, shape="spline"), fillcolor="rgba(22,160,133,0.15)"))
    style_fig(fig, "Medicine Units Recovered vs Safely Processed", "Cumulative, Dec 2025 – Nov 2026 (illustrative)", 360)
    show(fig)


def page_reports() -> None:
    header("Reports & Analytics", "Consolidated monthly performance and city-level comparison.")
    summary = pd.DataFrame({
        "Month": MONTHS,
        "Units Collected": MONTH_TOTALS,
        "Units Safely Processed": MONTH_PROCESSED,
        "Processing Rate (%)": [round(p / c * 100, 1) for p, c in zip(MONTH_PROCESSED, MONTH_TOTALS)],
        "Pharmacy Partners": PARTNERS_CUM,
        "Active Centers": CENTERS_CUM,
        "Households": HOUSEHOLDS,
        "Disposal Batches": BATCHES,
    })
    c1, c2 = st.columns([1.2, 1], gap="medium")
    with c1:
        fig = go.Figure()
        fig.add_trace(go.Bar(x=CITIES["City"], y=CITIES["Collected"], name="Collected", marker_color=NAVY))
        fig.add_trace(go.Bar(x=CITIES["City"], y=CITIES["Processed"], name="Safely processed", marker_color=EMERALD))
        fig.update_layout(barmode="group", bargap=0.3)
        style_fig(fig, "City Performance", "Units collected vs safely processed (demo)", 380)
        show(fig)
    with c2:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=MONTHS_SHORT, y=summary["Processing Rate (%)"], mode="lines+markers+text",
                                 text=[f"{v:.0f}%" for v in summary["Processing Rate (%)"]], textposition="top center",
                                 line=dict(color=EMERALD, width=3, shape="spline"), marker=dict(size=7)))
        style_fig(fig, "Monthly Processing Rate", "Safely processed ÷ collected in month", 380, legend=False)
        fig.update_yaxes(range=[60, 90], ticksuffix="%")
        show(fig)

    html('<div class="card-head" style="margin-top:6px;"><h4>Monthly Summary Report</h4></div>')
    st.dataframe(
        summary, hide_index=True, use_container_width=True,
        column_config={
            "Units Collected": st.column_config.ProgressColumn("Units Collected", format="%d", min_value=0, max_value=1600),
            "Processing Rate (%)": st.column_config.NumberColumn(format="%.1f%%"),
        },
    )
    st.download_button("⬇  Download demo report (CSV)", summary.to_csv(index=False).encode("utf-8"),
                       file_name="medcycle_bd_demo_report.csv", mime="text/csv")
    demo_note()


def page_poster() -> None:
    """Compact, single-screen summary designed for a 16:9 poster screenshot."""
    html(f"""
<div class="poster-hero">
<div class="poster-brand">
{logo_svg(82)}
<div>
<h1>MedCycle <span>BD</span></h1>
<div class="tagline">Return Medicines. Protect Lives. Preserve the Environment.</div>
<span class="pb-badge">Medicine Take-Back &amp; Safe Disposal Network · Concept Demo</span>
</div>
</div>
<div class="poster-kpis">
<div class="pk"><i class="fa-solid fa-pills"></i><div class="v">12,850</div><div class="l">Medicines collected (units)</div></div>
<div class="pk"><i class="fa-solid fa-store"></i><div class="v">245</div><div class="l">Pharmacy partners</div></div>
<div class="pk"><i class="fa-solid fa-location-dot"></i><div class="v">38</div><div class="l">Collection centers</div></div>
<div class="pk"><i class="fa-solid fa-shield-halved"></i><div class="v">10,420</div><div class="l">Safely processed (units)</div></div>
</div>
</div>""")
    c1, c2, c3 = st.columns([1.45, 1, 1], gap="small")
    with c1:
        show(fig_monthly_trend(MONTHLY_CAT, height=530, subtitle="Units by category · 12-month demo data"))
    with c2:
        show(fig_category_donut(CAT_TOTALS, height=530))
    with c3:
        show(fig_bd_map(height=530, title="Proposed Center Network", subtitle="5 demo divisions · 38 centers"))
    pipeline(compact=True)
    html("""
<div class="stake">
<span class="s-lab">Connected stakeholders</span>
<span class="chip"><i class="fa-solid fa-house-user"></i>Households</span>
<span class="chip"><i class="fa-solid fa-prescription-bottle-medical"></i>Pharmacies</span>
<span class="chip"><i class="fa-solid fa-hospital"></i>Hospitals</span>
<span class="chip"><i class="fa-solid fa-industry"></i>Pharmaceutical Companies</span>
<span class="chip"><i class="fa-solid fa-location-dot"></i>Collection Centers</span>
<span class="chip"><i class="fa-solid fa-truck"></i>Authorized Disposal Partners</span>
</div>
<div class="poster-foot">Conceptual academic UI demonstration · All figures are fictional sample data · Not a live medical-waste tracking system</div>
""")


PAGES = {
    "Overview": (":material/space_dashboard:", page_overview),
    "Medicine Collection": (":material/medication:", page_collection),
    "Collection Centers": (":material/location_on:", page_centers),
    "Disposal Tracking": (":material/local_shipping:", page_disposal),
    "Pharmacy Partners": (":material/local_pharmacy:", page_partners),
    "Environmental Impact": (":material/eco:", page_impact),
    "Reports & Analytics": (":material/analytics:", page_reports),
    "Poster Preview": (":material/photo_camera:", page_poster),
}

# ---------------------------------------------------------------------------
# Sidebar navigation
# ---------------------------------------------------------------------------
if "page" not in st.session_state:
    st.session_state.page = "Overview"
# Allow direct links such as ?page=Poster%20Preview (handy for screenshots)
qp = st.query_params.get("page")
if qp in PAGES and st.session_state.get("_qp_applied") != qp:
    st.session_state.page = qp
    st.session_state._qp_applied = qp


def _go(name: str) -> None:
    st.session_state.page = name


with st.sidebar:
    html(f"""
<div class="brand">
{logo_svg(46)}
<div><div class="brand-name">MedCycle <span>BD</span></div>
<div class="brand-tag">Medicine Take-Back Network</div></div>
</div>
<div class="nav-label">Main Menu</div>""")
    for name, (icon, _) in PAGES.items():
        if name == "Poster Preview":
            html('<div class="nav-label" style="margin-top:12px;">Presentation</div>')
        st.button(name, icon=icon, key=f"nav_{name}", use_container_width=True,
                  type="primary" if st.session_state.page == name else "secondary",
                  on_click=_go, args=(name,))
    html("""
<div class="loc-card">
<div class="loc-row"><div class="loc-flag"></div>
<div><div class="loc-title">Bangladesh</div><div class="loc-sub"><i class="fa-solid fa-location-crosshairs"></i> National demo region · 5 divisions</div></div></div>
<div class="loc-cities"><span>Dhaka</span><span>Chattogram</span><span>Sylhet</span><span>Rajshahi</span><span>Khulna</span></div>
</div>
<div class="demo-badge"><i class="fa-solid fa-flask"></i>Conceptual demo · fictional data · not a live network</div>
""")

# ---------------------------------------------------------------------------
# Render selected page
# ---------------------------------------------------------------------------
PAGES[st.session_state.page][1]()
