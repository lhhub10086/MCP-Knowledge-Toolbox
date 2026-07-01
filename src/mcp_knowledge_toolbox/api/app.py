from __future__ import annotations

try:
    from fastapi import FastAPI
except Exception:  # pragma: no cover
    FastAPI = None

from .routes import register_routes


def create_app():
    if FastAPI is None:
        raise RuntimeError("fastapi is not installed")
    app = FastAPI(title="MCP Knowledge Toolbox")
    register_routes(app)
    return app

