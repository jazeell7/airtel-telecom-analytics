from __future__ import annotations

import calendar
import html
import sqlite3
from pathlib import Path
from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st


# -----------------------------------------------------------------------------
# Airtel Telecom Analytics | Domain C - Network Usage
# Entry point required by the assignment: dashboard/app.py
# All displayed aggregates are calculated in SQLite through q().
# -----------------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "data" / "raw" / "airtel.db"

BLACK = "#111111"
LIGHT = "#BDBDBD"
GRID = "#E5E5E5"
MUTED = "#686868"
INK = "#222222"
WHITE = "#FFFFFF"
AIR_RED = "#D4001B"
RED_DARK = "#A90016"

DATE_START = "2025-01-01"
DATE_END_EXCLUSIVE = "2025-07-01"

st.set_page_config(
    page_title="Airtel | Network Usage",
    page_icon="📶",
    layout="wide",
    initial_sidebar_state="expanded",
)


# --------------------------------- Theme --------------------------------------
st.markdown(
    """
    <style>
    :root {
        color-scheme: light;
        --black: #17191F;
        --ink: #292B31;
        --muted: #72747B;
        --line: #E1E3E8;
        --soft: #F5F6F8;
        --airtel: #D4001B;
        --airtel-dark: #A90016;
        --white: #FFFFFF;
    }

    html { scroll-behavior: smooth; }
    html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
        background: #F6F7F9 !important;
        color: var(--ink) !important;
    }
    [data-testid="stHeader"] { background: rgba(255,255,255,.98) !important; }
    .block-container {
        max-width: 1540px;
        padding-top: 3.25rem;
        padding-bottom: 1rem;
    }
    .block-container [data-testid="stVerticalBlock"] { gap: .42rem !important; }
    [data-testid="stCaptionContainer"] {
        color: var(--muted) !important;
        font-size: .75rem !important;
        line-height: 1.4 !important;
        margin-top: .05rem;
        margin-bottom: .08rem;
    }
    h1, h2, h3, h4 {
        color: var(--black) !important;
        font-weight: 760 !important;
        letter-spacing: -.025em;
    }
    p, label { color: var(--ink); }

    /* Airtel-red masthead inspired by the supplied dashboard references. */
    .brand-header {
        display: flex;
        align-items: center;
        gap: 1rem;
        background: linear-gradient(112deg, #980014 0%, #D4001B 62%, #B60018 100%);
        border: 0;
        border-radius: 12px;
        padding: .7rem 1rem;
        margin: .1rem 0 .35rem;
        box-shadow: 0 5px 16px rgba(120,0,18,.16);
    }
    .brand-logo-wrap {
        flex: 0 0 108px;
        display: flex;
        align-items: center;
        justify-content: center;
        padding: .34rem .6rem;
        background: #FFFFFF;
        border-radius: 8px;
    }
    .brand-logo {
        display: block;
        width: 94px;
        height: auto;
        object-fit: contain;
    }
    .brand-title {
        color: #FFFFFF !important;
        font-weight: 820;
        font-size: clamp(1.25rem, 2vw, 1.75rem);
        letter-spacing: -.04em;
        line-height: 1.2;
    }
    .brand-subtitle {
        color: rgba(255,255,255,.88) !important;
        font-size: .7rem;
        font-weight: 750;
        letter-spacing: .045em;
        margin-top: .28rem;
    }
    .brand-period {
        margin-left: auto;
        padding: .48rem .75rem;
        background: rgba(255,255,255,.13);
        border: 1px solid rgba(255,255,255,.32);
        border-radius: 7px;
        color: #FFFFFF !important;
        font-size: .68rem;
        font-weight: 800;
        text-align: center;
        line-height: 1.45;
        letter-spacing: .06em;
    }

    /* Page heading and reader statement. */
    .page-heading { margin: .05rem 0 .4rem; }
    .page-kicker {
        color: var(--muted) !important;
        font-size: .7rem;
        font-weight: 800;
        letter-spacing: .15em;
        text-transform: uppercase;
        margin-bottom: .35rem;
    }
    .page-title {
        color: var(--black) !important;
        font-size: clamp(1.35rem, 2.1vw, 1.8rem);
        font-weight: 820;
        letter-spacing: -.04em;
        line-height: 1.2;
        margin-top: .08rem;
    }
    .reader-line {
        color: #555555 !important;
        font-size: .82rem;
        line-height: 1.4;
        margin-top: .25rem;
        max-width: 950px;
    }

    /* Dark filter rail, matching the supplied Airtel dashboard references. */
    [data-testid="stSidebar"] {
        background-color: #1B1D22 !important;
        background-image:
            radial-gradient(165% 46% at 112% 110%, transparent 48%, #760012 49% 57%, transparent 58%),
            radial-gradient(155% 45% at 112% 108%, transparent 39%, #D4001B 40% 52%, transparent 53%),
            radial-gradient(145% 42% at 105% 108%, #A90016 0 42%, transparent 43%),
            linear-gradient(180deg, #1B1D22 0%, #202126 100%) !important;
        background-repeat: no-repeat !important;
        border-right: 1px solid #2B2D33;
        min-width: 270px;
    }
    [data-testid="stSidebar"] > div:first-child,
    [data-testid="stSidebarContent"] { background: transparent !important; }
    [data-testid="stSidebarContent"] { padding-top: 1.1rem; padding-bottom: 1.1rem; }
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: #FFFFFF !important;
        font-weight: 820 !important;
        letter-spacing: .035em;
    }
    [data-testid="stSidebar"] h2 {
        font-size: 1.25rem !important;
        padding-bottom: .45rem;
        border-bottom: 1px solid #51535A;
    }
    [data-testid="stSidebar"] h3 {
        font-size: .82rem !important;
        margin: .2rem 0 .1rem;
    }
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label {
        color: #D8DAE0 !important;
    }
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
        color: #B9BBC2 !important;
        font-size: .75rem !important;
        line-height: 1.55 !important;
    }
    [data-testid="stSidebar"] [data-testid="stSelectbox"] label {
        color: #E8E9ED !important;
        font-size: .8rem !important;
        font-weight: 700 !important;
    }
    [data-testid="stSidebar"] [data-baseweb="select"] > div {
        background: #FFFFFF !important;
        border: 1px solid #555860 !important;
        border-radius: 8px !important;
        min-height: 2.55rem;
    }
    [data-testid="stSidebar"] [data-baseweb="select"] > div:focus-within {
        border-color: var(--airtel) !important;
        box-shadow: 0 0 0 1px var(--airtel) !important;
    }
    [data-testid="stSidebar"] hr { border-color: #41434A !important; margin: .8rem 0 !important; }
    .filter-label {
        color: var(--airtel) !important;
        font-size: .7rem;
        font-weight: 800;
        letter-spacing: .1em;
        text-transform: uppercase;
        margin: .12rem 0 .2rem;
    }
    [data-baseweb="select"] > div { border-radius: 8px !important; border-color: #C8C8C8 !important; }
    [data-baseweb="select"] > div:focus-within {
        border-color: var(--airtel) !important;
        box-shadow: 0 0 0 1px var(--airtel) !important;
    }
    input[type="checkbox"], input[type="radio"] { accent-color: var(--airtel); }

    /* Tabs use red active states instead of a monochrome underline. */
    [data-testid="stTabs"] { margin-top: 1rem !important; }
    [data-testid="stTabs"] [role="tablist"] { padding-bottom: .25rem !important; }
    [data-testid="stTabs"] [role="tab"] {
        color: #555555 !important;
        font-weight: 750 !important;
        font-size: .9rem !important;
        padding: .52rem 1rem !important;
        border: 1px solid var(--line) !important;
        border-radius: 8px !important;
        background: #FFFFFF !important;
        margin-right: .4rem !important;
    }
    [data-testid="stTabs"] [role="tab"][aria-selected="true"] {
        color: #FFFFFF !important;
        background: var(--airtel) !important;
        border-color: var(--airtel) !important;
    }
    [data-testid="stTabs"] [role="tab"] p { color: inherit !important; }
    [data-testid="stTabs"] [role="tab"][aria-selected="true"] p { color: #FFFFFF !important; }
    [data-testid="stTabs"] [data-baseweb="tab-highlight"] { background: transparent !important; height: 0 !important; }

    /* KPI cards use subtle red surfaces and strong headline values. */
    .metric-card {
        background: linear-gradient(125deg, #FFFFFF 42%, #FFF1F3 100%);
        border: 1px solid #E8DADD;
        border-left: 4px solid var(--airtel);
        border-radius: 10px;
        padding: .5rem .85rem .48rem;
        min-height: 100px;
        box-shadow: 0 3px 12px rgba(26,30,40,.045);
        transition: transform .18s ease, box-shadow .18s ease;
    }
    .metric-card:hover { transform: translateY(-2px); box-shadow: 0 7px 18px rgba(26,30,40,.09); }
    .metric-card.warning { border-left-color: #8A8D95; background: linear-gradient(125deg, #FFFFFF 42%, #F2F3F5 100%); }
    .metric-label {
        color: #686A72 !important;
        font-size: .68rem;
        font-weight: 800;
        letter-spacing: .09em;
        text-transform: uppercase;
        line-height: 1.35;
    }
    .metric-value {
        color: var(--airtel-dark) !important;
        font-size: clamp(1.35rem, 2vw, 1.85rem);
        font-weight: 830;
        letter-spacing: -.035em;
        line-height: 1.22;
        margin-top: .25rem;
        overflow-wrap: anywhere;
    }
    .metric-note {
        color: #666666 !important;
        font-size: .72rem;
        line-height: 1.35;
        margin-top: .25rem;
    }
    [data-testid="stExpander"] {
        margin-top: .8rem;
        position: relative;
        z-index: 1;
    }
    [data-testid="stExpander"] summary {
        padding-top: .45rem !important;
        padding-bottom: .45rem !important;
    }
    /* Red chart headers make the compact grid easy to scan. */
    .chart-heading {
        display: flex;
        align-items: baseline;
        justify-content: space-between;
        flex-wrap: wrap;
        column-gap: 1rem;
        row-gap: .2rem;
        background: linear-gradient(100deg, var(--airtel-dark), var(--airtel));
        border-radius: 9px 9px 0 0;
        padding: .44rem .72rem;
        margin: .55rem 0 0;
    }
    .chart-title {
        color: #FFFFFF !important;
        font-size: 1rem;
        font-weight: 800;
        line-height: 1.4;
        letter-spacing: -.015em;
    }
    .chart-subtitle {
        color: rgba(255,255,255,.86) !important;
        font-size: .7rem;
        font-weight: 700;
        letter-spacing: .035em;
        line-height: 1.4;
    }
    [data-testid="stPlotlyChart"] {
        background: #FFFFFF;
        border: 1px solid #E1E3E8;
        border-top: 0;
        border-radius: 0 0 9px 9px;
        padding: 0 !important;
        margin-bottom: .2rem;
        overflow: visible !important;
        box-shadow: 0 3px 12px rgba(26,30,40,.045);
    }
    .chart-caption {
        color: #666666 !important;
        font-size: .77rem;
        line-height: 1.55;
        margin: .45rem 0 .75rem;
    }
    .section-title {
        color: var(--airtel-dark) !important;
        font-size: .85rem;
        font-weight: 820;
        letter-spacing: .035em;
        margin: .8rem 0 .35rem;
        border-bottom: 1px solid #E7CDD1;
        padding-bottom: .45rem;
    }

    /* Notes and detail cards retain readable contrast on the pale canvas. */
    .note-box, .warning-box {
        background: #FFF4F5;
        border: 1px solid #F0D8DC;
        border-left: 3px solid var(--airtel);
        border-radius: 8px;
        padding: .65rem .8rem;
        color: #393B42 !important;
        font-size: .78rem;
        line-height: 1.55;
        margin: .55rem 0 .7rem;
    }
    .warning-box { background: #F2F3F5; border-color: #E1E3E8; border-left-color: #777B84; }
    [data-testid="stAlert"] { border-radius: 9px !important; }

    /* Detail cards / native metrics. */
    [data-testid="stVerticalBlockBorderWrapper"] {
        border-color: var(--line) !important;
        border-radius: 10px !important;
        background: #FFFFFF !important;
        padding: .45rem .6rem !important;
    }
    [data-testid="stMetric"] { padding: .18rem 0 .1rem !important; }
    [data-testid="stMetricValue"] { color: var(--airtel-dark) !important; font-weight: 830 !important; }
    [data-testid="stMetricLabel"] { color: #555555 !important; font-weight: 750 !important; }

    .footer-line {
        background: #1B1D22;
        border-radius: 8px;
        margin-top: 1rem;
        padding: .65rem;
        color: #E3E4E7 !important;
        font-size: .66rem;
        letter-spacing: .045em;
        text-align: center;
    }

    @keyframes fade-rise {
        from { opacity: 0; transform: translateY(7px); }
        to { opacity: 1; transform: translateY(0); }
    }
    .brand-header, .metric-card, [data-testid="stPlotlyChart"] { animation: fade-rise .35s ease both; }
    @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after {
            animation-duration: .01ms !important;
            animation-iteration-count: 1 !important;
            transition-duration: .01ms !important;
            scroll-behavior: auto !important;
        }
    }
    @media (max-width: 1100px) {
        .brand-header { gap: .7rem; padding: .65rem .75rem; }
        .brand-logo-wrap { flex-basis: 92px; padding-right: .65rem; }
        .brand-logo { width: 82px; }
        .brand-period { display: none; }
        .block-container { padding: 3.25rem .8rem 1.2rem; }
        .chart-title { font-size: .93rem; }
    }
    @media (max-width: 760px) {
        .brand-logo-wrap { flex-basis: 74px; }
        .brand-logo { width: 64px; }
        .brand-title { font-size: 1.15rem; }
        .brand-subtitle { font-size: .62rem; }
        .chart-heading { align-items: flex-start; }
        .metric-card { min-height: 94px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# -------------------------------- Data layer ----------------------------------
def _connect() -> sqlite3.Connection:
    if not DB_PATH.is_file():
        raise FileNotFoundError(
            "Database not found. Place the supplied database at "
            "data/raw/airtel.db in the project root."
        )
    con = sqlite3.connect(str(DB_PATH), timeout=30)
    con.execute("PRAGMA query_only = ON")
    return con


@st.cache_data(show_spinner=False, ttl=600)
def q(sql: str, params: tuple[Any, ...] = ()) -> pd.DataFrame:
    """Run a read-only SQLite query. Dashboard aggregates are calculated in SQL."""
    con = _connect()
    try:
        return pd.read_sql_query(sql, con, params=params)
    finally:
        con.close()


def validate_source() -> tuple[bool, str]:
    required_tables = {"usage_daily", "customer_features"}
    available = set(q("SELECT name FROM sqlite_master WHERE type='table'")["name"].tolist())
    missing = required_tables - available
    if missing:
        return False, "Missing required database tables: " + ", ".join(sorted(missing))

    customer_columns = set(q("PRAGMA table_info(customer_features)")["name"].tolist())
    usage_columns = set(q("PRAGMA table_info(usage_daily)")["name"].tolist())
    required_customer = {"customer_id", "connection_type", "ab_group", "device_type", "plan_name", "monthly_gb", "usage_days", "total_data_mb", "mb_per_active_day", "mb_per_observed_day"}
    required_usage = {"customer_id", "usage_date", "data_mb"}
    missing_customer = required_customer - customer_columns
    missing_usage = required_usage - usage_columns
    if missing_customer or missing_usage:
        pieces = []
        if missing_customer:
            pieces.append("customer_features: " + ", ".join(sorted(missing_customer)))
        if missing_usage:
            pieces.append("usage_daily: " + ", ".join(sorted(missing_usage)))
        return False, "Missing required database columns — " + "; ".join(pieces)
    return True, ""


def customer_scope(filters: dict[str, str], alias: str = "cf") -> tuple[str, tuple[str, ...]]:
    clauses = ["1=1"]
    params: list[str] = []
    connection_type = filters.get("connection_type", "All")
    experiment_group = filters.get("experiment_group", "All")
    if connection_type != "All":
        clauses.append(f"{alias}.connection_type = ?")
        params.append(connection_type)
    if experiment_group != "All":
        clauses.append(f"{alias}.ab_group = ?")
        params.append(experiment_group)
    return " AND ".join(clauses), tuple(params)


def scoped_cte(filters: dict[str, str]) -> tuple[str, tuple[str, ...]]:
    where_sql, params = customer_scope(filters, "cf")
    cte = f"""
        scoped_customers AS (
            SELECT cf.customer_id, cf.connection_type, cf.ab_group,
                   cf.device_type, cf.plan_name, cf.monthly_gb,
                   cf.usage_days, cf.total_data_mb,
                   cf.mb_per_active_day, cf.mb_per_observed_day
            FROM customer_features cf
            WHERE {where_sql}
        )
    """
    return cte, params


def fmt_int(value: Any) -> str:
    if value is None or pd.isna(value):
        return "—"
    return f"{int(value):,}"


def fmt_num(value: Any, decimals: int = 1) -> str:
    if value is None or pd.isna(value):
        return "—"
    return f"{float(value):,.{decimals}f}"


def month_label(value: str) -> str:
    date_part = pd.to_datetime(value + "-01")
    return date_part.strftime("%b %Y")


def card(label: str, value: str, note: str, warning: bool = False) -> None:
    css_class = "metric-card warning" if warning else "metric-card"
    st.markdown(
        f"""
        <div class="{css_class}">
            <div class="metric-label">{html.escape(label)}</div>
            <div class="metric-value">{html.escape(value)}</div>
            <div class="metric-note">{html.escape(note)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def note_box(text: str, warning: bool = False) -> None:
    klass = "warning-box" if warning else "note-box"
    st.markdown(f'<div class="{klass}">{html.escape(text)}</div>', unsafe_allow_html=True)


def active_filter_label(filters: dict[str, str]) -> str:
    connection = "All connections" if filters["connection_type"] == "All" else filters["connection_type"]
    group = "Groups A + B" if filters["experiment_group"] == "All" else f"Group {filters['experiment_group']}"
    return f"{connection} · {group}"


# ------------------------------- SQL results ---------------------------------
def overview_card_values(filters: dict[str, str]) -> pd.DataFrame:
    where_sql, params = customer_scope(filters, "cf")
    return q(
        f"""
        SELECT
            COUNT(*) AS subscribers_in_scope,
            SUM(CASE WHEN cf.usage_days > 0 THEN 1 ELSE 0 END) AS subscribers_with_usage,
            ROUND(AVG(cf.mb_per_active_day), 2) AS avg_mb_per_active_day,
            ROUND(AVG(cf.mb_per_observed_day), 2) AS avg_mb_per_calendar_day
        FROM customer_features cf
        WHERE {where_sql}
        """,
        params,
    )


def fixed_usage_days() -> pd.DataFrame:
    # Fixed validation baseline: the complete Jan-Jun 2025 usage window.
    # This card intentionally ignores the interactive customer filters.
    return q(
        """
        SELECT COUNT(*) AS validated_usage_days
        FROM usage_daily
        WHERE usage_date >= ? AND usage_date < ?
        """,
        (DATE_START, DATE_END_EXCLUSIVE),
    )


def overview_monthly_usage(filters: dict[str, str]) -> pd.DataFrame:
    cte, params = scoped_cte(filters)
    return q(
        f"""
        WITH {cte},
        population AS (
            SELECT ab_group, COUNT(*) AS population_subscribers
            FROM scoped_customers
            GROUP BY ab_group
        ),
        monthly AS (
            SELECT
                substr(u.usage_date, 1, 7) AS month,
                sc.ab_group,
                COUNT(*) AS usage_days,
                COUNT(DISTINCT u.customer_id) AS active_subscribers,
                SUM(u.data_mb) AS total_data_mb,
                AVG(u.data_mb) AS mb_per_usage_day
            FROM usage_daily u
            JOIN scoped_customers sc ON sc.customer_id = u.customer_id
            WHERE u.usage_date >= ? AND u.usage_date < ?
            GROUP BY substr(u.usage_date, 1, 7), sc.ab_group
        )
        SELECT
            m.month,
            m.ab_group,
            p.population_subscribers,
            m.active_subscribers,
            ROUND(
                100.0 * m.active_subscribers / NULLIF(p.population_subscribers, 0), 1
            ) AS active_pct,
            m.usage_days,
            CAST(
                julianday(date(m.month || '-01', '+1 month'))
                - julianday(m.month || '-01') AS INTEGER
            ) AS calendar_days,
            ROUND(m.mb_per_usage_day, 2) AS mb_per_usage_day,
            ROUND(
                m.total_data_mb /
                (p.population_subscribers * CAST(
                    julianday(date(m.month || '-01', '+1 month'))
                    - julianday(m.month || '-01') AS INTEGER
                )), 2
            ) AS mb_per_calendar_day,
            ROUND(m.total_data_mb / 1024.0 / 1024.0, 3) AS total_tb
        FROM monthly m
        JOIN population p ON p.ab_group = m.ab_group
        ORDER BY m.month, m.ab_group
        """,
        params + (DATE_START, DATE_END_EXCLUSIVE),
    )


def allowance_utilisation(filters: dict[str, str]) -> pd.DataFrame:
    where_sql, params = customer_scope(filters, "cf")
    return q(
        f"""
        SELECT
            cf.connection_type,
            cf.plan_name,
            cf.monthly_gb,
            COUNT(*) AS subscribers,
            ROUND(SUM(cf.total_data_mb) / 1024.0 / 1024.0, 3) AS total_tb,
            ROUND(AVG(cf.total_data_mb) / 1024.0 / 6.0, 2) AS actual_gb_per_month,
            ROUND(
                100.0 * (AVG(cf.total_data_mb) / 1024.0 / 6.0)
                / NULLIF(cf.monthly_gb, 0), 1
            ) AS utilisation_pct
        FROM customer_features cf
        WHERE {where_sql}
          AND cf.usage_days > 0
          AND cf.monthly_gb IS NOT NULL
          AND cf.monthly_gb > 0
        GROUP BY cf.connection_type, cf.plan_name, cf.monthly_gb
        ORDER BY cf.connection_type, cf.monthly_gb, cf.plan_name
        """,
        params,
    )


def month_options() -> list[str]:
    df = q(
        """
        SELECT DISTINCT substr(usage_date, 1, 7) AS month
        FROM usage_daily
        WHERE usage_date >= ? AND usage_date < ?
        ORDER BY month
        """,
        (DATE_START, DATE_END_EXCLUSIVE),
    )
    return df["month"].astype(str).tolist()


def detail_month_summary(filters: dict[str, str], month: str) -> pd.DataFrame:
    cte, params = scoped_cte(filters)
    return q(
        f"""
        WITH {cte}
        SELECT
            COUNT(DISTINCT u.customer_id) AS active_subscribers,
            COUNT(*) AS usage_days,
            SUM(u.data_mb) AS total_data_mb,
            ROUND(SUM(u.data_mb) / 1024.0 / 1024.0, 3) AS total_tb,
            ROUND(SUM(u.data_mb) / NULLIF(COUNT(*), 0), 2) AS mb_per_usage_day
        FROM usage_daily u
        JOIN scoped_customers sc ON sc.customer_id = u.customer_id
        WHERE u.usage_date >= ?
          AND u.usage_date < date(? || '-01', '+1 month')
        """,
        params + (month + "-01", month),
    )


def detail_daily_trend(filters: dict[str, str], month: str) -> pd.DataFrame:
    cte, params = scoped_cte(filters)
    return q(
        f"""
        WITH {cte}
        SELECT
            u.usage_date,
            COUNT(*) AS usage_days,
            ROUND(SUM(u.data_mb) / 1024.0 / 1024.0, 3) AS total_tb
        FROM usage_daily u
        JOIN scoped_customers sc ON sc.customer_id = u.customer_id
        WHERE u.usage_date >= ?
          AND u.usage_date < date(? || '-01', '+1 month')
        GROUP BY u.usage_date
        ORDER BY u.usage_date
        """,
        params + (month + "-01", month),
    )


def detail_ab_comparison(filters: dict[str, str], month: str) -> pd.DataFrame:
    cte, params = scoped_cte(filters)
    return q(
        f"""
        WITH {cte},
        per_subscriber AS (
            SELECT
                sc.customer_id,
                sc.ab_group,
                COUNT(*) AS usage_days,
                SUM(u.data_mb) AS subscriber_month_mb,
                AVG(u.data_mb) AS subscriber_mean_usage_day_mb
            FROM usage_daily u
            JOIN scoped_customers sc ON sc.customer_id = u.customer_id
            WHERE u.usage_date >= ?
              AND u.usage_date < date(? || '-01', '+1 month')
            GROUP BY sc.customer_id, sc.ab_group
        ),
        group_population AS (
            SELECT ab_group, COUNT(*) AS group_subscribers
            FROM scoped_customers GROUP BY ab_group
        )
        SELECT
            ps.ab_group,
            ps.customer_id,
            ps.usage_days,
            ROUND(ps.subscriber_mean_usage_day_mb, 2) AS mean_subscriber_usage_day_mb,
            ROUND(ps.subscriber_month_mb / 1024.0, 2) AS subscriber_month_gb,
            COUNT(*) OVER (PARTITION BY ps.ab_group) AS active_subscribers,
            gp.group_subscribers
        FROM per_subscriber ps
        JOIN group_population gp ON gp.ab_group = ps.ab_group
        ORDER BY ps.ab_group, ps.customer_id
        """,
        params + (month + "-01", month),
    )


def detail_device_comparison(filters: dict[str, str], month: str) -> pd.DataFrame:
    cte, params = scoped_cte(filters)
    return q(
        f"""
        WITH {cte},
        per_subscriber AS (
            SELECT
                sc.customer_id,
                sc.device_type,
                COUNT(*) AS usage_days,
                SUM(u.data_mb) AS subscriber_month_mb
            FROM usage_daily u
            JOIN scoped_customers sc ON sc.customer_id = u.customer_id
            WHERE u.usage_date >= ?
              AND u.usage_date < date(? || '-01', '+1 month')
            GROUP BY sc.customer_id, sc.device_type
        )
        SELECT
            device_type,
            COUNT(*) AS active_subscribers,
            SUM(usage_days) AS usage_days,
            ROUND(SUM(subscriber_month_mb) / 1024.0 / 1024.0, 3) AS total_tb,
            ROUND(AVG(subscriber_month_mb) / 1024.0, 2) AS avg_month_gb_per_active_subscriber
        FROM per_subscriber
        GROUP BY device_type
        ORDER BY total_tb DESC
        """,
        params + (month + "-01", month),
    )


# --------------------------------- Charts -------------------------------------
def _month_ticks(months: list[str]) -> tuple[list[str], list[str]]:
    """Return stable YYYY-MM tick positions with short, readable month labels."""
    ordered = sorted(str(value) for value in months)
    labels = [pd.to_datetime(value + "-01").strftime("%b") for value in ordered]
    return ordered, labels


def base_figure(title: str, height: int, *, margins: dict[str, int] | None = None) -> go.Figure:
    """Create an Airtel-red Plotly canvas; the heading is rendered by Streamlit."""
    clean_title = title
    subtitle = ""
    if "<br><sup>" in title:
        clean_title, subtitle_part = title.split("<br><sup>", 1)
        subtitle = subtitle_part.replace("</sup>", "").strip()
    fig = go.Figure()
    fig.update_layout(
        title=None,
        meta={"display_title": clean_title, "display_subtitle": subtitle},
        template="plotly_white",
        height=height,
        margin=margins or dict(l=78, r=30, t=24, b=72),
        font=dict(family="Arial, sans-serif", color=INK, size=13),
        paper_bgcolor=WHITE,
        plot_bgcolor=WHITE,
        hoverlabel=dict(bgcolor=WHITE, bordercolor=BLACK, font=dict(color=INK, size=12)),
        legend=dict(
            orientation="h", yanchor="top", y=-0.22, x=0.01,
            font=dict(size=11, color=INK), title_text="", tracegroupgap=10,
        ),
        transition=dict(duration=250, easing="cubic-in-out"),
        bargap=0.28,
        uniformtext=dict(minsize=10, mode="hide"),
    )
    fig.update_xaxes(
        showgrid=False, zeroline=False, linecolor=LIGHT,
        tickfont=dict(size=12, color=INK), title_font=dict(size=13, color=INK),
        automargin=True, ticks="outside", ticklen=4,
    )
    fig.update_yaxes(
        showgrid=True, gridcolor=GRID, gridwidth=1, zeroline=False,
        tickfont=dict(size=12, color=INK), title_font=dict(size=13, color=INK),
        automargin=True,
    )
    return fig


def render_chart(fig: go.Figure, key: str) -> None:
    """Render readable heading separately so it never overlaps Plotly axes."""
    meta = fig.layout.meta if isinstance(fig.layout.meta, dict) else {}
    title = html.escape(str(meta.get("display_title", "")))
    subtitle = html.escape(str(meta.get("display_subtitle", "")))
    if title:
        subtitle_html = f'<div class="chart-subtitle">{subtitle}</div>' if subtitle else ""
        st.markdown(
            f'<div class="chart-heading"><div class="chart-title">{title}</div>{subtitle_html}</div>',
            unsafe_allow_html=True,
        )
    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False, "responsive": True, "scrollZoom": False},
        key=key,
    )


