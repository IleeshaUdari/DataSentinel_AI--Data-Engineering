"""DataSentinel AI — Enterprise Data Reliability & ML Anomaly Command Center."""
from __future__ import annotations

import html
import json
import os
import time

import pandas as pd
import streamlit as st

from dashboard.charts import (
    anomaly_distribution_chart,
    anomaly_scatter_chart,
    incident_severity_chart,
    quality_gauge_chart,
    quality_radar_chart,
    quality_trend_chart,
    run_funnel_donut,
    validation_reasons_chart,
)
from dashboard.client import DashboardAPIError, DataSentinelClient, fetch_all
from dashboard.metrics import (
    classify_score_band,
    compute_simulator_features,
    incident_breakdown,
    latest_run,
    pass_rate_percent,
    quality_grade,
    resolution_rate_percent,
    score_percent,
    severity_rank,
    status_breakdown,
)

st.set_page_config(
    page_title="DataSentinel AI | Command Center",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

WORKSPACES = [
    "⚡ Command Center",
    "🛡️ Quality & Quarantine",
    "🧠 ML Anomaly Lab",
    "🚨 Incident Triage",
    "📜 Pipeline & Audit",
]

if "workspace" not in st.session_state:
    st.session_state.workspace = WORKSPACES[0]
if "selected_incident_id" not in st.session_state:
    st.session_state.selected_incident_id = None

API_BASE_URL = os.getenv("API_BASE_URL", "http://api:8000")
API_KEY = os.getenv("API_KEY", "")

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"], [data-testid="stApp"] {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
}

[data-testid="stApp"] {
    background:
        radial-gradient(900px 500px at 12% -5%, rgba(34, 211, 238, 0.11), transparent 60%),
        radial-gradient(800px 520px at 88% 4%, rgba(139, 92, 246, 0.10), transparent 60%),
        linear-gradient(180deg, #060a14 0%, #0a1020 55%, #070b16 100%);
    color: #e2e8f0;
}

/* Remove top white header strip & deploy toolbar */
[data-testid="stHeader"] {
    background: transparent !important;
    border-bottom: none !important;
    height: 2.2rem !important;
}
[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
#MainMenu,
footer {
    display: none !important;
}
[data-testid="stSidebarCollapseButton"] button,
[data-testid="collapsedControl"] button {
    color: #cbd5e1 !important;
    background: rgba(15, 23, 42, 0.75) !important;
    border: 1px solid rgba(148, 163, 184, 0.25) !important;
    border-radius: 8px !important;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0b1222 0%, #0e172a 100%);
    border-right: 1px solid rgba(148, 163, 184, 0.16);
    color: #e2e8f0 !important;
}
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
    color: #cbd5e1 !important;
}

/* Sidebar Navigation Pills */
[data-testid="stSidebar"] [data-testid="stRadio"] > div[role="radiogroup"] {
    gap: 6px;
}
[data-testid="stSidebar"] [data-testid="stRadio"] > div[role="radiogroup"] > label {
    background: rgba(15, 23, 42, 0.65);
    border: 1px solid rgba(148, 163, 184, 0.16);
    border-radius: 10px;
    padding: 9px 12px;
    margin: 0 !important;
    transition: all 0.15s ease;
    cursor: pointer;
}
[data-testid="stSidebar"] [data-testid="stRadio"] > div[role="radiogroup"] > label:hover {
    background: rgba(30, 41, 59, 0.85);
    border-color: rgba(34, 211, 238, 0.4);
}
[data-testid="stSidebar"] [data-testid="stRadio"] > div[role="radiogroup"] > label:has(input:checked) {
    background: linear-gradient(90deg, rgba(34, 211, 238, 0.18), rgba(20, 184, 166, 0.10));
    border-color: rgba(34, 211, 238, 0.65);
}
[data-testid="stSidebar"] [data-testid="stRadio"] > div[role="radiogroup"] > label p {
    color: #f1f5f9 !important;
    font-weight: 600 !important;
    font-size: 14px !important;
}

/* Global Widget Dark Contrast */
[data-testid="stWidgetLabel"] p,
[data-testid="stCaptionContainer"] p {
    color: #cbd5e1 !important;
}
[data-baseweb="select"] > div,
[data-baseweb="input"] > div,
[data-baseweb="textarea"] > div {
    background-color: #0f172a !important;
    border-color: rgba(148, 163, 184, 0.28) !important;
    color: #f1f5f9 !important;
}
[data-baseweb="select"] span,
input,
textarea {
    color: #f1f5f9 !important;
}
code {
    background: rgba(15, 23, 42, 0.88) !important;
    color: #67e8f9 !important;
    border: 1px solid rgba(56, 189, 248, 0.25) !important;
    border-radius: 6px !important;
    padding: 2px 6px !important;
}

.block-container {
    padding-top: 1.0rem !important;
    padding-bottom: 2.5rem;
}

h1, h2, h3 {
    letter-spacing: -0.025em;
    color: #f8fafc;
}

.mono {
    font-family: 'JetBrains Mono', monospace;
}

/* Hero Command Banner */
.hero-banner {
    background: linear-gradient(120deg, rgba(15, 23, 42, 0.92), rgba(19, 41, 61, 0.88), rgba(22, 34, 62, 0.90));
    border: 1px solid rgba(56, 189, 248, 0.28);
    border-radius: 18px;
    padding: 22px 26px;
    margin-bottom: 20px;
    box-shadow: 0 18px 40px rgba(2, 6, 23, 0.55);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 16px;
}

.hero-eyebrow {
    color: #22d3ee;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    margin-bottom: 6px;
}

.hero-title {
    font-size: 28px;
    font-weight: 800;
    margin: 0;
    background: linear-gradient(90deg, #f8fafc 0%, #bae6fd 55%, #67e8f9 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero-sub {
    color: #94a3b8;
    font-size: 14px;
    margin: 6px 0 0 0;
}

.pill-row {
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
    align-items: center;
}

.status-pill {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 6px 12px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 600;
    background: rgba(15, 23, 42, 0.78);
    border: 1px solid rgba(148, 163, 184, 0.24);
    color: #e2e8f0;
}

.pulse-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #10b981;
    box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7);
    animation: pulse-ring 2s infinite;
}

