import csv
import io
from datetime import datetime

from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_summary_counts_statuses():
    storage.clear()
    client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий"})

    assert client.get("/reports/summary").json()["new"] == 2


def test_export_contains_every_item(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    storage.clear()
    items = []
    for title, status in [('Квитки, "Київ"', "done"), ("Обід\nна двох", "new")]:
        created = client.post("/items", json={"title": title, "status": status})
        assert created.status_code == 201
        items.append(created.json())

    response = client.get("/reports/export.csv")
    assert response.status_code == 200
    assert response.headers["content-type"].split(";")[0] == "text/csv"
    reader = csv.DictReader(io.StringIO(response.text, newline=""))
    assert reader.fieldnames == ["id", "title", "status", "created_at"]
    rows = list(reader)
    assert len(rows) == len(items)
    for row, item in zip(rows, items, strict=True):
        assert row["id"] == str(item["id"])
        assert row["title"] == item["title"]
        assert row["status"] == item["status"]
        assert datetime.fromisoformat(row["created_at"]) == datetime.fromisoformat(
            item["created_at"]
        )


def test_filename_cannot_write_files(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    storage.clear()
    response = client.get("/reports/export.csv", params={"filename": "custom.csv"})
    assert response.status_code == 200
    assert not list(tmp_path.iterdir())
    assert response.headers["content-disposition"] == 'attachment; filename="items.csv"'
    assert response.text.splitlines() == ["id,title,status,created_at"]
