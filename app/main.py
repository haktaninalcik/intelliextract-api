"""FastAPI application entry point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import settings
from app.middleware import setup_middleware
from app.routers import analyze, extract, health
from app.services.ai_service import create_ai_service


@asynccontextmanager
async def lifespan(app: FastAPI):
    service = create_ai_service(settings)
    app.state.ai_service = service
    try:
        yield
    finally:
        if service is not None:
            await service.close()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "Extract text from PDFs and images, or analyze documents with OpenAI or Claude. "
        "Document endpoints require an X-API-Key header."
    ),
    contact={"url": "https://github.com/haktaninalcik/intelliextract-api"},
    license_info={"name": "MIT", "identifier": "MIT"},
    form_limits={"max_files": 1, "max_fields": 0},
    lifespan=lifespan,
)

setup_middleware(app)
app.include_router(health.router)
app.include_router(extract.router)
app.include_router(analyze.router)


@app.get("/", tags=["System"])
async def root():
    return {
        "message": "Welcome to IntelliExtract API",
        "version": settings.app_version,
        "documentation": "/docs",
        "info": "/api/v1/info",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=settings.debug, access_log=False)
