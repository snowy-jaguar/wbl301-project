"""Application factory and startup/shutdown lifecycle."""

import uvicorn
from fastapi import FastAPI


def create_app() -> FastAPI:
    return FastAPI(title="WBL301 Assessor Helper")


if __name__ == "__main__":
    uvicorn.run("app.main:create_app", factory=True, reload=True)
