import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_patch_only_changes_requested_fields():
    storage.clear()
    created = client.post("/items", json={"title": "Піца", "status": "in_progress"}).json()
    url = f"/items/{created['id']}"

    for change in ({"description": "350 грн"}, {"title": "Вечеря"}, {"status": "done"}):
        result = client.patch(url, json=change)
        created.update(change)
        assert result.status_code == 200
        assert result.json() == created
        assert client.get(url).json() == created


@pytest.mark.parametrize("change", [{"title": ""}, {"status": "other"}, {"description": None}])
def test_invalid_patch_preserves_existing_item(change):
    storage.clear()
    item = client.post("/items", json={"title": "Квитки"}).json()
    url = f"/items/{item['id']}"

    assert client.patch(url, json=change).status_code == 422
    assert client.get(url).json() == item


def test_patch_missing_item():
    storage.clear()
    assert client.patch("/items/42", json={"status": "done"}).status_code == 404
