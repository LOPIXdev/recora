"""Minimal HTTP entry point; uploads and processing are intentionally deferred."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import Settings, load_settings
from app.diagnostics import data_status, system_status


def create_app(settings: Settings | None = None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(application: FastAPI):
        application.state.settings = settings if settings is not None else load_settings()
        # Keep diagnostics reachable even when data permissions need attention.
        data_status(application.state.settings.data_root)
        yield

    application = FastAPI(title="Recora", lifespan=lifespan)

    @application.get("/health")
    def health():
        return {"status": "ok", "app": "recora"}

    @application.get("/api/system/status")
    def status():
        return system_status(application.state.settings)

    return application


app = create_app()
