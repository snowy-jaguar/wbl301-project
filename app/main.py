"""Application factory and startup/shutdown lifecycle."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from app.core.context import AppContext
from app.core.logging_config import configure_logging
from app.routers import extraction, health

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    context = app.state.context
    configure_logging(context.log_level)
    logger.info("Starting in %s mode", context.environment)
    yield
    logger.info("Shutting down")


def create_app() -> FastAPI:
    context = AppContext()
    app = FastAPI(
        title="WBL301 Assessor Helper",
        debug=context.debug,
        lifespan=lifespan,
    )
    app.state.context = context
    app.include_router(health.router)
    app.include_router(extraction.router)
    return app


if __name__ == "__main__":
    uvicorn.run("app.main:create_app", factory=True, reload=True)
