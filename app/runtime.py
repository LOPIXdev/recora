"""Normal local process: configured binding, one worker, no debug autoreload."""

import logging

import uvicorn

from app.config import load_settings
from app.logging_setup import configure_logging, event
from app.main import create_app


def main():
    handlers = []
    try:
        settings = load_settings()
        handlers = configure_logging(settings)
        uvicorn.run(create_app(settings), host=settings.host, port=settings.port,
                    workers=1, reload=False, access_log=False, log_config=None,
                    proxy_headers=False)
    except (ValueError, OSError) as exc:
        # No configuration values or private paths in terminal output.
        event("critical_dependency_failure", level=logging.CRITICAL,
              dependency="runtime", error_type=type(exc).__name__)
        print("Recora could not start. Check config.local.json, storage and logs.")
        return 1
    finally:
        for handler in handlers:
            handler.flush()
            handler.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