def overview_daily_figure(df: pd.DataFrame, scope_text: str) -> go.Figure:
    fig = base_figure(
        f"Heatmap -- Monthly data demand<br><sup>Usage-day and calendar-day averages · {scope_text}</sup>",
        350,
        margins=dict(l=160, r=78, t=18, b=48),
    )
    months = sorted(df["month"].astype(str).unique().tolist())
    groups = [group for group in ["A", "B"] if group in df["ab_group"].astype(str).unique()]
    row_labels: list[str] = []
    values: list[list[float | None]] = []
    hover_data: list[list[list[Any]]] = []

    for group in groups:
        part = df[df["ab_group"] == group].set_index("month")
        for metric, column in [
            ("Usage-day mean", "mb_per_usage_day"),
            ("Calendar-day mean", "mb_per_calendar_day"),
        ]:
            row_labels.append(f"Group {group} · {metric}")
            row_values: list[float | None] = []
            row_hover: list[list[Any]] = []
            for month in months:
                if month not in part.index:
                    row_values.append(None)
                    row_hover.append([])
                    continue
                data = part.loc[month]
                value = data[column]
                row_values.append(float(value) if pd.notna(value) else None)
                row_hover.append([
                    int(data["usage_days"]),
                    int(data["active_subscribers"]),
                    int(data["population_subscribers"]),
                    float(data["total_tb"]),
                    int(data["calendar_days"]),
                ])
            values.append(row_values)
            hover_data.append(row_hover)

    fig.add_trace(
        go.Heatmap(
            x=months,
            y=row_labels,
            z=values,
            customdata=hover_data,
            colorscale=[[0, "#FFF1F3"], [0.55, "#F69AA5"], [1, AIR_RED]],
            colorbar=dict(title="MB / day", thickness=12, len=.82),
            text=[[f"{value:,.0f}" if value is not None else "" for value in row] for row in values],
            texttemplate="%{text}",
            textfont=dict(size=11, color="#3B1A1F"),
            xgap=4,
            ygap=4,
            hovertemplate=(
                "%{y}<br>%{x|%b %Y}<br>Average: %{z:,.1f} MB"
                "<br>Active subscribers: %{customdata[1]:,} / %{customdata[2]:,}"
                "<br>Usage-day rows: %{customdata[0]:,}"
                "<br>Monthly data: %{customdata[3]:.3f} TB"
                "<br>Calendar days: %{customdata[4]}<extra></extra>"
            ),
        )
    )
    month_values, month_labels = _month_ticks(months)
    fig.update_xaxes(
        type="category", categoryorder="array", categoryarray=month_values,
        tickmode="array", tickvals=month_values, ticktext=month_labels,
        title="Month · 2025",
    )
    fig.update_yaxes(autorange="reversed", showgrid=False, ticks="", title=None)
    return fig


