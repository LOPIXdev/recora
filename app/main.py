"""Local HTTP entry point; audio and image processing remain deferred."""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.config import Settings, load_settings
from app.diagnostics import data_status, system_status
from app.storage import UploadError, read_session
from app.uploads import receive_lecture


def create_app(settings: Settings | None = None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(application: FastAPI):
        application.state.settings = settings if settings is not None else load_settings()
        # Keep diagnostics reachable even when data permissions need attention.
        data_status(application.state.settings.data_root)
        yield

    application = FastAPI(title="Recora", lifespan=lifespan)
    static_root = Path(__file__).resolve().parent / "static"
    application.mount("/static", StaticFiles(directory=static_root), name="static")

    @application.get("/", include_in_schema=False)
    def home():
        return FileResponse(static_root / "index.html", headers={"Cache-Control": "no-cache"})

    @application.exception_handler(UploadError)
    async def upload_error(request: Request, exc: UploadError):
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})

    @application.get("/health")
    def health():
        return {"status": "ok", "app": "recora"}

    @application.get("/api/system/status")
    def status():
        return system_status(application.state.settings)

    @application.post("/api/lectures", status_code=201, openapi_extra={
        "requestBody": {
            "required": True,
            "content": {"multipart/form-data": {"schema": {
                "type": "object", "required": ["course_name", "lecture_date", "audio"],
                "properties": {
                    "course_name": {"type": "string", "minLength": 1, "maxLength": 200},
                    "lecture_date": {"type": "string", "format": "date"},
                    "audio": {"type": "string", "format": "binary"},
                    "images": {"type": "array", "items": {"type": "string", "format": "binary"}},
                },
            }}},
        },
    })
    async def upload_lecture(request: Request):
        return await receive_lecture(request, application.state.settings)

    @application.get("/api/lectures/{lecture_id}")
    def lecture(lecture_id: str):
        return read_session(application.state.settings, lecture_id)

    return application


app = create_app()
