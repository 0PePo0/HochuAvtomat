import secrets

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


@pytest.fixture
def key(monkeypatch):
    value = secrets.token_urlsafe(32)
    monkeypatch.setenv("INTERNAL_API_KEY", value)
    return value


def test_summary_lists_items(key):
    storage.clear()
    client.post("/items", json={"title": "Квитки"})

    response = client.get("/summary", headers={"X-Internal-Key": key})

    assert response.status_code == 200
    assert response.text == "Записів: 1\n#1 [new] Квитки\n"


def test_summary_without_header(key):
    assert client.get("/summary").status_code == 401


def test_summary_rotates_key_between_requests(key, monkeypatch):
    headers = {"X-Internal-Key": key}
    assert client.get("/summary", headers=headers).status_code == 200
    monkeypatch.setenv("INTERNAL_API_KEY", secrets.token_urlsafe(32))
    assert client.get("/summary", headers=headers).status_code == 401


@pytest.mark.parametrize("value", [None, "", "   "])
def test_unconfigured_summary_does_not_block_health(monkeypatch, value):
    if value is None:
        monkeypatch.delenv("INTERNAL_API_KEY", raising=False)
    else:
        monkeypatch.setenv("INTERNAL_API_KEY", value)
    assert client.get("/summary").status_code == 503
    assert client.get("/health").status_code == 200
