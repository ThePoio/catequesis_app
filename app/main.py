import os

from fastapi import FastAPI

app = FastAPI(title="Catequesis Parroquial API")


@app.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/", tags=["root"])
def read_root() -> dict[str, str]:
    return {
        "message": "Bienvenido a la API de Catequesis Parroquial",
        "environment": os.getenv("APP_ENV", "development"),
    }
