import httpx
import pytest
from dashboard.client import DataSentinelClient, DashboardAPIError, fetch_all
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
)


def test_health():
    def handler(req):
        assert req.url.path == "/health"
        return httpx.Response(200, json={"status": "ok"})
    with DataSentinelClient("http://test", "key", transport=httpx.MockTransport(handler)) as client:
        assert client.health()["status"] == "ok"


def test_auth_header_and_filters():
    def handler(req):
        assert req.headers["X-API-Key"] == "secret"
        assert req.url.params["severity"] == "high"
        assert req.url.params["limit"] == "25"
        assert "status" not in req.url.params
        return httpx.Response(200, json={"items": [], "total": 0, "limit": 25, "offset": 0})
    with DataSentinelClient("http://test", "secret", transport=httpx.MockTransport(handler)) as client:
        assert client.page("incidents", limit=25, severity="high", status=None)["total"] == 0


def test_acknowledgement_payload():
    def handler(req):
        assert req.method == "PATCH"
        assert req.url.path == "/api/v1/incidents/5/acknowledge"
        assert b'"actor":"analyst_01"' in req.content
        return httpx.Response(200, json={"id": 5, "status": "acknowledged"})
    with DataSentinelClient("http://test", "secret", transport=httpx.MockTransport(handler)) as client:
        assert client.acknowledge(5, actor="analyst_01", note="Reviewed record")["status"] == "acknowledged"


def test_api_errors():
    with DataSentinelClient("http://test", "bad", transport=httpx.MockTransport(
        lambda req: httpx.Response(401, json={"detail": "Invalid API key"}))) as client:
        with pytest.raises(DashboardAPIError, match="401"):
            client.page("runs")


def test_pagination_fetch_all():
    def handler(req):
        offset = int(req.url.params["offset"])
        limit = int(req.url.params["limit"])
        return httpx.Response(200, json={"items": [{"id": i} for i in range(offset, min(offset+limit, 230))], "total": 230})
    with DataSentinelClient("http://test", "key", transport=httpx.MockTransport(handler)) as client:
        rows, total, truncated = fetch_all(client, "runs")
        assert (len(rows), total, truncated) == (230, 230, False)
        rows, total, truncated = fetch_all(client, "runs", max_items=120)
        assert (len(rows), total, truncated) == (120, 230, True)


def test_pagination_validation():
    with DataSentinelClient("http://test", "key") as client:
        with pytest.raises(ValueError):
            client.page("runs", limit=101)
        with pytest.raises(ValueError):
            client.page("invalid")


def test_metrics():
    assert latest_run([{"id": 2}, {"id": 5}])["id"] == 5
    assert latest_run([]) is None
    assert incident_breakdown([{"severity": "high"}, {"severity": "high"}, {"severity": "low"}]) == {
        "critical": 0, "high": 2, "medium": 0, "low": 1}
    assert score_percent("83.41") == 83.41
    assert score_percent(None) == 0
    assert score_percent(120) == 100


def test_acknowledge_input_validation():
    with DataSentinelClient("http://test", "key") as client:
        with pytest.raises(ValueError):
            client.acknowledge(1, actor="a", note="ok")


def test_extended_dashboard_metrics():
    assert pass_rate_percent(98, 100) == 98.0
    assert pass_rate_percent(0, 0) == 100.0
    assert resolution_rate_percent([{"status": "acknowledged"}, {"status": "open"}]) == 50.0
    assert resolution_rate_percent([]) == 100.0
    assert severity_rank("critical") < severity_rank("high") < severity_rank("medium") < severity_rank("low")
    assert classify_score_band(0.18) == "critical"
    assert classify_score_band(0.09) == "high"
    assert classify_score_band(0.04) == "medium"
    assert classify_score_band(0.01) == "low"
    assert quality_grade(96)[0] == "OPTIMAL"
    assert quality_grade(88)[0] == "HEALTHY"
    assert quality_grade(75)[0] == "DEGRADED"
    assert quality_grade(50)[0] == "CRITICAL"
    feats = compute_simulator_features(10, 25.0)
    assert feats["total_amount"] == 250.0
    assert feats["log_total_amount"] > feats["log_unit_price"] > feats["log_quantity"] > 0
