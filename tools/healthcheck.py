"""Перевірити HTTP 200 на /health за базовою адресою сервісу."""

import argparse
import sys
from http.client import HTTPException
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, build_opener


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", help="Наприклад, http://127.0.0.1:8000")
    base = parser.parse_args().url.rstrip("/")
    try:
        parts = urlsplit(base)
        if parts.scheme not in {"http", "https"} or not parts.hostname:
            parser.error("Потрібна адреса HTTP або HTTPS")
        url = parts._replace(path=parts.path + "/health", query="", fragment="").geturl()
        with build_opener(NoRedirect).open(url, timeout=3) as response:
            status = response.status
    except HTTPError as exc:
        status = exc.code
        exc.close()
    except (OSError, ValueError, HTTPException) as exc:
        print(f"/health недоступний ({type(exc).__name__})", file=sys.stderr)
        return 1

    print(f"/health HTTP {status}")
    return 0 if status == 200 else 1


if __name__ == "__main__":
    sys.exit(main())
