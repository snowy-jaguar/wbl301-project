"""Application factory and startup/shutdown lifecycle."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from app.core.context import AppContext
from app.core.logging_config import setup_logging
from app.routers import extraction, health, inspection, pages

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    context = app.state.context
    listener = setup_logging(context.log_level, context.log_dir)
    logger.info("Starting in %s mode", context.environment)
    yield
    logger.info("Shutting down")
    listener.stop()


def create_app() -> FastAPI:
    context = AppContext()
    app = FastAPI(
        title="WBL301 Assessor Helper",
        debug=context.debug,
        lifespan=lifespan,
    )
    app.state.context = context
    app.include_router(health.router)
    app.include_router(pages.router)
    app.include_router(extraction.router)
    if context.environment == "development":
        # Developer tooling for studying PDF layouts, not an assessor feature
        app.include_router(inspection.router)
    return app


if __name__ == "__main__":
    uvicorn.run("app.main:create_app", factory=True, reload=True)
