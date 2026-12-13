from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_get_unknown_expense_returns_not_found():
    storage.clear()
    response = client.get("/items/42")

    assert response.status_code == 404
    assert response.json()["detail"] == "Запис не знайдено"


def test_empty_title_is_rejected_without_storing_expense():
    storage.clear()
    response = client.post("/items", json={"title": ""})

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "title"]
    assert client.get("/items").json() == []
