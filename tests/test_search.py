import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage


@pytest.fixture
def client():
    storage.clear()
    api = TestClient(app)
    for payload in [
        {"title": "Квитки на потяг", "status": "done"},
        {"title": "Вечеря", "description": "Після купівлі квитків", "status": "done"},
        {"title": "Два квитки в кіно", "status": "new"},
    ]:
        assert api.post("/items", json=payload).status_code == 201
    return api


@pytest.mark.parametrize("query", ["квит", "КВИТ"])
def test_search_title_ignores_case_and_skips_description(client, query):
    result = client.get("/items", params={"q": query})
    assert result.status_code == 200
    assert [item["title"] for item in result.json()] == ["Квитки на потяг", "Два квитки в кіно"]


def test_search_with_status(client):
    result = client.get("/items", params={"q": "квит", "status": "done"})
    assert [item["title"] for item in result.json()] == ["Квитки на потяг"]


def test_search_with_sort(client):
    result = client.get("/items", params={"q": "квит", "sort": "-created_at"})
    assert [item["title"] for item in result.json()] == ["Два квитки в кіно", "Квитки на потяг"]


def test_empty_and_unmatched_search(client):
    assert client.get("/items?q=").json() == client.get("/items").json()
    assert client.get("/items", params={"q": "Таксі"}).json() == []
