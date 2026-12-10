"""Application factory and startup/shutdown lifecycle."""

import uvicorn
from fastapi import FastAPI


def create_app() -> FastAPI:
    raise NotImplementedError


if __name__ == "__main__":
    uvicorn.run("app.main:create_app", factory=True, reload=True)
