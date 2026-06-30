"""
APL Logistics Analytics Platform — Professional Styles
=======================================================
Light Executive Theme · Clean Corporate Design
Author: Sandosh Surya
"""

# ── Colour Palette ────────────────────────────────────────────────────────────
PRIMARY   = "#0055A4"   # APL blue
SECONDARY = "#003580"   # Deep navy
ACCENT    = "#00A3E0"   # Bright cyan-blue
SUCCESS   = "#0D9488"   # Teal green
WARNING   = "#D97706"   # Amber
DANGER    = "#DC2626"   # Red
NEUTRAL   = "#64748B"   # Slate grey
BG        = "#F8FAFC"   # Off-white page bg
CARD_BG   = "#FFFFFF"   # Card white
BORDER    = "#E2E8F0"   # Light border
TEXT      = "#1E293B"   # Near-black
MUTED     = "#64748B"   # Grey text

BLUE_SCALE    = ["#DBEAFE", "#93C5FD", "#3B82F6", "#1D4ED8", "#1E3A8A"]
TEAL_SCALE    = ["#CCFBF1", "#5EEAD4", "#0D9488", "#0F766E", "#134E4A"]
GREEN_SCALE   = ["#D1FAE5", "#6EE7B7", "#10B981", "#047857", "#064E3B"]
PURPLE_SCALE  = ["#EDE9FE", "#C4B5FD", "#8B5CF6", "#6D28D9", "#4C1D95"]
DIVERGING     = ["#DC2626", "#F59E0B", "#FFFFFF", "#34D399", "#0D9488"]

MARKET_COLORS = {
    "USCA":         "#0055A4",
    "Europe":       "#0D9488",
    "LATAM":        "#D97706",
    "Pacific Asia": "#7C3AED",
    "Africa":       "#DC2626",
}

SEGMENT_COLORS = {
    "Consumer":     "#0055A4",
    "Corporate":    "#7C3AED",
    "Home Office":  "#0D9488",
}


# ── Master CSS ────────────────────────────────────────────────────────────────
KPI_CSS = """
<style>
/* ── Page & Sidebar ── */
[data-testid="stAppViewContainer"] {
    background-color: #F0F4F8;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #001E45 0%, #003580 100%);
    border-right: 1px solid #0055A4;
}
[data-testid="stSidebar"] * {
    color: #CBD5E1 !important;
}
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] strong {
    color: #FFFFFF !important;
}
[data-testid="stSidebar"] select,
[data-testid="stSidebar"] [data-testid="stMultiSelect"] {
    background: rgba(255,255,255,0.08) !important;
    border-color: rgba(255,255,255,0.15) !important;
}

/* ── Metric Overrides ── */
[data-testid="metric-container"] {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    padding: 14px 16px;
    box-shadow: 0 1px 4px rgba(0,85,164,0.08);
}
[data-testid="stMetricValue"] {
    font-size: 26px !important;
    font-weight: 700 !important;
    color: #0055A4 !important;
}

/* ── KPI Cards ── */
.kpi-card {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 18px 20px 14px 20px;
    box-shadow: 0 1px 6px rgba(0,55,128,0.08);
    transition: box-shadow 0.2s ease;
    text-align: center;
}
.kpi-card:hover {
    box-shadow: 0 4px 14px rgba(0,55,128,0.14);
}
.kpi-value {
    font-size: 28px;
    font-weight: 800;
    line-height: 1.2;
    margin-bottom: 4px;
}
.kpi-label {
    font-size: 11px;
    font-weight: 600;
    color: #64748B;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-bottom: 6px;
}
.kpi-delta {
    font-size: 11px;
    font-weight: 500;
    padding: 2px 8px;
    border-radius: 20px;
    display: inline-block;
}
.kpi-positive { background: #F0FDF4; color: #166534; }
.kpi-negative { background: #FFF7ED; color: #9A3412; }

/* ── Section Headers ── */
.section-header {
    font-size: 15px;
    font-weight: 700;
    color: #1E293B;
    padding-bottom: 8px;
    border-bottom: 2px solid #0055A4;
    margin-bottom: 12px;
    letter-spacing: 0.01em;
}

/* ── Insight Cards ── */
.insight-card {
    background: #EFF6FF;
    border-left: 4px solid #0055A4;
    border-radius: 0 8px 8px 0;
    padding: 12px 16px;
    margin: 8px 0;
    font-size: 13px;
    color: #1E293B;
    line-height: 1.55;
}
.insight-card.warning {
    background: #FFFBEB;
    border-color: #D97706;
}
.insight-card.success {
    background: #F0FDF4;
    border-color: #0D9488;
}
.insight-card.danger {
    background: #FEF2F2;
    border-color: #DC2626;
}

/* ── Charts ── */
[data-testid="stPlotlyChart"] {
    border-radius: 10px;
    overflow: hidden;
    border: 1px solid #E2E8F0;
    background: #FFFFFF;
}

/* ── Dataframes ── */
[data-testid="stDataFrame"] {
    border-radius: 8px;
    border: 1px solid #E2E8F0;
}

/* ── Divider ── */
hr {
    border-color: #E2E8F0 !important;
    margin: 18px 0 !important;
}

/* ── Buttons ── */
.stButton button {
    background: #0055A4 !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 6px !important;
    padding: 8px 20px !important;
    font-weight: 600 !important;
    transition: background 0.2s ease !important;
}
.stButton button:hover {
    background: #003580 !important;
}

/* ── Expanders ── */
details {
    border: 1px solid #E2E8F0 !important;
    border-radius: 8px !important;
    background: #FFFFFF !important;
}

/* ── Alert box ── */
.stAlert {
    border-radius: 8px !important;
}

/* ── Sidebar Nav Links ── */
[data-testid="stSidebar"] a {
    color: #93C5FD !important;
    text-decoration: none;
}
[data-testid="stSidebar"] a:hover {
    color: #FFFFFF !important;
}

/* ── Footer ── */
.footer-bar {
    font-size: 11px;
    color: #94A3B8;
    text-align: center;
    padding: 16px 0 8px 0;
    border-top: 1px solid #E2E8F0;
    margin-top: 24px;
}
</style>
"""