def monthly_count_figure(df: pd.DataFrame, scope_text: str) -> go.Figure:
    fig = base_figure(
        f"Heatmap -- Subscriber activity<br><sup>Active share of each group · {scope_text}</sup>",
        285,
        margins=dict(l=82, r=76, t=18, b=45),
    )
    groups = [group for group in ["A", "B"] if group in df["ab_group"].astype(str).unique()]
    months = sorted(df["month"].astype(str).unique().tolist())
    activity = df.pivot(index="ab_group", columns="month", values="active_pct")
    active_counts = df.pivot(index="ab_group", columns="month", values="active_subscribers")
    population = df.pivot(index="ab_group", columns="month", values="population_subscribers")
    percentages: list[list[float | None]] = []
    labels: list[list[str]] = []
    custom: list[list[list[int]]] = []
    for group in groups:
        row_values: list[float | None] = []
        row_labels: list[str] = []
        row_custom: list[list[int]] = []
        for month in months:
            active_value = active_counts.loc[group, month] if month in active_counts.columns else 0
            total_value = population.loc[group, month] if month in population.columns else 0
            raw_rate = activity.loc[group, month] if month in activity.columns else None
            active = int(active_value) if pd.notna(active_value) else 0
            total = int(total_value) if pd.notna(total_value) else 0
            rate = float(raw_rate) if raw_rate is not None and pd.notna(raw_rate) else None
            row_values.append(rate)
            row_labels.append(f"{rate:.0f}%" if rate is not None else "")
            row_custom.append([active, total])
        percentages.append(row_values)
        labels.append(row_labels)
        custom.append(row_custom)
    fig.add_trace(
        go.Heatmap(
            x=months,
            y=[f"Group {group}" for group in groups],
            z=percentages,
            text=labels,
            texttemplate="%{text}",
            textfont=dict(size=11, color="#3B1A1F"),
            customdata=custom,
            colorscale=[[0, "#FFF1F3"], [0.55, "#F69AA5"], [1, AIR_RED]],
            zmin=0,
            zmax=100,
            colorbar=dict(title="Active %", thickness=12, len=.82, ticksuffix="%"),
            xgap=4,
            ygap=4,
            hovertemplate=(
                "%{y} · %{x|%b %Y}<br>Active: %{customdata[0]:,}"
                "<br>Group population: %{customdata[1]:,}<br>Activity: %{z:.1f}%<extra></extra>"
            ),
        )
    )
    month_values, month_labels = _month_ticks(months)
    fig.update_xaxes(
        type="category", categoryorder="array", categoryarray=month_values,
        tickmode="array", tickvals=month_values, ticktext=month_labels,
    )
    fig.update_yaxes(autorange="reversed", showgrid=False, ticks="", title=None)
    return fig


