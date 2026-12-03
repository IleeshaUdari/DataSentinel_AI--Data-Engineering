"""Interactive Plotly visual components for the DataSentinel AI Command Center."""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

from dashboard.metrics import classify_score_band, score_percent

PALETTE = {
    "cyan": "#22d3ee",
    "teal": "#14b8a6",
    "emerald": "#10b981",
    "amber": "#f59e0b",
    "orange": "#fb923c",
    "rose": "#f43f5e",
    "violet": "#8b5cf6",
    "slate": "#94a3b8",
    "grid": "rgba(148, 163, 184, 0.12)",
    "text": "#e2e8f0",
    "muted": "#94a3b8",
}

SEVERITY_COLORS = {
    "critical": PALETTE["rose"],
    "high": PALETTE["orange"],
    "medium": PALETTE["amber"],
    "low": PALETTE["cyan"],
}


def _base_layout(title: str | None = None, height: int = 330) -> dict:
    return {
        "title": {"text": title, "font": {"size": 14, "color": "#f8fafc"}, "x": 0.01} if title else None,
        "height": height,
        "margin": {"l": 24, "r": 24, "t": 44 if title else 20, "b": 28},
        "paper_bgcolor": "rgba(0,0,0,0)",
        "plot_bgcolor": "rgba(0,0,0,0)",
        "font": {"family": "Plus Jakarta Sans, sans-serif", "color": "#e2e8f0", "size": 12},
        "hoverlabel": {"bgcolor": "#0f172a", "bordercolor": "#334155", "font": {"color": "#f8fafc"}},
    }


def _finish_dark(fig: go.Figure) -> go.Figure:
    fig.update_xaxes(tickfont={"color": "#cbd5e1"}, title_font={"color": "#cbd5e1"})
    fig.update_yaxes(tickfont={"color": "#cbd5e1"}, title_font={"color": "#cbd5e1"})
    fig.update_layout(legend_font_color="#e2e8f0")
    return fig


def quality_gauge_chart(overall_score: float) -> go.Figure:
    val = score_percent(overall_score)
    bar_color = (
        PALETTE["emerald"] if val >= 95
        else PALETTE["cyan"] if val >= 85
        else PALETTE["amber"] if val >= 70
        else PALETTE["rose"]
    )
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number+delta",
            value=val,
            number={"suffix": "%", "font": {"size": 36, "color": "#f8fafc"}},
            delta={"reference": 90.0, "increasing": {"color": PALETTE["emerald"]}, "decreasing": {"color": PALETTE["rose"]}},
            title={"text": "Overall Quality SLA (Target 90%)", "font": {"size": 13, "color": PALETTE["muted"]}},
            gauge={
                "axis": {"range": [0, 100], "tickwidth": 1, "tickcolor": PALETTE["muted"]},
                "bar": {"color": bar_color, "thickness": 0.72},
                "bgcolor": "rgba(30, 41, 59, 0.55)",
                "borderwidth": 1,
                "bordercolor": "rgba(148, 163, 184, 0.2)",
                "steps": [
                    {"range": [0, 70], "color": "rgba(244, 63, 94, 0.14)"},
                    {"range": [70, 90], "color": "rgba(245, 158, 11, 0.14)"},
                    {"range": [90, 100], "color": "rgba(16, 185, 129, 0.14)"},
                ],
                "threshold": {"line": {"color": "#f8fafc", "width": 2}, "thickness": 0.85, "value": 90},
            },
        )
    )
    fig.update_layout(**_base_layout(height=280))
    return fig


def quality_radar_chart(quality: dict) -> go.Figure:
    dims = ["Completeness", "Validity", "Uniqueness", "Consistency"]
    vals = [
        score_percent(quality.get("completeness_score")),
        score_percent(quality.get("validity_score")),
        score_percent(quality.get("uniqueness_score")),
        score_percent(quality.get("consistency_score")),
    ]
    fig = go.Figure(
        go.Scatterpolar(
            r=vals + [vals[0]],
            theta=dims + [dims[0]],
            fill="toself",
            fillcolor="rgba(34, 211, 238, 0.18)",
            line={"color": PALETTE["cyan"], "width": 2.5},
            marker={"size": 7, "color": "#f8fafc", "line": {"color": PALETTE["cyan"], "width": 2}},
            name="Score %",
            hovertemplate="%{theta}: <b>%{r:.2f}%</b><extra></extra>",
        )
    )
    fig.update_layout(
        **_base_layout("4-Dimension Quality Profile", height=280),
        polar={
            "bgcolor": "rgba(15, 23, 42, 0.45)",
            "radialaxis": {"visible": True, "range": [0, 100], "gridcolor": PALETTE["grid"], "tickfont": {"size": 10}},
            "angularaxis": {"gridcolor": PALETTE["grid"], "tickfont": {"size": 11, "color": "#e2e8f0"}},
        },
        showlegend=False,
    )
    return fig


def run_funnel_donut(valid_rows: int, quarantined_rows: int) -> go.Figure:
    total = max(0, int(valid_rows)) + max(0, int(quarantined_rows))
    fig = go.Figure(
        go.Pie(
            labels=["Valid Accepted", "Quarantined"],
            values=[max(0, int(valid_rows)), max(0, int(quarantined_rows))],
            hole=0.66,
            marker={"colors": [PALETTE["emerald"], PALETTE["rose"]], "line": {"color": "#0b1120", "width": 2}},
            textinfo="percent",
            textfont={"color": "#f8fafc", "size": 12},
            hovertemplate="%{label}: <b>%{value:,}</b> (%{percent})<extra></extra>",
        )
    )
    fig.update_layout(
        **_base_layout("Ingestion Yield Breakdown", height=280),
        annotations=[
            {
                "text": f"<b>{total:,}</b><br><span style='font-size:11px;color:#94a3b8'>Total Rows</span>",
                "x": 0.5,
                "y": 0.5,
                "font": {"size": 16, "color": "#f8fafc"},
                "showarrow": False,
            }
        ],
        legend={"orientation": "h", "y": -0.06, "x": 0.5, "xanchor": "center"},
    )
    return _finish_dark(fig)


def quality_trend_chart(reports: list[dict]) -> go.Figure:
    df = pd.DataFrame(reports).sort_values("pipeline_run_id")
    fig = go.Figure()
    series = [
        ("overall_score", "Overall", PALETTE["cyan"], 3, "tozeroy"),
        ("completeness_score", "Completeness", PALETTE["emerald"], 2, None),
        ("validity_score", "Validity", PALETTE["violet"], 2, None),
        ("uniqueness_score", "Uniqueness", PALETTE["amber"], 2, None),
        ("consistency_score", "Consistency", PALETTE["orange"], 2, None),
    ]
    for col, label, color, width, fill in series:
        if col in df.columns:
            fig.add_trace(
                go.Scatter(
                    x=df["pipeline_run_id"].astype(str).apply(lambda r: f"Run #{r}"),
                    y=df[col],
                    name=label,
                    mode="lines+markers",
                    line={"color": color, "width": width},
                    marker={"size": 6},
                    fill=fill,
                    fillcolor="rgba(34, 211, 238, 0.08)" if fill else None,
                )
            )
    fig.update_layout(
        **_base_layout("Quality Trajectory Across Pipeline Runs", height=320),
        hovermode="x unified",
        yaxis={"range": [0, 103], "gridcolor": PALETTE["grid"], "title": "Score (%)"},
        xaxis={"gridcolor": PALETTE["grid"], "title": "Pipeline Run"},
        legend={"orientation": "h", "y": 1.12, "x": 0.5, "xanchor": "center"},
    )
    return _finish_dark(fig)


def validation_reasons_chart(reasons: dict) -> go.Figure:
    sorted_items = sorted(reasons.items(), key=lambda kv: kv[1])
    labels = [k.replace("_", " ").title() for k, _ in sorted_items]
    counts = [v for _, v in sorted_items]
    fig = go.Figure(
        go.Bar(
            x=counts,
            y=labels,
            orientation="h",
            marker={
                "color": counts,
                "colorscale": [[0, "#f59e0b"], [1, "#f43f5e"]],
                "line": {"width": 0},
            },
            text=counts,
            textposition="outside",
            hovertemplate="%{y}: <b>%{x:,}</b> quarantined rows<extra></extra>",
        )
    )
    fig.update_layout(
        **_base_layout("Quarantine Root-Cause Breakdown", height=max(260, 42 * len(labels) + 70)),
        xaxis={"gridcolor": PALETTE["grid"], "title": "Rejected Row Count"},
        yaxis={"gridcolor": PALETTE["grid"]},
    )
    return _finish_dark(fig)


def anomaly_distribution_chart(df: pd.DataFrame) -> go.Figure:
    scores = pd.to_numeric(df["anomaly_score"], errors="coerce").dropna()
    fig = go.Figure(
        go.Histogram(
            x=scores,
            nbinsx=28,
            marker={"color": PALETTE["cyan"], "line": {"color": "#0b1120", "width": 1}},
            opacity=0.88,
            name="Transactions",
            hovertemplate="Score bin: %{x}<br>Count: <b>%{y}</b><extra></extra>",
        )
    )
    for threshold, label, color in [
        (0.03, "Medium ≥ 0.03", PALETTE["amber"]),
        (0.08, "High ≥ 0.08", PALETTE["orange"]),
        (0.15, "Critical ≥ 0.15", PALETTE["rose"]),
    ]:
        fig.add_vline(
            x=threshold,
            line_dash="dash",
            line_color=color,
            line_width=1.5,
            annotation_text=label,
            annotation_position="top",
            annotation_font={"color": color, "size": 10},
        )
    fig.update_layout(
        **_base_layout("Isolation Forest Anomaly Score Distribution", height=320),
        xaxis={"gridcolor": PALETTE["grid"], "title": "Anomaly Score (-decision_function)"},
        yaxis={"gridcolor": PALETTE["grid"], "title": "Record Count"},
        showlegend=False,
    )
    return _finish_dark(fig)


def anomaly_scatter_chart(df: pd.DataFrame) -> go.Figure:
    work = df.copy()
    work["anomaly_score"] = pd.to_numeric(work["anomaly_score"], errors="coerce")
    work["band"] = work["anomaly_score"].apply(classify_score_band)
    fig = go.Figure()
    for band in ("low", "medium", "high", "critical"):
        sub = work[work["band"] == band]
        if sub.empty:
            continue
        fig.add_trace(
            go.Scatter(
                x=sub["transaction_id"],
                y=sub["anomaly_score"],
                mode="markers",
                name=band.title(),
                marker={
                    "color": SEVERITY_COLORS[band],
                    "size": 9 if band in ("high", "critical") else 7,
                    "opacity": 0.9 if band in ("high", "critical") else 0.72,
                    "line": {"color": "#0b1120", "width": 1},
                },
                customdata=sub[["id", "pipeline_run_id", "is_anomaly"]],
                hovertemplate=(
                    "Tx Row ID: <b>%{x}</b><br>"
                    "Score: <b>%{y:.4f}</b><br>"
                    "Run #%{customdata[1]} | Flagged: %{customdata[2]}<extra></extra>"
                ),
            )
        )
    fig.update_layout(
        **_base_layout("Transaction Risk Scatter by Severity Band", height=320),
        xaxis={"gridcolor": PALETTE["grid"], "title": "Transaction DB ID"},
        yaxis={"gridcolor": PALETTE["grid"], "title": "Anomaly Score"},
        legend={"orientation": "h", "y": 1.12, "x": 0.5, "xanchor": "center"},
    )
    return _finish_dark(fig)


def incident_severity_chart(incidents: list[dict]) -> go.Figure:
    severities = ["critical", "high", "medium", "low"]
    open_counts = [
        sum(1 for i in incidents if str(i.get("severity", "")).lower() == sev and str(i.get("status", "")).lower() == "open")
        for sev in severities
    ]
    ack_counts = [
        sum(1 for i in incidents if str(i.get("severity", "")).lower() == sev and str(i.get("status", "")).lower() == "acknowledged")
        for sev in severities
    ]
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Open",
            x=[s.title() for s in severities],
            y=open_counts,
            marker={"color": [SEVERITY_COLORS[s] for s in severities]},
            text=open_counts,
            textposition="auto",
        )
    )
    fig.add_trace(
        go.Bar(
            name="Acknowledged",
            x=[s.title() for s in severities],
            y=ack_counts,
            marker={"color": "rgba(16, 185, 129, 0.55)", "line": {"color": PALETTE["emerald"], "width": 1.5}},
            text=ack_counts,
            textposition="auto",
        )
    )
    fig.update_layout(
        **_base_layout("Incident Queue: Open vs Acknowledged by Severity", height=300),
        barmode="stack",
        xaxis={"gridcolor": PALETTE["grid"]},
        yaxis={"gridcolor": PALETTE["grid"], "title": "Incidents"},
        legend={"orientation": "h", "y": 1.12, "x": 0.5, "xanchor": "center"},
    )
    return _finish_dark(fig)
