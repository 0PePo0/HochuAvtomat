from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_delete_only_removes_the_selected_copy():
    storage.clear()
    purchase = {"title": "Вечеря", "description": "350 грн"}
    original = client.post("/items", json=purchase).json()
    duplicate = client.post("/items", json=purchase).json()
    url = f"/items/{duplicate['id']}"

    response = client.delete(url)
    assert response.status_code == 204
    assert response.content == b""
    assert client.get("/items").json() == [original]
    assert client.get(url).status_code == 404
    assert client.delete(url).status_code == 404
