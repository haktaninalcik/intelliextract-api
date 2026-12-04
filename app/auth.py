"""Authenticate and bound document requests before FastAPI parses their body."""

from hashlib import sha256
from hmac import compare_digest
from time import time

from fastapi import Request
from fastapi.routing import APIRoute
from fastapi.security import APIKeyHeader
from limits import RateLimitItemPerHour
from limits.storage import MemoryStorage
from limits.strategies import FixedWindowRateLimiter

from app.config import settings
from app.middleware import APIError

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)
limiter = FixedWindowRateLimiter(MemoryStorage())
MULTIPART_OVERHEAD = 64 * 1024
MAX_JSON_BYTES = 2 * 1024 * 1024


def authenticate(request: Request) -> str:
    keys = settings.api_keys_list
    if not keys:
        raise APIError(503, "AUTH_UNAVAILABLE", "Document endpoints need configured API keys.")
    presented = request.headers.get("X-API-Key")
    if presented:
        digest = sha256(presented.encode("utf-8")).digest()
        matches = [compare_digest(digest, sha256(key.encode("utf-8")).digest()) for key in keys]
        if any(matches):
            return digest.hex()
    raise APIError(401, "UNAUTHORIZED", "Provide a valid X-API-Key header.", {"WWW-Authenticate": "ApiKey"})


class DocumentRoute(APIRoute):
    def get_route_handler(self):
        handle = super().get_route_handler()

        async def guarded(request: Request):
            key = authenticate(request)
            limit = RateLimitItemPerHour(settings.rate_limit_authenticated)
            if not limiter.hit(limit, key):
                reset, _ = limiter.get_window_stats(limit, key)
                raise APIError(
                    429,
                    "RATE_LIMIT_EXCEEDED",
                    "Too many requests.",
                    {"Retry-After": str(max(1, int(reset - time()) + 1))},
                )

            is_multipart = request.headers.get("content-type", "").lower().startswith("multipart/form-data")
            maximum = settings.max_file_size_bytes + MULTIPART_OVERHEAD if is_multipart else MAX_JSON_BYTES
            length = request.headers.get("content-length")
            if length is not None:
                if not length.isascii() or not length.isdecimal():
                    raise APIError(400, "INVALID_INPUT", "Invalid Content-Length header.")
                if len(length) > 20 or int(length) > maximum:
                    raise APIError(413, "PAYLOAD_TOO_LARGE", "The request body is too large.")

            received = 0

            async def bounded_receive():
                nonlocal received
                message = await request.receive()
                received += len(message.get("body", b""))
                if received > maximum:
                    raise APIError(413, "PAYLOAD_TOO_LARGE", "The request body is too large.")
                return message

            return await handle(Request(request.scope, bounded_receive))

        return guarded
