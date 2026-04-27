import logging
import time

from fastapi import Request
from fastapi.responses import JSONResponse
from app.main import app


logger = logging.getLogger(__name__)


class InvalidImageError(Exception):
    def __init__(self, reason: str = "Cannot decode image.") -> None:
        self.reason = reason
        super().__init__(reason)


@app.exception_handler(InvalidImageError)
async def invalid_image_handler(
    request: Request, exc: InvalidImageError
) -> JSONResponse:
    logger.warning("Invalid image upload on '%s': %s", request.url.path, exc.reason)
    return JSONResponse(status_code=422, content={"error": exc.reason})


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled error on '%s'.", request.url.path)
    return JSONResponse(status_code=500, content={"error": "Internal server error."})


@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    started_at = time.perf_counter()
    response = await call_next(request)
    ms = (time.perf_counter() - started_at) * 1000
    response.headers["X-Process-Time"] = f"{ms:.1f}ms"
    logger.info(
        "%s %s -> %s in %.1fms",
        request.method,
        request.url.path,
        response.status_code,
        ms,
    )
    return response
