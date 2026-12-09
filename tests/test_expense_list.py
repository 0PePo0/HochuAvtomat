from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_closed_expenses_can_be_sorted_in_both_directions():
    storage.clear()
    for title, status in (("Піца", "done"), ("Таксі", "new"), ("Квитки", "done")):
        assert client.post("/items", json={"title": title, "status": status}).status_code == 201

    for sort, expected in (("created_at", ["Піца", "Квитки"]), ("-created_at", ["Квитки", "Піца"])):
        result = client.get("/items", params={"status": "done", "sort": sort})
        assert result.status_code == 200
        assert [item["title"] for item in result.json()] == expected