def allowance_figure(df: pd.DataFrame, scope_text: str) -> go.Figure:
    fig = base_figure(
        f"Treemap -- Plan data mix<br><sup>Tile size = total data · colour = allowance utilisation · {scope_text}</sup>",
        285,
        margins=dict(l=8, r=8, t=8, b=12),
    )
    if not df.empty:
        custom = df[[
            "connection_type", "subscribers", "actual_gb_per_month",
            "monthly_gb", "utilisation_pct",
        ]].to_numpy()
        fig.add_trace(
            go.Treemap(
                labels=df["plan_name"],
                ids=df["plan_name"],
                parents=[""] * len(df),
                values=df["total_tb"],
                customdata=custom,
                branchvalues="total",
                marker=dict(
                    colors=df["utilisation_pct"],
                    cmin=0,
                    cmax=100,
                    colorscale=[[0, "#FFF1F3"], [0.2, "#F69AA5"], [1, AIR_RED]],
                    colorbar=dict(title="Allowance<br>used", ticksuffix="%", thickness=12),
                    line=dict(color=WHITE, width=2),
                ),
                pathbar=dict(visible=False),
                texttemplate="<b>%{label}</b><br>%{value:.1f} TB",
                textfont=dict(size=11, color="#36191D"),
                hovertemplate=(
                    "<b>%{label}</b><br>Connection: %{customdata[0]}"
                    "<br>Total six-month data: %{value:.2f} TB"
                    "<br>Average use: %{customdata[2]:.2f} GB/month"
                    "<br>Monthly allowance: %{customdata[3]:.1f} GB"
                    "<br>Utilisation: %{customdata[4]:.1f}%"
                    "<br>Subscribers: %{customdata[1]:,}<extra></extra>"
                ),
            )
        )
    else:
        fig.add_annotation(text="No plan allowance data for these filters", showarrow=False)
    fig.update_layout(showlegend=False, margin=dict(l=6, r=8, t=6, b=6))
    return fig


