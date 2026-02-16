# IntelliExtract API - Project Summary

## 📋 Overview

**IntelliExtract** is a production-grade REST API built with FastAPI that provides AI-powered document intelligence. It extracts structured data from various document types including PDFs, invoices, contracts, and resumes using OpenAI's GPT-4o-mini.

## ✅ Completed Features

### Core Functionality
- ✅ **PDF Text Extraction** - Extract text from PDF files using PyPDF2
- ✅ **Image OCR Support** - Extract text from images using Tesseract OCR
- ✅ **Invoice Analysis** - Extract structured invoice data (line items, totals, vendor/client info)
- ✅ **Contract Analysis** - Extract contract terms, parties, dates, and obligations
- ✅ **Resume Parsing** - Parse resumes into structured JSON (experience, education, skills)
- ✅ **Custom Schema Extraction** - User-defined extraction schemas for any document type

### API Endpoints
- ✅ `GET /api/v1/health` - Health check with uptime
- ✅ `GET /api/v1/info` - API information and available endpoints
- ✅ `POST /api/v1/extract/pdf` - Extract text from PDF files
- ✅ `POST /api/v1/extract/text` - Process raw text input
- ✅ `POST /api/v1/extract/image` - OCR text extraction from images
- ✅ `POST /api/v1/analyze/invoice` - Invoice data extraction (PDF or text)
- ✅ `POST /api/v1/analyze/invoice-text` - Invoice analysis from text
- ✅ `POST /api/v1/analyze/contract` - Contract analysis
- ✅ `POST /api/v1/analyze/resume` - Resume parsing
- ✅ `POST /api/v1/analyze/custom` - Custom schema extraction

### Security & Performance
- ✅ **API Key Authentication** - X-API-Key header-based authentication
- ✅ **Rate Limiting** - 10 req/hr unauthenticated, 100 req/hr authenticated
- ✅ **CORS Support** - Configurable cross-origin requests
- ✅ **File Validation** - File type and size validation (max 10MB)
- ✅ **Error Handling** - Consistent error responses with proper status codes
- ✅ **Process Time Tracking** - Response headers include processing time

### Documentation
- ✅ **Auto-generated Swagger UI** - Interactive API docs at `/docs`
- ✅ **ReDoc Documentation** - Alternative docs at `/redoc`
- ✅ **Comprehensive README** - Full documentation with curl examples
- ✅ **Quick Start Guide** - Step-by-step setup instructions
- ✅ **Sample Files** - Test documents for invoice, contract, and resume

### DevOps & Deployment
- ✅ **Docker Support** - Dockerfile with Tesseract OCR
- ✅ **Docker Compose** - One-command deployment
- ✅ **Health Checks** - Built-in health check endpoints
- ✅ **Environment Configuration** - .env-based configuration
- ✅ **Automated Tests** - pytest test suite with mocking

## 📁 Project Structure

```
intelliextract/
├── app/
│   ├── main.py                     # FastAPI application entry point
│   ├── config.py                   # Settings and environment variables
│   ├── auth.py                     # API key authentication
│   ├── middleware.py               # CORS, rate limiting, error handling
│   ├── routers/
│   │   ├── health.py              # Health and info endpoints
│   │   ├── extract.py             # Document extraction endpoints
│   │   └── analyze.py             # AI analysis endpoints
│   ├── services/
│   │   ├── pdf_service.py         # PDF text extraction with PyPDF2
│   │   ├── ocr_service.py         # Image OCR with Tesseract
│   │   ├── ai_service.py          # OpenAI integration
│   │   └── extraction_schemas.py  # Predefined extraction prompts
│   └── models/
│       ├── requests.py            # Pydantic request models
│       └── responses.py           # Pydantic response models
├── tests/
│   ├── test_extract.py            # Extraction endpoint tests
│   └── test_analyze.py            # Analysis endpoint tests
├── sample_files/
│   ├── sample_invoice.txt         # Sample invoice document
│   ├── sample_contract.txt        # Sample service agreement
│   └── sample_resume.txt          # Sample resume/CV
├── .env.example                    # Environment variable template
├── requirements.txt                # Python dependencies
├── Dockerfile                      # Docker image configuration
├── docker-compose.yml              # Docker Compose setup
├── pytest.ini                      # pytest configuration
├── LICENSE                         # MIT License
├── README.md                       # Main documentation
├── QUICKSTART.md                   # Quick start guide
└── run.sh                          # Launcher script
```

## 🛠️ Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Framework** | FastAPI 0.109+ | High-performance async web framework |
| **AI Engine** | OpenAI GPT-4o-mini | AI-powered text analysis |
| **PDF Parser** | PyPDF2 3.0+ | PDF text extraction |
| **OCR Engine** | Tesseract + pytesseract | Image text extraction |
| **Data Validation** | Pydantic 2.5+ | Request/response validation |
| **Rate Limiting** | SlowAPI 0.1+ | API rate limiting |
| **Server** | Uvicorn | ASGI server |
| **Testing** | pytest + httpx | Unit and integration tests |
| **Containerization** | Docker + Docker Compose | Deployment |

