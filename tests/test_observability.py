import json
from datetime import datetime, timedelta
from io import StringIO

import pytest
from fastapi.testclient import TestClient

from app import observability
from app.main import app
from app.storage import storage


@pytest.fixture
def events(monkeypatch):
    stream = StringIO()
    monkeypatch.setattr(observability.handler, "stream", stream)
    return lambda: [json.loads(line) for line in stream.getvalue().splitlines()]


def test_request_events_and_header(events):
    storage.clear()
    client = TestClient(app)
    created = client.post("/items", json={"title": "Приватна покупка"})
    missing = client.get("/items/99999?token=private")
    invalid = client.post("/items", json={"title": ""})
    rows = events()
    requests = [row for row in rows if row["event"] == "request"]
    assert [row["status"] for row in requests] == [201, 404, 422]
    assert [row["level"] for row in requests] == ["info", "warning", "warning"]
    assert [row["method"] for row in requests] == ["POST", "GET", "POST"]
    assert [row["path"] for row in requests] == ["/items", "/items/99999", "/items"]
    ids = [response.headers["X-Request-ID"] for response in (created, missing, invalid)]
    assert len(set(ids)) == 3
    assert [row["request_id"] for row in requests] == ids
    assert requests[1]["reason"] == "item_not_found"
    assert requests[2]["reason"] == "string_too_short"
    for row in requests:
        assert datetime.fromisoformat(row["ts"]).utcoffset() == timedelta(0)
        assert row["duration_ms"] >= 0
    (item,) = [row for row in rows if row["event"] == "item.created"]
    assert item["request_id"] == ids[0]
    assert item["item_id"] == created.json()["id"]
    assert "Приватна покупка" not in str(rows)
    assert "private" not in str(rows)


def test_exception_reported_once_and_propagated(monkeypatch, events):
    def broken_lookup(item_id):
        raise RuntimeError("private data")

    monkeypatch.setattr(storage, "get", broken_lookup)
    client = TestClient(app, raise_server_exceptions=False)
    before = client.get("/metrics").json()
    response = client.get("/items/1")
    row = events()[-1]
    assert response.status_code == row["status"] == 500
    assert response.headers["X-Request-ID"] == row["request_id"]
    assert row["level"] == "error"
    assert row["exception"] == "RuntimeError"
    assert "private data" not in str(row)
    after = client.get("/metrics").json()
    assert after["errors_total"] == before["errors_total"] + 1
    # Попереднє читання метрик теж завершилося після свого знімка.
    assert after["requests_total"] == before["requests_total"] + 2
    assert after["status_codes"]["500"] == before["status_codes"].get("500", 0) + 1
    with pytest.raises(RuntimeError, match="private data"):
        TestClient(app).get("/items/1")


def test_metrics_percentile_and_status_classes():
    metrics = observability.Metrics()
    assert metrics.snapshot()["duration_ms_p95"] == 0
    for i in range(1, 19):
        metrics.record(200, i)
    metrics.record(422, 19)
    metrics.record(503, 1000)
    assert metrics.snapshot() == {
        "requests_total": 20,
        "errors_total": 1,
        "status_codes": {200: 18, 422: 1, 503: 1},
        "duration_ms_p95": 19,
    }
