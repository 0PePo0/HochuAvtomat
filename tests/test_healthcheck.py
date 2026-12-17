import subprocess
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from threading import Thread

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "tools" / "healthcheck.py"


@pytest.mark.parametrize(("status", "expected"), [(200, 0), (204, 1), (302, 1), (503, 1)])
def test_healthcheck(status, expected):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path != "/health":
                self.send_error(404)
                return
            self.send_response(status)
            if status == 302:
                self.send_header("Location", "/login")
            self.end_headers()

    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        url = f"http://127.0.0.1:{server.server_port}/"
        thread = Thread(target=server.serve_forever, args=(0.02,), daemon=True)
        thread.start()
        try:
            result = subprocess.run(
                [sys.executable, SCRIPT, url], timeout=8, capture_output=True, text=True
            )
        finally:
            server.shutdown()
            thread.join()
    assert result.returncode == expected
    assert f"HTTP {status}" in result.stdout
