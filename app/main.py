"""Main FastAPI application entry point."""
from fastapi import FastAPI
from app.config import settings
from app.middleware import setup_cors, setup_error_handlers, add_process_time_header, limiter
from app.routers import health, extract, analyze
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded


# Create FastAPI app
app = FastAPI(
    title="IntelliExtract API",
    description="""
    ## AI-Powered Document Intelligence API
    
    Extract structured data from PDFs, invoices, contracts, and resumes using advanced AI.
    
    ### Features
    
    * 📄 **PDF Text Extraction** - Extract text from PDF documents
    * 🖼️ **OCR Support** - Extract text from images
    * 🧾 **Invoice Analysis** - Structured invoice data extraction
    * 📝 **Contract Analysis** - Key contract terms extraction
    * 👤 **Resume Parsing** - Structured resume data extraction
    * 🎯 **Custom Schemas** - Define your own extraction schemas
    * 🔐 **API Key Authentication** - Secure access control
    * ⚡ **Rate Limiting** - Fair usage policies
    
    ### Authentication
    
    Include your API key in the `X-API-Key` header:
    
    ```
    X-API-Key: your-api-key-here
    ```
    
    Unauthenticated requests are allowed with reduced rate limits (10 req/hr vs 100 req/hr for authenticated).
    
    ### Rate Limits
    
    * **Authenticated**: 100 requests/hour
    * **Unauthenticated**: 10 requests/hour
    
    ### Support
    
    For issues, questions, or feature requests, please visit our GitHub repository.
    """,
    version=settings.app_version,
    docs_url="/docs",
    redoc_url="/redoc",
    contact={
        "name": "IntelliExtract Team",
        "url": "https://github.com/yourusername/intelliextract",
    },
    license_info={
        "name": "MIT License",
        "url": "https://opensource.org/licenses/MIT",
    },
    openapi_tags=[
        {
            "name": "System",
            "description": "Health checks and API information"
        },
        {
            "name": "Extract",
            "description": "Document text extraction endpoints"
        },
        {
            "name": "Analyze",
            "description": "AI-powered document analysis endpoints"
        }
    ]
)

# Setup middleware
setup_cors(app)
setup_error_handlers(app)
app.middleware("http")(add_process_time_header)

# Setup rate limiting
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Include routers
app.include_router(health.router)
app.include_router(extract.router)
app.include_router(analyze.router)


@app.get("/", tags=["System"])
async def root():
    """
    Root endpoint - redirects to API documentation.
    """
    return {
        "message": "Welcome to IntelliExtract API",
        "version": settings.app_version,
        "documentation": "/docs",
        "info": "/api/v1/info"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )
