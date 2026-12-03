"""Pure calculations shared by UI and unit tests."""
from __future__ import annotations

import math
from collections import Counter


def latest_run(runs: list[dict]) -> dict | None:
    return max(runs, key=lambda r: int(r.get("id", 0)), default=None)


def incident_breakdown(incidents: list[dict]) -> dict[str, int]:
    counts = Counter(str(i.get("severity", "unknown")).lower() for i in incidents)
    return {name: counts.get(name, 0) for name in ("critical", "high", "medium", "low")}


def status_breakdown(incidents: list[dict]) -> dict[str, int]:
    return dict(Counter(str(i.get("status", "unknown")).lower() for i in incidents))


def score_percent(value: object) -> float:
    try:
        return max(0.0, min(100.0, float(value)))
    except (TypeError, ValueError):
        return 0.0


def pass_rate_percent(valid_rows: object, total_rows: object) -> float:
    try:
        valid = float(valid_rows)
        total = float(total_rows)
    except (TypeError, ValueError):
        return 0.0
    if total <= 0:
        return 100.0
    return round(max(0.0, min(100.0, 100.0 * valid / total)), 2)


def resolution_rate_percent(incidents: list[dict]) -> float:
    if not incidents:
        return 100.0
    acked = sum(1 for item in incidents if str(item.get("status", "")).lower() == "acknowledged")
    return round(100.0 * acked / len(incidents), 2)


def severity_rank(severity: str) -> int:
    order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    return order.get(str(severity).lower(), 4)


def classify_score_band(anomaly_score: object) -> str:
    try:
        score = float(anomaly_score)
    except (TypeError, ValueError):
        return "low"
    if score >= 0.15:
        return "critical"
    if score >= 0.08:
        return "high"
    if score >= 0.03:
        return "medium"
    return "low"


def quality_grade(score: object) -> tuple[str, str]:
    val = score_percent(score)
    if val >= 95.0:
        return "OPTIMAL", "#10b981"
    if val >= 85.0:
        return "HEALTHY", "#22d3ee"
    if val >= 70.0:
        return "DEGRADED", "#f59e0b"
    return "CRITICAL", "#f43f5e"


def compute_simulator_features(quantity: int, unit_price: float) -> dict[str, float]:
    qty = max(0, int(quantity))
    price = max(0.0, float(unit_price))
    total = qty * price
    return {
        "total_amount": round(total, 2),
        "log_quantity": round(math.log1p(qty), 4),
        "log_unit_price": round(math.log1p(price), 4),
        "log_total_amount": round(math.log1p(total), 4),
    }
