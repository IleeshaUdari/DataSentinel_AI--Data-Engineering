"""Typed-ish, independently testable client for the Day 3 FastAPI contract."""
from __future__ import annotations
import os
from typing import Any
import httpx


class DashboardAPIError(RuntimeError):
    """Raised when the dashboard cannot complete a backend operation."""


class DataSentinelClient:
    def __init__(self, base_url: str | None = None, api_key: str | None = None,
                 transport: httpx.BaseTransport | None = None, timeout: float = 15.0):
        self.base_url = (base_url or os.getenv("API_BASE_URL", "http://api:8000")).rstrip("/")
        self.api_key = api_key if api_key is not None else os.getenv("API_KEY", "")
        self._client = httpx.Client(base_url=self.base_url,
                                    headers={"X-API-Key": self.api_key},
                                    timeout=timeout, transport=transport)

    def close(self) -> None:
        self._client.close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    def _request(self, method: str, path: str, *, params: dict | None = None,
                 json: dict | None = None) -> Any:
        try:
            response = self._client.request(method, path, params=params, json=json)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as exc:
            detail = ""
            try:
                detail = str(exc.response.json().get("detail", ""))
            except (ValueError, AttributeError):
                pass
            raise DashboardAPIError(f"API returned {exc.response.status_code}: {detail or exc.response.reason_phrase}") from exc
        except (httpx.RequestError, ValueError) as exc:
            raise DashboardAPIError(f"API unavailable or invalid response: {exc}") from exc

    def health(self) -> dict:
        return self._request("GET", "/health")

    def page(self, resource: str, *, limit: int = 100, offset: int = 0, **filters) -> dict:
        allowed = {"runs", "quality", "anomalies", "incidents", "audit-logs"}
        if resource not in allowed:
            raise ValueError(f"Unknown resource: {resource}")
        if not 1 <= limit <= 100 or offset < 0:
            raise ValueError("limit must be 1..100 and offset >= 0")
        params = {"limit": limit, "offset": offset}
        params.update({key: value for key, value in filters.items() if value is not None})
        return self._request("GET", f"/api/v1/{resource}", params=params)

    def get_quality(self, run_id: int) -> dict:
        return self._request("GET", f"/api/v1/quality/{int(run_id)}")

    def get_incident(self, incident_id: int) -> dict:
        return self._request("GET", f"/api/v1/incidents/{int(incident_id)}")

    def acknowledge(self, incident_id: int, *, actor: str, note: str) -> dict:
        if len(actor.strip()) < 2 or len(note.strip()) < 3:
            raise ValueError("Actor must be at least 2 characters and note at least 3")
        return self._request("PATCH", f"/api/v1/incidents/{int(incident_id)}/acknowledge",
                             json={"actor": actor.strip(), "note": note.strip()})


def fetch_all(client: DataSentinelClient, resource: str, *, max_items: int = 1000,
              **filters) -> tuple[list[dict], int, bool]:
    """Fetch up to max_items in batches; return (items, total, truncated)."""
    if max_items < 1:
        raise ValueError("max_items must be positive")
    items: list[dict] = []
    total = 0
    while len(items) < max_items:
        size = min(100, max_items - len(items))
        page = client.page(resource, limit=size, offset=len(items), **filters)
        total = int(page["total"])
        batch = page["items"]
        items.extend(batch)
        if not batch or len(items) >= total:
            break
    return items, total, len(items) < total