def detail_daily_figure(df: pd.DataFrame, month: str) -> go.Figure:
    fig = base_figure(
        f"Calendar heatmap -- Daily network load calendar · {month_label(month)}",
        340,
        margins=dict(l=42, r=62, t=42, b=18),
    )
    year, month_number = (int(value) for value in month.split("-"))
    weeks = calendar.monthcalendar(year, month_number)
    daily = {
        int(pd.to_datetime(row["usage_date"]).day): row
        for _, row in df.iterrows()
    }
    z_values: list[list[float | None]] = []
    labels: list[list[str]] = []
    custom: list[list[list[Any]]] = []
    for week in weeks:
        z_row: list[float | None] = []
        label_row: list[str] = []
        custom_row: list[list[Any]] = []
        for day in week:
            if not day:
                z_row.append(None)
                label_row.append("")
                custom_row.append(["", None, None])
                continue
            row = daily.get(day)
            total_tb = float(row["total_tb"]) if row is not None else 0.0
            usage_days = int(row["usage_days"]) if row is not None else 0
            date_text = f"{year:04d}-{month_number:02d}-{day:02d}"
            z_row.append(total_tb)
            label_row.append(str(day))
            custom_row.append([date_text, usage_days, total_tb])
        z_values.append(z_row)
        labels.append(label_row)
        custom.append(custom_row)

    fig.add_trace(
        go.Heatmap(
            x=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
            y=[f"Week {index}" for index in range(1, len(weeks) + 1)],
            z=z_values,
            text=labels,
            texttemplate="%{text}",
            textfont=dict(size=14, color="#3B1A1F"),
            customdata=custom,
            colorscale=[[0, "#FFF1F3"], [0.55, "#F69AA5"], [1, AIR_RED]],
            colorbar=dict(title="Daily TB", thickness=12, len=.86),
            xgap=5,
            ygap=5,
            hovertemplate=(
                "%{customdata[0]}<br>Data carried: %{customdata[2]:.3f} TB"
                "<br>Usage-day rows: %{customdata[1]:,}<extra></extra>"
            ),
        )
    )
    fig.update_xaxes(side="top", ticks="", showgrid=False, title=None)
    fig.update_yaxes(autorange="reversed", ticks="", showgrid=False, title=None)
    return fig


