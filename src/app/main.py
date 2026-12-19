"""HTTP API трекера спільних витрат."""

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import PlainTextResponse

from app import __version__
from app.config import settings
from app.models import Item, ItemCreate, ItemStatus, ItemUpdate
from app.observability import log_event, metrics, observe_request
from app.reports import router as reports_router
from app.storage import storage
from app.summary import router as summary_router

app = FastAPI(title=settings.app_name, version=__version__, lifespan=settings.lifespan)

app.middleware("http")(observe_request)
app.include_router(reports_router)
app.include_router(summary_router)


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError) -> Response:
    # У журнал передаємо тільки код помилки, без вмісту запиту.
    if errors := exc.errors():
        request.state.validation_error = errors[0]["type"]
    return await request_validation_exception_handler(request, exc)


@app.exception_handler(Exception)
async def server_error(request: Request, exc: Exception) -> Response:
    # Після raise у middleware відповідь 500 створює зовнішній обробник Starlette.
    return PlainTextResponse(
        "Internal Server Error",
        status_code=500,
        headers={"X-Request-ID": request.state.request_id},
    )


@app.get("/metrics")
def get_metrics() -> dict:
    return metrics.snapshot()


@app.get("/health")
def health() -> dict[str, str]:
    """Проста перевірка живості. Потрібна пайплайну і моніторингу."""
    return {"status": "ok", "version": __version__}


@app.get("/items", response_model=list[Item])
def list_items(
    status: ItemStatus | None = None, sort: str = "created_at", q: str = ""
) -> list[Item]:
    if sort not in ("created_at", "-created_at"):
        raise HTTPException(status_code=422, detail="Сортувати можна лише за created_at")

    items = storage.list_all()
    if status is not None:
        items = [item for item in items if item.status == status]
    if q:
        query = q.casefold()
        items = [item for item in items if query in item.title.casefold()]
    return sorted(items, key=lambda item: item.created_at, reverse=sort == "-created_at")


@app.post("/items", response_model=Item, status_code=201)
def create_item(payload: ItemCreate, request: Request) -> Item:
    item = storage.add(payload)
    log_event("item.created", request_id=request.state.request_id, item_id=item.id)
    return item


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int) -> Item:
    item = storage.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.patch("/items/{item_id}", response_model=Item)
def update_item(item_id: int, changes: ItemUpdate) -> Item:
    item = storage.update(item_id, changes)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int) -> Response:
    if not storage.delete(item_id):
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return Response(status_code=204)
