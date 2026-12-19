"""Перевірка переходу між вікнами без очікування в реальному часі."""

from types import SimpleNamespace

from fastapi.testclient import TestClient

from app import archive, storage
from app.main import app


def test_rotation_starts_a_new_sample_even_on_third_call(monkeypatch):
    now = 0
    monkeypatch.setattr(archive, "time", SimpleNamespace(monotonic=lambda: now))
    window = archive.RecentWindow()
    assert window.observe(100) is None
    now = archive.WINDOW_SECONDS - 1
    assert window.observe(200) is None

    for boundary in (archive.WINDOW_SECONDS, 2 * archive.WINDOW_SECONDS):
        now = boundary
        assert window.observe(0) is None
        assert window.observe(2) is None
        assert window.observe(5) == 2.33
        assert window.observe(1) is None
        assert window.observe(1) is None
        assert window.observe(3) == 2.0


def test_list_remains_available_after_rotation(monkeypatch):
    window = archive.RecentWindow()
    window._started -= archive.WINDOW_SECONDS
    monkeypatch.setattr(storage, "window", window)
    client = TestClient(app, raise_server_exceptions=False)
    assert [client.get("/items").status_code for _ in range(9)] == [200] * 9