def detail_ab_figure(df: pd.DataFrame, month: str) -> go.Figure:
    fig = base_figure(
        f"Box plot -- Subscriber usage distribution · {month_label(month)}",
        340,
        margins=dict(l=72, r=30, t=22, b=55),
    )
    if not df.empty:
        for group, color in [("A", AIR_RED), ("B", "#F28B99")]:
            part = df[df["ab_group"] == group]
            if part.empty:
                continue
            active = int(part["active_subscribers"].iloc[0])
            population = int(part["group_subscribers"].iloc[0])
            fig.add_trace(
                go.Box(
                    x=[f"Group {group}<br>n={active:,}"] * len(part),
                    y=part["mean_subscriber_usage_day_mb"],
                    name=f"Group {group}",
                    boxpoints=False,
                    boxmean=True,
                    fillcolor=color,
                    line=dict(color=RED_DARK, width=1.5),
                    marker=dict(color=color),
                    opacity=.82,
                    customdata=part[["usage_days", "subscriber_month_gb"]].to_numpy(),
                    hovertemplate=(
                        f"Group {group}<br>Subscriber mean: %{{y:,.1f}} MB per usage-day"
                        f"<br>Group active subscribers: {active:,} / {population:,}"
                        "<br>Subscriber usage-days: %{customdata[0]:,}"
                        "<br>Monthly data: %{customdata[1]:.2f} GB<extra></extra>"
                    ),
                )
            )
    fig.update_layout(showlegend=False)
    fig.update_xaxes(title="Experiment group and active sample size", showgrid=False)
    fig.update_yaxes(title="Mean MB per active subscriber usage-day", rangemode="tozero")
    return fig


