from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import settings
from app.db.init_db import init_db
from app.api.routes import auth, users, receipts

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(
    title=settings.APP_NAME,
    description="API de traitement intelligent de ticket.",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(
    auth.router,
    prefix=settings.API_PREFIX,
)

app.include_router(
    users.router,
    prefix=settings.API_PREFIX,
)

app.include_router(
    receipts.router,
    prefix=settings.API_PREFIX,
)

@app.get("/health", tags=["Santé"])
def health():
    return {"status": "ok"}


