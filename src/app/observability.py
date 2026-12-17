"""Структуровані події й лічильники одного процесу трекера."""

import json
import logging
import sys
from collections import Counter, deque
from datetime import UTC, datetime
from math import ceil
from threading import Lock
from time import perf_counter
from uuid import uuid4

from fastapi import Request, Response
from starlette.middleware.base import RequestResponseEndpoint


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        return json.dumps(
            {
                "ts": datetime.fromtimestamp(record.created, UTC).isoformat(),
                "level": record.levelname.lower(),
                "event": record.getMessage(),
                **record.fields,
            },
            ensure_ascii=False,
        )


logger = logging.getLogger("app.events")
logger.setLevel(logging.INFO)
logger.propagate = False
handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(JsonFormatter())
logger.handlers = [handler]


def log_event(event: str, *, level: int = logging.INFO, **fields: object) -> None:
    logger.log(level, event, extra={"fields": fields})


class Metrics:
    def __init__(self) -> None:
        self._codes: Counter[int] = Counter()
        self._durations: deque[float] = deque(maxlen=10_000)
        self._lock = Lock()

    def record(self, status: int, duration_ms: float) -> None:
        with self._lock:
            self._codes[status] += 1
            self._durations.append(duration_ms)

    def snapshot(self) -> dict:
        with self._lock:
            codes = self._codes.copy()
            durations = list(self._durations)
        durations.sort()
        return {
            "requests_total": codes.total(),
            "errors_total": sum(n for code, n in codes.items() if code >= 500),
            "status_codes": dict(codes),
            "duration_ms_p95": durations[ceil(0.95 * len(durations)) - 1] if durations else 0,
        }


metrics = Metrics()


async def observe_request(request: Request, call_next: RequestResponseEndpoint) -> Response:
    request.state.request_id = uuid4().hex
    started = perf_counter()
    status = 500
    details = {}
    try:
        response = await call_next(request)
        status = response.status_code
        response.headers["X-Request-ID"] = request.state.request_id
        if status == 404 and "item_id" in request.path_params:
            details["reason"] = "item_not_found"
        elif hasattr(request.state, "validation_error"):
            details["reason"] = request.state.validation_error
        return response
    except Exception as exc:
        status = 500
        details["exception"] = type(exc).__name__
        raise
    finally:
        duration = round((perf_counter() - started) * 1000, 3)
        metrics.record(status, duration)
        level = (
            logging.ERROR if status >= 500 else logging.WARNING if status >= 400 else logging.INFO
        )
        log_event(
            "request",
            level=level,
            request_id=request.state.request_id,
            method=request.method,
            path=request.url.path,
            status=status,
            duration_ms=duration,
            **details,
        )
