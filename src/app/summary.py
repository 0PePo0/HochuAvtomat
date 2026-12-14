"""Текстове зведення для скрипта розсилки."""

import os
import secrets

from fastapi import APIRouter, Header, HTTPException
from fastapi.responses import PlainTextResponse
from jinja2 import Template

from app.storage import storage

TEMPLATE = Template(
    "Записів: {{ items | length }}\n"
    "{% for item in items %}"
    "#{{ item.id }} [{{ item.status.value }}] {{ item.title }}\n"
    "{% endfor %}"
)

router = APIRouter()


def internal_key() -> str:
    return os.getenv("INTERNAL_API_KEY", "").strip()


@router.get("/summary", response_class=PlainTextResponse)
def summary(x_internal_key: str = Header(default="")) -> str:
    """Зведення доступне тільки з налаштованим ключем розсилки."""
    expected = internal_key()
    if not expected:
        raise HTTPException(status_code=503, detail="Зведення не налаштоване")
    if not secrets.compare_digest(x_internal_key.encode(), expected.encode()):
        raise HTTPException(status_code=401, detail="Потрібен внутрішній ключ")
    return TEMPLATE.render(items=storage.list_all())