def detail_device_figure(df: pd.DataFrame, month: str) -> go.Figure:
    fig = base_figure(
        f"Treemap -- Device data share · {month_label(month)}",
        340,
        margins=dict(l=8, r=8, t=8, b=12),
    )
    if not df.empty:
        fig.add_trace(
            go.Treemap(
                labels=df["device_type"],
                ids=df["device_type"],
                parents=[""] * len(df),
                values=df["total_tb"],
                customdata=df[[
                    "active_subscribers", "usage_days", "avg_month_gb_per_active_subscriber",
                ]].to_numpy(),
                branchvalues="total",
                marker=dict(
                    colors=df["avg_month_gb_per_active_subscriber"],
                    colorscale=[[0, "#FFF1F3"], [0.55, "#F69AA5"], [1, AIR_RED]],
                    colorbar=dict(title="Avg GB /<br>subscriber", thickness=12),
                    line=dict(color=WHITE, width=3),
                ),
                pathbar=dict(visible=False),
                texttemplate="<b>%{label}</b><br>%{value:.1f} TB",
                textfont=dict(size=13, color="#36191D"),
                hovertemplate=(
                    "<b>%{label}</b><br>Total data: %{value:.2f} TB"
                    "<br>Active subscribers: %{customdata[0]:,}"
                    "<br>Usage-day rows: %{customdata[1]:,}"
                    "<br>Average per active subscriber: %{customdata[2]:.2f} GB"
                    "<extra></extra>"
                ),
            )
        )
    fig.update_layout(showlegend=False, margin=dict(l=6, r=8, t=6, b=6))
    return fig


