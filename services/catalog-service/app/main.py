import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import get_settings
from app.db import Base, engine
from app.routers import categories, health, products

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):  # noqa: ARG001
    settings = get_settings()
    logging.basicConfig(level=settings.log_level)
    if settings.auto_create_schema:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Database schema is up to date")
    yield
    await engine.dispose()


app = FastAPI(
    title="Marketplace · Catalog Service",
    version="0.1.0",
    description=(
        "CRUD over products and categories. "
        "Demo service for the Marketplace SOA assignment."
    ),
    lifespan=lifespan,
)

app.include_router(health.router)
app.include_router(categories.router)
app.include_router(products.router)
