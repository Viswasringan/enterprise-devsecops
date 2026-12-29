from fastapi import FastAPI, HTTPException, Request, Response
from pydantic import BaseModel, Field
from prometheus_fastapi_instrumentator import Instrumentator

app = FastAPI(title="Enterprise DevSecOps API", version="1.0.0")

# Expose /metrics for Prometheus
Instrumentator().instrument(app).expose(app, endpoint="/metrics")


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response: Response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    response.headers["Content-Security-Policy"] = "default-src 'self'"
    response.headers["Cache-Control"] = "no-store"
    return response


class Item(BaseModel):
    name: str = Field(..., min_length=2, max_length=64, pattern="^[a-zA-Z0-9 _-]+$")
    price: float = Field(..., gt=0, le=100000)


DB: dict[int, Item] = {
    1: Item(name="Hardware Security Module", price=499.99),
}


@app.get("/health/live")
def liveness():
    return {"status": "alive"}


@app.get("/health/ready")
def readiness():
    return {"status": "ready"}


@app.get("/api/v1/items")
def list_items():
    return {"items": [{"id": k, **v.model_dump()} for k, v in DB.items()]}


@app.post("/api/v1/items", status_code=201)
def create_item(item: Item):
    new_id = max(DB.keys(), default=0) + 1
    DB[new_id] = item
    return {"id": new_id, **item.model_dump()}


@app.get("/api/v1/items/{item_id}")
def get_item(item_id: int):
    if item_id not in DB:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"id": item_id, **DB[item_id].model_dump()}