# ----------------------------------- Main -------------------------------------
def main() -> None:
    if not DB_PATH.is_file():
        st.error("The Airtel database was not found.")
        st.markdown(
            "Place the supplied database at **`data/raw/airtel.db`** in the project root. "
            "Do not put the database inside the `dashboard` folder."
        )
        st.code("project-root/\n  dashboard/app.py\n  data/raw/airtel.db\n  requirements.txt")
        st.stop()

    try:
        valid, reason = validate_source()
    except Exception as exc:
        st.error(f"Could not inspect the SQLite database: {exc}")
        st.stop()
    if not valid:
        st.error(reason)
        st.stop()

    st.markdown(
        """
        <div class="brand-header">
            <div class="brand-logo-wrap">
                <img class="brand-logo"
                     src="https://s3-ap-southeast-1.amazonaws.com/bsy/iportal/images/airtel-logo-red-text-horizontal.jpg"
                     alt="Airtel logo">
            </div>
            <div>
                <div class="brand-title">Airtel Network Usage</div>
                <div class="brand-subtitle">Telecom Analytics · Group 3 · Domain C</div>
            </div>
            <div class="brand-period">JAN — JUN<br>2025</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Global filters stay in the sidebar for consistent cross-view comparisons.
    with st.sidebar:
        st.markdown("## FILTERS")
        st.caption("Refine the subscriber population shown in the dashboard.")
        st.divider()

        st.markdown("### CONNECTION TYPE")
        connection_type = st.selectbox(
            "Connection type",
            ["All", "Prepaid", "Postpaid"],
            index=0,
            key="connection_type_filter",
        )

        st.markdown("### EXPERIMENT GROUP")
        experiment_group = st.selectbox(
            "Experiment group",
            ["All", "A", "B"],
            index=0,
            key="experiment_group_filter",
        )

        st.divider()
        st.markdown("### FILTER SCOPE")
        st.caption("Applies to monthly usage, subscriber counts, allowance analysis and selected-month detail.")
        st.caption("Validated usage-days and T3 are fixed, independent of filters.")
        st.divider()
        st.markdown("### ANALYSIS PERIOD")
        st.caption("January–June 2025")

    filters = {
        "connection_type": connection_type,
        "experiment_group": experiment_group,
    }
    scope_text = active_filter_label(filters)

    overview_tab, detail_tab = st.tabs(["01  Overview", "02  Detail"])

    with overview_tab:
        st.markdown(
            """
            <div class="page-heading">
                <div class="page-kicker">Tab 1 · Overview</div>
                <div class="page-title">Network demand at a glance</div>
                <div class="reader-line">This dashboard helps the Network Capacity Planner understand data demand, subscriber usage patterns and capacity-planning needs.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        usage_days_df = fixed_usage_days()
        summary_df = overview_card_values(filters)
        if usage_days_df.empty or summary_df.empty:
            st.warning("The source queries returned no summary rows.")
            st.stop()
        fixed_days = usage_days_df.iloc[0]["validated_usage_days"]
        summary = summary_df.iloc[0]

        card_cols = st.columns(4, gap="small")
        with card_cols[0]:
            card(
                "Validated usage-days · fixed",
                fmt_int(fixed_days),
                "Jan–Jun 2025 subscriber-day rows; fixed, ignores filters.",
            )
        with card_cols[1]:
            card(
                "Data per active day",
                f"{fmt_num(summary['avg_mb_per_active_day'], 1)} MB",
                f"Mean across {fmt_int(summary['subscribers_with_usage'])} subscribers with usage.",
            )
        with card_cols[2]:
            card(
                "Data per calendar day",
                f"{fmt_num(summary['avg_mb_per_calendar_day'], 1)} MB",
                f"Includes all {fmt_int(summary['subscribers_in_scope'])} in-scope subscribers.",
            )
        with card_cols[3]:
            card(
                "T3 · usage validation result",
                "Not supplied",
                "No Network Usage T3 statistic was supplied.",
                warning=True,
            )
        with st.expander("Metric definitions and validation notes"):
            note_box(
                "Current scope: " + scope_text + ". The active-day card is the mean of subscriber-level data ÷ usage-day rows; the calendar-day card is data ÷ 181 days. Calendar-day rates include subscribers with no usage; active-day rates exclude them."
            )
            note_box(
                "The T3 card is fixed and ignores filters. No Network Usage T3 statistic, p-value or test direction was supplied; the recharge T3 is unrelated and is not substituted.",
                warning=True,
            )

        monthly_usage_df = overview_monthly_usage(filters)
        monthly_active_df = monthly_usage_df
        allowance_df = allowance_utilisation(filters)
        if monthly_usage_df.empty:
            st.info("No network usage records match the selected filters.")
        else:
            render_chart(overview_daily_figure(monthly_usage_df, scope_text), "overview_daily_usage")
            st.caption(
                "Each cell shows one group's average data per usage-day or per calendar-day. "
                "Hover for sample counts, usage-day rows and monthly volume."
            )

            support_cols = st.columns(2, gap="medium")
            with support_cols[0]:
                if not monthly_active_df.empty:
                    render_chart(monthly_count_figure(monthly_active_df, scope_text), "overview_active_subscribers")
                else:
                    st.info("No active-subscriber rows for these filters.")
            with support_cols[1]:
                if not allowance_df.empty:
                    render_chart(allowance_figure(allowance_df, scope_text), "overview_allowance")
                else:
                    st.info("No plan allowance values for these filters.")

            st.caption(
                "Activity heatmap shows the monthly active share per group; treemap tiles show six-month plan data volume "
                "and colour the plan by allowance utilisation."
            )

    with detail_tab:
        st.markdown(
            """
            <div class="page-heading">
                <div class="page-kicker">Tab 2 · Detail</div>
                <div class="page-title">Explore one month at a time</div>
                <div class="reader-line">Use the month selector to inspect network load, compare experiment groups and understand which device categories carried the data.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        available_months = month_options()
        if not available_months:
            st.info("No monthly usage dates were found in the source database.")
            st.stop()
        detail_month_col1, detail_month_col2, detail_month_col3 = st.columns(3, gap="medium")
        with detail_month_col1:
            with st.container(border=True):
                selected_month = st.selectbox(
                    "Month", available_months,
                    index=min(3, len(available_months) - 1),
                    format_func=month_label,
                    key="detail_month_selector",
                )
                month_summary_df = detail_month_summary(filters, selected_month)
                month_summary = month_summary_df.iloc[0]
                st.metric("Active subscribers", fmt_int(month_summary["active_subscribers"]))
                st.caption("Customers with usage this month.")
        with detail_month_col2:
            with st.container(border=True):
                st.markdown('<div class="filter-label">Selected-month data volume</div>', unsafe_allow_html=True)
                st.metric("Data carried", f"{fmt_num(month_summary['total_tb'], 2)} TB")
                st.caption("Total for the selected filters.")
        with detail_month_col3:
            with st.container(border=True):
                st.markdown('<div class="filter-label">Usage-day intensity</div>', unsafe_allow_html=True)
                st.metric("Data per usage-day", f"{fmt_num(month_summary['mb_per_usage_day'], 1)} MB")
                st.caption(f"Across {fmt_int(month_summary['usage_days'])} subscriber-day rows.")

        selected_title = month_label(selected_month)
        st.markdown(
            f'<div class="section-title">DETAIL VIEW · {html.escape(selected_title.upper())} · {html.escape(scope_text)}</div>',
            unsafe_allow_html=True,
        )
        daily_df = detail_daily_trend(filters, selected_month)
        ab_df = detail_ab_comparison(filters, selected_month)
        device_df = detail_device_comparison(filters, selected_month)

        render_chart(detail_daily_figure(daily_df, selected_month), "detail_daily_load")
        st.caption(f"Calendar heatmap of daily TB and usage-day rows for {selected_title}, matching the current filters.")

        compare_cols = st.columns(2, gap="medium")
        with compare_cols[0]:
            render_chart(detail_ab_figure(ab_df, selected_month), "detail_ab_comparison")
        with compare_cols[1]:
            render_chart(detail_device_figure(device_df, selected_month), "detail_device_comparison")

        note_box(
            "The box plot shows the distribution of each active subscriber's mean usage-day data; the displayed mean is descriptive, not a causal test. "
            "Device treemap size shows total data carried and hover shows active subscribers and average use. TB = MB ÷ 1,024 ÷ 1,024."
        )

    st.markdown(
        "<div class='footer-line'>AIRTEL TELECOM ANALYTICS · GROUP 3 · DOMAIN C — NETWORK USAGE · SOURCE: airtel.db · JAN–JUN 2025</div>",
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
