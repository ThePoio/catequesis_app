import os

from fastapi import FastAPI

from app.db import init_db
from app.routers import admin, auth, catechist, coordinator, parent

app = FastAPI(title="Catequesis Parroquial API")


@app.on_event("startup")
def startup_event() -> None:
    init_db()


@app.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/", tags=["root"])
def read_root() -> dict[str, str]:
    return {
        "message": "Bienvenido a la API de Catequesis Parroquial",
        "environment": os.getenv("APP_ENV", "development"),
    }


app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(coordinator.router)
app.include_router(catechist.router)
app.include_router(parent.router)
