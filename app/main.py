"""Application factory and startup/shutdown lifecycle."""

import uvicorn
from fastapi import FastAPI

from app.core.context import AppContext
from app.routers import health


def create_app() -> FastAPI:
    context = AppContext()
    app = FastAPI(
        title="WBL301 Assessor Helper",
        debug=context.debug,
    )
    app.state.context = context
    app.include_router(health.router)
    return app


if __name__ == "__main__":
    uvicorn.run("app.main:create_app", factory=True, reload=True)
