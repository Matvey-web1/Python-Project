import os
from pathlib import Path

from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi_offline import FastAPIOffline
from sqlalchemy import text

from .auth import router as auth
from .catalog import router as catalog
from .db import cache, engine
from .orders import router as orders

app = FastAPIOffline(
    title="BESSPREDEL",
    version="1.0.0",
    description="Учебный магазин одежды и аксессуаров. Заказы оформляются без списания денег.",
)
origins = [
    s.strip()
    for s in os.getenv(
        "CORS_ORIGINS", "http://localhost:8000,http://localhost:5173"
    ).split(",")
]
if "*" in origins:
    raise RuntimeError("Укажите конкретные адреса CORS")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH"],
    allow_headers=["Authorization", "Content-Type"],
)
for module in (auth, catalog, orders):
    app.include_router(module.router)


@app.get("/health", tags=["Сервис"], summary="Проверить API, PostgreSQL и Redis")
def health():
    with engine.connect() as conn:
        conn.execute(text("SELECT 1 FROM products LIMIT 1"))
    cache.ping()
    return {"status": "ok"}


dist = Path(__file__).resolve().parents[1] / "frontend" / "dist"
if dist.is_dir():
    app.mount("/", StaticFiles(directory=dist, html=True), name="shop")