## 🚀 Getting Started

### Quick Start (3 Steps)

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment:**
   ```bash
   cp .env.example .env
   # Edit .env and add your OPENAI_API_KEY
   ```

3. **Run the server:**
   ```bash
   uvicorn app.main:app --reload
   # Or use: ./run.sh
   ```

### Docker Deployment

```bash
docker-compose up --build
```

API will be available at: **http://localhost:8000**

## 📊 API Response Examples

### Invoice Analysis Response
```json
{
  "success": true,
  "data": {
    "document_type": "invoice",
    "extracted_data": {
      "invoice_number": "INV-2026-0042",
      "date": "2026-02-15",
      "total": 9180.00,
      "vendor": {"name": "Acme Corp"},
      "client": {"name": "NovaTech Solutions"},
      "line_items": [...]
    },
    "confidence": 0.92,
    "warnings": []
  },
  "processing_time_ms": 1250.34
}
```

### Error Response
```json
{
  "error": {
    "code": "EXTRACTION_FAILED",
    "message": "Failed to extract text from PDF",
    "details": null
  },
  "status": 422,
  "timestamp": "2026-02-16T10:00:00Z"
}
```

## 🧪 Testing

### Run Tests
```bash
pytest                          # Run all tests
pytest -v                       # Verbose output
pytest --cov=app               # With coverage
```

### Manual Testing
```bash
# Health check
curl http://localhost:8000/api/v1/health

# Text extraction
curl -X POST http://localhost:8000/api/v1/extract/text \
  -H "Content-Type: application/json" \
  -d '{"text": "Test document"}'

# Invoice analysis
curl -X POST http://localhost:8000/api/v1/analyze/invoice-text \
  -H "X-API-Key: demo-key-1" \
  -H "Content-Type: application/json" \
  -d '{"text": "INVOICE\nNumber: INV-001\nTotal: $500"}'
```

## 🔐 Security Features

1. **API Key Authentication** - Protect endpoints with X-API-Key header
2. **Rate Limiting** - Prevent abuse with request limits
3. **File Validation** - Validate file types and sizes
4. **Error Sanitization** - No sensitive data in error responses
5. **CORS Configuration** - Controlled cross-origin access
6. **Environment Variables** - Secure credential management

## 📝 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key (required) | - |
| `API_KEYS` | Valid API keys (comma-separated) | demo-key-1,demo-key-2 |
| `RATE_LIMIT_AUTHENTICATED` | Rate limit for auth requests | 100 |
| `RATE_LIMIT_UNAUTHENTICATED` | Rate limit for unauth requests | 10 |
| `MAX_FILE_SIZE_MB` | Max upload size in MB | 10 |
| `CORS_ORIGINS` | Allowed CORS origins | localhost:3000,localhost:8000 |

## 🎯 Use Cases

1. **Invoice Processing** - Automate invoice data entry
2. **Contract Management** - Extract key terms from legal documents
3. **Resume Screening** - Parse and structure candidate resumes
4. **Document Digitization** - Convert paper documents to structured data
5. **Data Extraction** - Custom extraction for any document type

## 📚 Documentation Links

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
- **Main README:** [README.md](README.md)
- **Quick Start:** [QUICKSTART.md](QUICKSTART.md)
- **API Info Endpoint:** http://localhost:8000/api/v1/info

## 🐛 Known Limitations

1. **OCR Dependency** - Image extraction requires Tesseract OCR installation
2. **Text Truncation** - Long documents truncated to 4000 chars for AI processing
3. **OpenAI Dependency** - Requires active OpenAI API key with credits
4. **Single Language** - OCR optimized for English (configurable)

## 🔄 Future Enhancements (Optional)

- [ ] Database integration for storing extraction history
- [ ] Webhook support for async processing
- [ ] Batch processing endpoints
- [ ] Multiple AI model support (Claude, Gemini)
- [ ] PDF generation from structured data
- [ ] Multi-language OCR support
- [ ] Advanced analytics and reporting

## 📦 Deployment Checklist

- ✅ Set OPENAI_API_KEY in production environment
- ✅ Generate secure API keys (replace demo keys)
- ✅ Configure CORS for production domains
- ✅ Set DEBUG=False in production
- ✅ Use process manager (PM2, systemd, etc.)
- ✅ Set up reverse proxy (Nginx, Traefik)
- ✅ Enable HTTPS/TLS
- ✅ Monitor logs and errors
- ✅ Set up health check monitoring
- ✅ Configure backup and recovery

## 🤝 Contributing

Contributions welcome! See main README.md for guidelines.

## 📄 License

MIT License - See [LICENSE](LICENSE) file

---

**Built with ❤️ using Python, FastAPI, and OpenAI**

**Version:** 1.0.0  
**Last Updated:** February 2026  
**Status:** Production Ready ✅
