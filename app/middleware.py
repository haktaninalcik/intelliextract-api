"""Sanitized error responses and request timing."""

import logging
from http import HTTPStatus
from time import perf_counter

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from app.config import settings
from app.models.responses import ErrorDetail, ErrorResponse

logger = logging.getLogger(__name__)


class APIError(HTTPException):
    """An application error with a client-safe message."""

    def __init__(self, status: int, code: str, message: str, headers: dict | None = None):
        super().__init__(status, message, headers)
        self.code = code


def setup_middleware(app: FastAPI) -> None:
    from fastapi.middleware.cors import CORSMiddleware

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type", "X-API-Key"],
    )

    @app.exception_handler(HTTPException)
    async def http_error(request: Request, exc: HTTPException):
        if isinstance(exc, APIError):
            return error_response(exc.status_code, exc.code, exc.detail, exc.headers)
        status = HTTPStatus(exc.status_code)
        return error_response(status.value, status.name, status.phrase, exc.headers)

    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc: RequestValidationError):
        return error_response(422, "INVALID_INPUT", "The request failed validation.")

    @app.middleware("http")
    async def time_request(request: Request, call_next):
        start = perf_counter()
        try:
            response = await call_next(request)
        except Exception as exc:
            logger.error("Unhandled application error (%s)", type(exc).__name__)
            response = error_response(500, "INTERNAL_SERVER_ERROR", "An unexpected error occurred.")
        response.headers["X-Process-Time"] = f"{perf_counter() - start:.3f}"
        return response


def error_response(status: int, code: str, message: str, headers: dict | None = None):
    payload = ErrorResponse(status=status, error=ErrorDetail(code=code, message=message))
    return JSONResponse(payload.model_dump(mode="json"), status_code=status, headers=headers)