# ── Component Functions ───────────────────────────────────────────────────────

def kpi_card(label: str, value: str, delta: str = "", positive: bool = True) -> str:
    """Render a single KPI card as HTML."""
    delta_class = "kpi-positive" if positive else "kpi-negative"
    delta_html = (
        f'<div class="kpi-delta {delta_class}">{delta}</div>' if delta else ""
    )
    color = "#0055A4" if positive else "#DC2626"
    return f"""
    <div class="kpi-card">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value" style="color:{color};">{value}</div>
        {delta_html}
    </div>
    """


def section_header(title: str, subtitle: str = "") -> str:
    """Render a styled section header."""
    sub = f'<div style="font-size:12px;color:#64748B;margin-top:3px;">{subtitle}</div>' if subtitle else ""
    return f"""
    <div class="section-header">
        {title}
    </div>
    {sub}
    """


def insight_box(text: str, style: str = "default") -> str:
    """
    Render an insight callout box.
    style: 'default' | 'warning' | 'success' | 'danger'
    """
    cls = "insight-card" + (" " + style if style != "default" else "")
    return f'<div class="{cls}">💡 {text}</div>'


def alert_box(text: str, style: str = "danger") -> str:
    """Render a high-emphasis alert box."""
    icons = {"danger": "🚨", "warning": "⚠️", "success": "✅", "default": "ℹ️"}
    icon = icons.get(style, "ℹ️")
    cls = f"insight-card {style}"
    return f'<div class="{cls}">{icon} {text}</div>'


def footer() -> str:
    """Render the page footer."""
    return """
    <div class="footer-bar">
        APL Logistics Analytics Platform &nbsp;·&nbsp; Built by Sandosh Surya
        &nbsp;·&nbsp; Python · Streamlit · Plotly · Scikit-learn
    </div>
    """


def apply_style(fig, bg: str = "#FFFFFF", paper_bg: str = "#FFFFFF") -> None:
    """Apply professional light-theme layout to a Plotly figure."""
    fig.update_layout(
        paper_bgcolor=paper_bg,
        plot_bgcolor=bg,
        font=dict(family="Inter, Segoe UI, Arial, sans-serif", color=TEXT, size=12),
        margin=dict(l=20, r=20, t=30, b=20),
        legend=dict(
            bgcolor="rgba(255,255,255,0.9)",
            bordercolor=BORDER,
            borderwidth=1,
            font=dict(size=11),
        ),
        hoverlabel=dict(
            bgcolor="white",
            bordercolor=BORDER,
            font_size=12,
            font_family="Inter, Segoe UI, Arial",
        ),
        xaxis=dict(
            gridcolor=BORDER, zeroline=False,
            linecolor=BORDER, tickcolor=BORDER,
        ),
        yaxis=dict(
            gridcolor=BORDER, zeroline=False,
            linecolor=BORDER, tickcolor=BORDER,
        ),
    )