@keyframes pulse-ring {
    0% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.65); }
    70% { box-shadow: 0 0 0 7px rgba(16, 185, 129, 0); }
    100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
}

/* Glassmorphic KPI Cards */
.kpi-card {
    background: linear-gradient(165deg, rgba(22, 33, 55, 0.85), rgba(13, 20, 36, 0.92));
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-top: 2px solid var(--accent, #22d3ee);
    border-radius: 16px;
    padding: 16px 18px;
    box-shadow: 0 10px 24px rgba(2, 6, 23, 0.35);
    transition: transform 0.15s ease, border-color 0.15s ease;
    height: 100%;
}

.kpi-card:hover {
    transform: translateY(-2px);
    border-color: rgba(56, 189, 248, 0.42);
}

.kpi-label {
    color: #94a3b8;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.04em;
    text-transform: uppercase;
}

.kpi-value {
    font-family: 'JetBrains Mono', monospace;
    font-size: 28px;
    font-weight: 700;
    color: #f8fafc;
    margin: 6px 0 4px 0;
}

.kpi-sub {
    color: #94a3b8;
    font-size: 12px;
}

/* Glass Panel & Incident Dossier */
.glass-panel {
    background: rgba(15, 23, 42, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 16px;
    padding: 18px 20px;
    margin-bottom: 14px;
}

.dossier-card {
    background: linear-gradient(155deg, rgba(19, 29, 49, 0.94), rgba(11, 18, 32, 0.96));
    border: 1px solid rgba(148, 163, 184, 0.22);
    border-left: 4px solid var(--sev-color, #22d3ee);
    border-radius: 14px;
    padding: 18px 22px;
    margin-bottom: 16px;
}

.badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
}

.badge-critical { background: rgba(244, 63, 94, 0.18); color: #fda4af; border: 1px solid rgba(244, 63, 94, 0.45); }
.badge-high { background: rgba(251, 146, 60, 0.18); color: #fdba74; border: 1px solid rgba(251, 146, 60, 0.45); }
.badge-medium { background: rgba(245, 158, 11, 0.18); color: #fcd34d; border: 1px solid rgba(245, 158, 11, 0.45); }
.badge-low { background: rgba(34, 211, 238, 0.16); color: #67e8f9; border: 1px solid rgba(34, 211, 238, 0.42); }
.badge-open { background: rgba(244, 63, 94, 0.14); color: #fda4af; border: 1px solid rgba(244, 63, 94, 0.35); }
.badge-acknowledged { background: rgba(16, 185, 129, 0.16); color: #6ee7b7; border: 1px solid rgba(16, 185, 129, 0.42); }

/* Architecture Stage Cards */
.arch-card {
    background: rgba(15, 23, 42, 0.8);
    border: 1px solid rgba(56, 189, 248, 0.24);
    border-radius: 14px;
    padding: 16px;
    height: 100%;
}

.arch-step {
    font-family: 'JetBrains Mono', monospace;
    color: #22d3ee;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.1em;
}

/* Native Widget Polish */
[data-testid="stMetric"] {
    background: rgba(21, 35, 58, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.2);
    border-radius: 14px;
    padding: 14px 16px;
}

[data-testid="stDataFrame"] {
    border: 1px solid rgba(148, 163, 184, 0.2);
    border-radius: 12px;
}

.stButton > button[kind="primary"] {
    background: linear-gradient(90deg, #06b6d4, #14b8a6);
    border: none;
    color: #04131c;
    font-weight: 700;
    border-radius: 10px;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
}

.stTabs [data-baseweb="tab"] {
    background: rgba(15, 23, 42, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 10px;
    padding: 8px 16px;
    color: #cbd5e1;
}

.stTabs [aria-selected="true"] {
    background: rgba(34, 211, 238, 0.14) !important;
    border-color: rgba(34, 211, 238, 0.5) !important;
    color: #f8fafc !important;
}
</style>
""",
    unsafe_allow_html=True,
)


def show_error(error: Exception) -> None:
    st.error(str(error))
    if "401" in str(error) or "503" in str(error):
        st.info("Verify that both the dashboard and FastAPI services share the exact same `API_KEY` in `.env`.")


@st.cache_data(ttl=30, show_spinner=False)
def load_page(resource: str, limit: int = 100, offset: int = 0, **filters) -> dict:
    with DataSentinelClient(API_BASE_URL, API_KEY) as api:
        return api.page(resource, limit=limit, offset=offset, **filters)


@st.cache_data(ttl=30, show_spinner=False)
def load_all(resource: str, max_items: int = 1000, **filters):
    with DataSentinelClient(API_BASE_URL, API_KEY) as api:
        return fetch_all(api, resource, max_items=max_items, **filters)


@st.cache_data(ttl=30, show_spinner=False)
def load_quality(run_id: int) -> dict:
    with DataSentinelClient(API_BASE_URL, API_KEY) as api:
        return api.get_quality(run_id)


def frame(items: list[dict], preferred: list[str] | None = None) -> pd.DataFrame:
    df = pd.DataFrame(items)
    if df.empty:
        return df
    if preferred:
        cols = [c for c in preferred if c in df.columns]
        cols += [c for c in df.columns if c not in cols]
        return df[cols]
    return df


def render_table(items: list[dict], preferred: list[str] | None = None, *, download_name: str | None = None) -> None:
    if not items:
        st.info("No records match the selected filters.")
        return
    df = frame(items, preferred)
    st.dataframe(df, use_container_width=True, hide_index=True)
    if download_name:
        st.download_button(
            label=f"⬇ Export {download_name}",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name=download_name,
            mime="text/csv",
        )


def kpi_card(col, label: str, value: str, subtitle: str, accent: str = "#22d3ee") -> None:
    col.markdown(
        f"""
        <div class="kpi-card" style="--accent: {accent};">
            <div class="kpi-label">{html.escape(label)}</div>
            <div class="kpi-value">{html.escape(value)}</div>
            <div class="kpi-sub">{html.escape(subtitle)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def severity_badge(severity: str) -> str:
    sev = str(severity).lower()
    cls = sev if sev in {"critical", "high", "medium", "low"} else "low"
    return f'<span class="badge badge-{cls}">{html.escape(sev)}</span>'


def status_badge(status: str) -> str:
    st_val = str(status).lower()
    cls = "acknowledged" if st_val == "acknowledged" else "open"
    return f'<span class="badge badge-{cls}">{html.escape(st_val)}</span>'


def page_selector(resource: str, *, page_size: int = 25, key: str, **filters) -> list[dict]:
    c1, c2 = st.columns([1, 3])
    index = c1.number_input("Page", min_value=1, value=1, step=1, key=f"{key}_page")
    data = load_page(resource, limit=page_size, offset=(index - 1) * page_size, **filters)
    total = int(data["total"])
    total_pages = max(1, (total + page_size - 1) // page_size)
    c2.caption(f"Page {index} of {total_pages} · Showing up to {page_size} rows · {total:,} total records")
    if total and (index - 1) * page_size >= total:
        st.warning("Page exceeds total available records. Select a smaller page number.")
    return data["items"]


def jump_to_incident(incident_id: int) -> None:
    st.session_state.selected_incident_id = incident_id
    st.session_state.workspace = "🚨 Incident Triage"


# --- Sidebar Control Deck ---
with st.sidebar:
    st.markdown(
        """
        <div style="padding: 4px 0 8px 0;">
            <div style="font-size:22px;font-weight:800;letter-spacing:-0.02em;color:#f8fafc;">
                🛡️ DataSentinel <span style="color:#22d3ee;">AI</span>
            </div>
            <div style="font-size:11px;letter-spacing:0.12em;color:#64748b;font-weight:700;margin-top:2px;">
                DATA RELIABILITY & ML PLATFORM
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.divider()

    selected_ws = st.radio(
        "WORKSPACE",
        WORKSPACES,
        index=WORKSPACES.index(st.session_state.workspace),
        label_visibility="collapsed",
    )
    if selected_ws != st.session_state.workspace:
        st.session_state.workspace = selected_ws

    st.divider()
    if st.button("↻ Refresh Live Telemetry", use_container_width=True, type="primary"):
        st.cache_data.clear()
        st.rerun()

    st.caption("Cache TTL: 30s · Read/Write via FastAPI")

# --- Live Health & Latency Check ---
try:
    t0 = time.perf_counter()
    with DataSentinelClient(API_BASE_URL, API_KEY) as client:
        health = client.health()
    latency_ms = int((time.perf_counter() - t0) * 1000)
except DashboardAPIError as exc:
    show_error(exc)
    st.stop()

if not API_KEY:
    st.error("API_KEY is not configured for the dashboard service.")
    st.stop()

# Fetch lightweight summary telemetry for the global header & sidebar
try:
    runs_summary = load_page("runs", limit=100)
    current_run = latest_run(runs_summary["items"])
    current_quality = load_quality(current_run["id"]) if current_run else None
except DashboardAPIError:
    runs_summary = {"items": [], "total": 0}
    current_run = None
    current_quality = None

grade_label, grade_color = quality_grade(current_quality["overall_score"]) if current_quality else ("NO DATA", "#94a3b8")
health_ok = health.get("status") == "ok"

with st.sidebar:
    st.markdown(
        f"""
        <div class="glass-panel" style="padding:12px 14px;margin-top:8px;">
            <div style="font-size:11px;color:#94a3b8;font-weight:700;letter-spacing:0.08em;">SYSTEM TELEMETRY</div>
            <div style="margin-top:8px;font-size:13px;">
                <div>API: <strong style="color:{'#10b981' if health_ok else '#f43f5e'};">{'ONLINE' if health_ok else 'DEGRADED'}</strong>
                     <span class="mono" style="color:#64748b;font-size:11px;">({latency_ms} ms)</span></div>
                <div style="margin-top:4px;">Model: <span class="mono" style="color:#67e8f9;">IsolationForest</span></div>
                <div style="margin-top:4px;">Runs Logged: <span class="mono">{runs_summary.get('total', 0)}</span></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption(f"Endpoint: `{API_BASE_URL}`")

# --- Hero Header ---
st.markdown(
    f"""
    <div class="hero-banner">
        <div>
            <div class="hero-eyebrow">ENTERPRISE DATA OBSERVABILITY / LIVE COMMAND CENTER</div>
            <h1 class="hero-title">DataSentinel AI Operations</h1>
            <p class="hero-sub">Idempotent Ingestion · 4D Quality Scoring · Isolation Forest Anomaly Detection · Auditable Incident Triage</p>
        </div>
        <div class="pill-row">
            <div class="status-pill">
                <span class="pulse-dot"></span>
                <span>FastAPI {html.escape(str(health.get('status', 'unknown')).upper())} · <span class="mono">{latency_ms}ms</span></span>
            </div>
            <div class="status-pill" style="border-color:{grade_color};color:{grade_color};">
                SLA GRADE: <strong class="mono">{grade_label}</strong>
            </div>
            <div class="status-pill">
                Active Run: <strong class="mono">#{current_run['id'] if current_run else '—'}</strong>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

section = st.session_state.workspace

try:
    # =========================================================================
    # 1. COMMAND CENTER (EXECUTIVE OVERVIEW)
    # =========================================================================
    if section == "⚡ Command Center":
        open_inc_page = load_page("incidents", limit=1, status="open")
        all_inc_page = load_page("incidents", limit=1)
        flagged_anomalies = load_page("anomalies", limit=1, is_anomaly=True)
        total_anomalies = load_page("anomalies", limit=1)

        c1, c2, c3, c4 = st.columns(4)
        overall_val = score_percent(current_quality["overall_score"]) if current_quality else 0.0
        kpi_card(
            c1,
            "Overall Quality Score",
            f"{overall_val:.2f}%" if current_quality else "N/A",
            f"Grade: {grade_label} · Run #{current_run['id']}" if current_run else "No quality report yet",
            accent=grade_color,
        )
        yield_pct = pass_rate_percent(current_run["valid_rows"], current_run["total_rows"]) if current_run else 0.0
        kpi_card(
            c2,
            "Latest Valid Yield",
            f"{current_run['valid_rows']:,}" if current_run else "0",
            f"{yield_pct:.2f}% pass · {current_run['quarantined_rows']:,} quarantined" if current_run else "Awaiting ingestion",
            accent="#10b981",
        )
        kpi_card(
            c3,
            "ML Anomalies Flagged",
            f"{flagged_anomalies['total']:,}",
            f"Out of {total_anomalies['total']:,} scored transactions",
            accent="#f59e0b",
        )
        kpi_card(
            c4,
            "Open Incidents",
            f"{open_inc_page['total']:,}",
            f"{all_inc_page['total']:,} total incidents across all runs",
            accent="#f43f5e" if open_inc_page["total"] > 0 else "#10b981",
        )

        st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

        if current_run and current_quality:
            g1, g2, g3 = st.columns([1.05, 1.15, 1.0])
            with g1:
                st.plotly_chart(quality_gauge_chart(current_quality["overall_score"]), use_container_width=True, theme=None)
            with g2:
                st.plotly_chart(quality_radar_chart(current_quality), use_container_width=True, theme=None)
            with g3:
                st.plotly_chart(
                    run_funnel_donut(current_run["valid_rows"], current_run["quarantined_rows"]),
                    use_container_width=True,
                    theme=None,
                )
        elif current_run:
            st.info(
                f"Pipeline Run #{current_run['id']} is ingested (`{current_run['valid_rows']:,}` valid rows), "
                "but intelligence scoring has not been executed yet."
            )
        else:
            st.info("No pipeline runs have been recorded yet. Run ingestion to populate live metrics.")

        # Priority Incident Spotlight & Recent Runs
        left, right = st.columns([1.1, 1.2])
        with left:
            st.markdown("### 🚨 Priority Open Incidents Spotlight")
            open_rows, _, _ = load_all("incidents", max_items=100, status="open")
            if open_rows:
                top_open = sorted(
                    open_rows,
                    key=lambda r: (severity_rank(r.get("severity", "")), -int(r.get("id", 0))),
                )[:4]
                for inc in top_open:
                    sev = str(inc["severity"]).lower()
                    sev_color = {
                        "critical": "#f43f5e",
                        "high": "#fb923c",
                        "medium": "#f59e0b",
                        "low": "#22d3ee",
                    }.get(sev, "#22d3ee")
                    st.markdown(
                        f"""
                        <div class="dossier-card" style="--sev-color:{sev_color};padding:12px 16px;margin-bottom:10px;">
                            <div style="display:flex;justify-content:space-between;align-items:center;">
                                <span>{severity_badge(sev)} &nbsp;<strong class="mono">#{inc['id']}</strong> · {html.escape(inc['title'])}</span>
                                <span class="mono" style="font-size:11px;color:#94a3b8;">Run #{inc['pipeline_run_id']}</span>
                            </div>
                            <div style="font-size:12px;color:#94a3b8;margin-top:6px;">{html.escape(inc['description'][:150])}...</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                    st.button(
                        f"Investigate & Triage #{inc['id']} →",
                        key=f"spot_{inc['id']}",
                        on_click=jump_to_incident,
                        args=(int(inc["id"]),),
                    )
            else:
                st.success("All detected incidents are currently acknowledged. Zero open alerts!")

        with right:
            st.markdown("### ⚡ Recent Pipeline Executions")
            render_table(
                runs_summary["items"][:10],
                ["id", "source_name", "status", "total_rows", "valid_rows", "quarantined_rows", "started_at"],
                download_name="recent_pipeline_runs.csv",
            )

    # =========================================================================
    # 2. DATA QUALITY & QUARANTINE INTELLIGENCE
    # =========================================================================
    elif section == "🛡️ Quality & Quarantine":
        st.subheader("Data Quality Engine & Quarantine Diagnostics")
        reports, total, truncated = load_all("quality", max_items=1000)
        st.caption(f"{total:,} quality reports stored · displaying {len(reports):,}" + (" (capped at 1,000)" if truncated else ""))

        if reports:
            st.plotly_chart(quality_trend_chart(reports), use_container_width=True, theme=None)

            run_ids = sorted({int(r["pipeline_run_id"]) for r in reports}, reverse=True)
            chosen_run = st.selectbox("Inspect Pipeline Run", run_ids, format_func=lambda rid: f"Pipeline Run #{rid}")
            report = load_quality(chosen_run)

            q1, q2, q3, q4, q5 = st.columns(5)
            kpi_card(q1, "Overall Weighted", f"{report['overall_score']:.2f}%", "Weighted SLA score", "#22d3ee")
            kpi_card(q2, "Completeness (25%)", f"{report['completeness_score']:.2f}%", "Non-empty required cells", "#10b981")
            kpi_card(q3, "Validity (35%)", f"{report['validity_score']:.2f}%", "Schema & domain rules", "#8b5cf6")
            kpi_card(q4, "Uniqueness (20%)", f"{report['uniqueness_score']:.2f}%", "Distinct transaction IDs", "#f59e0b")
            kpi_card(q5, "Consistency (20%)", f"{report['consistency_score']:.2f}%", "Currency-Country match", "#fb923c")

            st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

            metrics_blob = report.get("metrics", {}) or {}
            reasons = metrics_blob.get("validation_reasons", {})

            col_a, col_b = st.columns([1.3, 1.0])
            with col_a:
                if reasons:
                    st.plotly_chart(validation_reasons_chart(reasons), use_container_width=True, theme=None)
                else:
                    st.success("Zero quarantined validation failures for this run!")
            with col_b:
                st.markdown("#### Run Metrics & Scoring Weights")
                st.json(metrics_blob)
                st.download_button(
                    label=f"⬇ Download Run #{chosen_run} Quality JSON",
                    data=json.dumps(report, indent=2).encode("utf-8"),
                    file_name=f"quality_report_run_{chosen_run}.json",
                    mime="application/json",
                )

            st.markdown("#### All Stored Quality Reports")
            render_table(
                reports,
                ["pipeline_run_id", "overall_score", "completeness_score", "validity_score", "uniqueness_score", "consistency_score", "valid_rows", "quarantined_rows"],
                download_name="quality_reports.csv",
            )
        else:
            st.info("No quality reports available yet.")

    # =========================================================================
    # 3. ML ANOMALY ANALYTICS LAB
    # =========================================================================
    elif section == "🧠 ML Anomaly Lab":
        st.subheader("Isolation Forest Anomaly Analytics Lab")

        run_options = [0] + sorted([int(r["id"]) for r in runs_summary["items"]], reverse=True)
        f1, f2, f3 = st.columns([1.2, 1.0, 1.2])
        run_filter = f1.selectbox(
            "Pipeline Run Scope",
            run_options,
            format_func=lambda rid: "All Pipeline Runs" if rid == 0 else f"Pipeline Run #{rid}",
        )
        only_flagged = f2.toggle("Only ML-flagged anomalies", value=True)
        min_score = f3.slider("Minimum Anomaly Score Filter", min_value=-0.20, max_value=0.35, value=-0.20, step=0.01)

        filt = {
            "run_id": int(run_filter) if run_filter else None,
            "is_anomaly": True if only_flagged else None,
        }
        rows, total, truncated = load_all("anomalies", max_items=1000, **filt)

        filtered_rows = [r for r in rows if float(r.get("anomaly_score", 0.0)) >= min_score]
        band_counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
        for r in filtered_rows:
            band_counts[classify_score_band(r.get("anomaly_score", 0.0))] += 1

        k1, k2, k3, k4 = st.columns(4)
        kpi_card(k1, "Loaded Records", f"{len(filtered_rows):,}", f"{total:,} total API matches", "#22d3ee")
        kpi_card(k2, "Critical Band (≥0.15)", f"{band_counts['critical']:,}", "Severe statistical outliers", "#f43f5e")
        kpi_card(k3, "High Band (0.08–0.15)", f"{band_counts['high']:,}", "Elevated risk behavior", "#fb923c")
        kpi_card(k4, "Medium / Low", f"{band_counts['medium'] + band_counts['low']:,}", "Borderline / normal signals", "#f59e0b")

        if truncated:
            st.warning("API loaded first 1,000 matching anomaly rows. Filter by a specific Run ID for exhaustive coverage.")

        tab_viz, tab_sim, tab_data = st.tabs(["📊 Interactive Visualizations", "🧪 Feature & Risk Simulator", "📋 Anomaly Ledger"])

        with tab_viz:
            if filtered_rows:
                df_anom = frame(filtered_rows)
                v1, v2 = st.columns(2)
                with v1:
                    st.plotly_chart(anomaly_distribution_chart(df_anom), use_container_width=True, theme=None)
                with v2:
                    st.plotly_chart(anomaly_scatter_chart(df_anom), use_container_width=True, theme=None)
                st.caption("Note: `anomaly_score = -decision_function(X)` from `IsolationForest(n_estimators=200, contamination=0.03)`. Higher score = stronger anomaly signal.")
            else:
                st.info("No anomaly records match the current filters.")

        with tab_sim:
            st.markdown("#### Interactive ML Feature Vector & Incident Rule Explorer")
            st.caption("Demonstrates how `ml/anomaly_detector.py` transforms raw transactions via `StandardScaler(log1p(...))` and how `pipelines/incidents.py` triggers severity rules.")
            s1, s2 = st.columns([1.1, 1.2])
            with s1:
                sim_qty = st.slider("Purchase Quantity", min_value=1, max_value=1000, value=120, step=1)
                sim_price = st.number_input("Unit Price (currency)", min_value=0.01, max_value=100000.0, value=450.0, step=25.0)
                sim_score = st.slider("Simulated Model Anomaly Score", min_value=0.00, max_value=0.30, value=0.11, step=0.01)
            with s2:
                feats = compute_simulator_features(sim_qty, sim_price)
                sim_band = classify_score_band(sim_score)
                triggers = []
                if sim_qty >= 100:
                    triggers.append("Unusually large purchase quantity (`qty ≥ 100`)")
                if sim_price >= 10000:
                    triggers.append("High unit price (`unit_price ≥ 10,000`)")
                if feats["total_amount"] >= 50000:
                    triggers.append("High total transaction value (`total ≥ 50,000`)")
                if not triggers:
                    triggers.append("Multivariate feature combination check")

                st.markdown(
                    f"""
                    <div class="glass-panel">
                        <div style="display:flex;justify-content:space-between;align-items:center;">
                            <span style="font-weight:700;color:#f8fafc;">Computed Feature Vector</span>
                            {severity_badge(sim_band)}
                        </div>
                        <div class="mono" style="margin-top:12px;font-size:13px;line-height:1.8;">
                            total_amount = <b>{feats['total_amount']:,.2f}</b><br/>
                            log_quantity = <b>{feats['log_quantity']:.4f}</b><br/>
                            log_unit_price = <b>{feats['log_unit_price']:.4f}</b><br/>
                            log_total_amount = <b>{feats['log_total_amount']:.4f}</b>
                        </div>
                        <div style="margin-top:12px;font-size:12px;color:#94a3b8;">
                            <b>Triggered Explainability Rules:</b><br/>
                            • {'<br/>• '.join(html.escape(t) for t in triggers)}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        with tab_data:
            render_table(
                filtered_rows,
                ["id", "pipeline_run_id", "transaction_id", "is_anomaly", "anomaly_score", "model_name", "created_at"],
                download_name="anomaly_results.csv",
            )

    # =========================================================================
    # 4. INCIDENT TRIAGE & RESPONSE CENTER
    # =========================================================================
    elif section == "🚨 Incident Triage":
        st.subheader("Incident Triage & Auditable Response Center")

        run_options = [0] + sorted([int(r["id"]) for r in runs_summary["items"]], reverse=True)
        f1, f2, f3, f4 = st.columns([1.0, 1.0, 1.0, 1.4])
        sev_filter = f1.selectbox("Severity", ["All", "critical", "high", "medium", "low"])
        stat_filter = f2.selectbox("Status", ["All", "open", "acknowledged"])
        run_filter = f3.selectbox(
            "Pipeline Run",
            run_options,
            format_func=lambda rid: "All Runs" if rid == 0 else f"Run #{rid}",
        )
        search_q = f4.text_input("Search title / description", placeholder="e.g. TXN- or high unit price")

        api_filters = {
            "severity": None if sev_filter == "All" else sev_filter,
            "status": None if stat_filter == "All" else stat_filter,
            "run_id": int(run_filter) if run_filter else None,
        }
        rows, total, truncated = load_all("incidents", max_items=1000, **api_filters)

        if search_q.strip():
            q_low = search_q.strip().lower()
            rows = [
                r for r in rows
                if q_low in str(r.get("title", "")).lower()
                or q_low in str(r.get("description", "")).lower()
                or q_low in str(r.get("id", "")).lower()
            ]

        sev_counts = incident_breakdown(rows)
        st_counts = status_breakdown(rows)
        res_pct = resolution_rate_percent(rows)

        m1, m2, m3, m4 = st.columns(4)
        kpi_card(m1, "Matching Incidents", f"{len(rows):,}", f"{total:,} API matches", "#22d3ee")
        kpi_card(m2, "Open Queue", f"{st_counts.get('open', 0):,}", f"{sev_counts['critical']} critical · {sev_counts['high']} high", "#f43f5e")
        kpi_card(m3, "Acknowledged", f"{st_counts.get('acknowledged', 0):,}", "Audited in PostgreSQL", "#10b981")
        kpi_card(m4, "Resolution Rate", f"{res_pct:.1f}%", "Closed vs total matching", "#8b5cf6")

        if truncated:
            st.warning("Loaded first 1,000 incidents. Use filters to narrow results.")

        if rows:
            st.plotly_chart(incident_severity_chart(rows), use_container_width=True, theme=None)

            # Sort open + highest severity first for triage ergonomics
            sorted_rows = sorted(
                rows,
                key=lambda r: (
                    0 if str(r.get("status", "")).lower() == "open" else 1,
                    severity_rank(r.get("severity", "")),
                    -int(r.get("id", 0)),
                ),
            )
            id_list = [int(i["id"]) for i in sorted_rows]
            default_idx = 0
            if st.session_state.selected_incident_id in id_list:
                default_idx = id_list.index(st.session_state.selected_incident_id)

            left_col, right_col = st.columns([1.05, 1.15])
            with left_col:
                st.markdown("#### 📋 Triage Queue")
                render_table(
                    sorted_rows,
                    ["id", "severity", "status", "title", "pipeline_run_id", "created_at"],
                    download_name="incidents_queue.csv",
                )

            with right_col:
                st.markdown("#### 🔍 Incident Investigation Dossier")
                by_id = {int(i["id"]): i for i in sorted_rows}
                chosen_id = st.selectbox(
                    "Select Incident to Inspect",
                    id_list,
                    index=default_idx,
                    format_func=lambda iid: (
                        f"[{by_id[iid]['severity'].upper()} · {by_id[iid]['status'].upper()}] "
                        f"#{iid} — {by_id[iid]['title']}"
                    ),
                )
                st.session_state.selected_incident_id = chosen_id
                inc = by_id[chosen_id]
                sev = str(inc["severity"]).lower()
                sev_color = {
                    "critical": "#f43f5e",
                    "high": "#fb923c",
                    "medium": "#f59e0b",
                    "low": "#22d3ee",
                }.get(sev, "#22d3ee")

                st.markdown(
                    f"""
                    <div class="dossier-card" style="--sev-color:{sev_color};">
                        <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
                            <div>{severity_badge(sev)} &nbsp; {status_badge(inc['status'])}</div>
                            <span class="mono" style="font-size:12px;color:#94a3b8;">
                                Incident #{inc['id']} · Run #{inc['pipeline_run_id']} · Tx #{inc['transaction_id']}
                            </span>
                        </div>
                        <h3 style="margin:12px 0 6px 0;font-size:18px;">{html.escape(inc['title'])}</h3>
                        <p style="color:#cbd5e1;font-size:14px;line-height:1.55;margin-bottom:12px;">
                            {html.escape(inc['description'])}
                        </p>
                        <div style="background:rgba(34,211,238,0.08);border:1px solid rgba(34,211,238,0.25);border-radius:10px;padding:10px 14px;">
                            <div style="font-size:11px;font-weight:700;color:#22d3ee;letter-spacing:0.08em;">RECOMMENDED ACTION</div>
                            <div style="font-size:13px;color:#e2e8f0;margin-top:4px;">{html.escape(inc['recommended_action'])}</div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                if inc["status"] == "open":
                    with st.form("ack_form"):
                        st.markdown("**Transactional Acknowledgement (`PATCH /api/v1/incidents/{id}/acknowledge`)**")
                        actor = st.text_input("Analyst / Actor ID", placeholder="lead_analyst_01", max_chars=100)
                        note = st.text_area(
                            "Investigation & Resolution Note",
                            placeholder="Verified transaction anomaly with operations; escalated for billing review.",
                            max_chars=1000,
                        )
                        confirm = st.checkbox("I confirm this acknowledgement should be permanently logged to the audit trail.")
                        submitted = st.form_submit_button("✓ Acknowledge Incident", type="primary", use_container_width=True)
                    if submitted:
                        if not confirm:
                            st.warning("Please check the confirmation box before submitting.")
                        else:
                            try:
                                with DataSentinelClient(API_BASE_URL, API_KEY) as api:
                                    api.acknowledge(chosen_id, actor=actor, note=note)
                                st.cache_data.clear()
                                st.success(f"Incident #{chosen_id} acknowledged! Row lock released & audit log committed.")
                                st.rerun()
                            except (DashboardAPIError, ValueError) as exc:
                                show_error(exc)
                else:
                    st.success("This incident has been acknowledged and sealed in the audit trail.")

                # Incident-specific Audit Logs
                inc_logs = load_page("audit-logs", limit=20, incident_id=chosen_id)
                if inc_logs["items"]:
                    st.markdown("**Audit History for this Incident**")
                    render_table(inc_logs["items"], ["id", "actor", "action", "details", "created_at"])
        else:
            st.info("No incidents match the selected filters.")

    # =========================================================================
    # 5. PIPELINE LINEAGE, AUDIT TRAIL & SYSTEM ARCHITECTURE
    # =========================================================================
    else:
        tab_runs, tab_audit, tab_arch = st.tabs(["🔄 Pipeline Run History", "🔐 Immutable Audit Trail", "🏛️ System Architecture Blueprint"])

        with tab_runs:
            st.subheader("Ingestion Pipeline Execution Lineage")
            runs_page = page_selector("runs", key="pipeline")
            render_table(
                runs_page,
                ["id", "source_name", "status", "total_rows", "valid_rows", "quarantined_rows", "started_at", "finished_at"],
                download_name="pipeline_runs_page.csv",
            )

        with tab_audit:
            st.subheader("Immutable Incident Audit Trail")
            inc_id_filter = st.number_input("Filter by Incident ID (0 = all)", min_value=0, value=0, step=1)
            logs_page = page_selector("audit-logs", key="audit", incident_id=int(inc_id_filter) if inc_id_filter else None)
            render_table(
                logs_page,
                ["id", "incident_id", "actor", "action", "details", "created_at"],
                download_name="audit_logs_page.csv",
            )
            st.caption("Audit records are append-only and committed atomically inside the FastAPI `PATCH /acknowledge` transaction with `SELECT ... FOR UPDATE`.")

        with tab_arch:
            st.subheader("End-to-End Engineering Architecture")
            st.caption("Designed for production reliability: deterministic idempotency, zero silent drops, ML explainability, and auditable API mutations.")

            a1, a2, a3, a4, a5 = st.columns(5)
            stages = [
                ("01 · INGESTION", "SHA-256 Idempotency", "File hash dedup + per-source unique transaction constraint prevents double-processing."),
                ("02 · VALIDATION", "Quarantine Engine", "Strict Decimal currency, ISO date, & schema rules isolate bad rows with reason codes."),
                ("03 · QUALITY", "4D Scoring Model", "Weighted Completeness (25%), Validity (35%), Uniqueness (20%), Consistency (20%)."),
                ("04 · ML ENGINE", "Isolation Forest", "200 trees + StandardScaler over log1p(qty, price, total) flags statistical outliers."),
                ("05 · API & UI", "FastAPI + Streamlit", "X-API-Key auth, FOR UPDATE row locking, immutable AuditLog, & live Plotly UI."),
            ]
            for col, (step, title, desc) in zip([a1, a2, a3, a4, a5], stages):
                col.markdown(
                    f"""
                    <div class="arch-card">
                        <div class="arch-step">{step}</div>
                        <div style="font-size:15px;font-weight:700;color:#f8fafc;margin:6px 0;">{title}</div>
                        <div style="font-size:12px;color:#94a3b8;line-height:1.5;">{desc}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
            st.markdown("#### Live API Contract & Service Inventory")
            endpoints = [
                {"Method": "GET", "Endpoint": "/health", "Auth": "Public", "Purpose": "Liveness & service status probe"},
                {"Method": "GET", "Endpoint": "/api/v1/runs", "Auth": "X-API-Key", "Purpose": "Paginated pipeline execution history"},
                {"Method": "GET", "Endpoint": "/api/v1/quality/{run_id}", "Auth": "X-API-Key", "Purpose": "4D data quality report & quarantine metrics"},
                {"Method": "GET", "Endpoint": "/api/v1/anomalies", "Auth": "X-API-Key", "Purpose": "IsolationForest scores & anomaly flags"},
                {"Method": "GET", "Endpoint": "/api/v1/incidents", "Auth": "X-API-Key", "Purpose": "Filterable data incident queue"},
                {"Method": "PATCH", "Endpoint": "/api/v1/incidents/{id}/acknowledge", "Auth": "X-API-Key", "Purpose": "Row-locked status update + transactional AuditLog"},
                {"Method": "GET", "Endpoint": "/api/v1/audit-logs", "Auth": "X-API-Key", "Purpose": "Immutable incident audit trail"},
            ]
            st.dataframe(pd.DataFrame(endpoints), use_container_width=True, hide_index=True)

except DashboardAPIError as exc:
    show_error(exc)
except (KeyError, TypeError, ValueError) as exc:
    st.error(f"Unexpected API response format: {exc}")
