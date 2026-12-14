"""Межа опису однакова для створення та редагування витрати."""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_expenses():
    storage.clear()
    yield
    storage.clear()


def test_create_description_at_limit():
    description = "ї" * 1000
    response = client.post("/items", json={"title": "Вечеря", "description": description})
    assert response.status_code == 201
    assert response.json()["description"] == description


def test_create_rejects_long_description_without_adding_item():
    response = client.post("/items", json={"title": "Вечеря", "description": "ї" * 1001})
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "description"]
    assert client.get("/items").json() == []


def test_edit_description_at_limit():
    expense = client.post("/items", json={"title": "Обід"}).json()
    url = f"/items/{expense['id']}"
    description = "я" * 1000
    assert client.patch(url, json={"description": description}).status_code == 200
    assert client.get(url).json()["description"] == description


def test_edit_rejects_long_description_without_partial_changes():
    expense = client.post("/items", json={"title": "Обід", "description": "На трьох"}).json()
    url = f"/items/{expense['id']}"
    response = client.patch(url, json={"description": "я" * 1001, "status": "done"})
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "description"]
    assert client.get(url).json() == expense
