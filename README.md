# IntelliExtract API 🚀

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://www.docker.com/)

**Production-grade REST API for AI-powered document intelligence.** Extract structured data from PDFs, contracts, invoices, and resumes using OpenAI.

---

## ✨ Features

- ✅ **PDF Text Extraction** - Extract text from PDF documents using PyPDF2
- ✅ **Image OCR** - Extract text from images using Tesseract OCR
- ✅ **Invoice Analysis** - Structured extraction of invoice data (line items, totals, dates)
- ✅ **Contract Analysis** - Extract key contract terms, parties, obligations, and dates
- ✅ **Resume Parsing** - Parse resumes into structured data (experience, education, skills)
- ✅ **Custom Schema Extraction** - Define your own extraction schema with custom fields
- ✅ **API Key Authentication** - Secure access control with flexible rate limiting
- ✅ **Rate Limiting** - Built-in rate limiting (10 req/hr unauthenticated, 100 req/hr authenticated)
- ✅ **Auto-generated API Docs** - Swagger UI and ReDoc documentation
- ✅ **Docker Support** - Ready for containerized deployment
- ✅ **Production Ready** - Error handling, logging, health checks

---

## 🛠️ Tech Stack

- **Python 3.11+** - Modern Python with async support
- **FastAPI** - High-performance async web framework
- **OpenAI GPT-4o-mini** - AI-powered document analysis
- **PyPDF2** - PDF text extraction
- **Pillow + Pytesseract** - OCR for images
- **Pydantic** - Data validation and serialization
- **SlowAPI** - Rate limiting middleware
- **Docker** - Containerized deployment
- **Uvicorn** - Lightning-fast ASGI server

---

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/intelliextract.git
cd intelliextract
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

Create a `.env` file from the example:

```bash
cp .env.example .env
```

Edit `.env` and add your OpenAI API key:

```env
OPENAI_API_KEY=sk-your-openai-api-key-here
API_KEYS=demo-key-1,demo-key-2,demo-key-3
```

### 4. Run the Server

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

**API Documentation:** `http://localhost:8000/docs`

---

## 🐳 Docker Deployment

### Build and Run with Docker Compose

```bash
docker-compose up --build
```

The API will be available at `http://localhost:8000`

### Build Docker Image

```bash
docker build -t intelliextract-api .
```

### Run Docker Container

```bash
docker run -d -p 8000:8000 --env-file .env intelliextract-api
```

---

## 📚 API Documentation

### Authentication

Include your API key in the `X-API-Key` header:

```bash
X-API-Key: your-api-key-here
```

**Rate Limits:**
- **Authenticated:** 100 requests/hour
- **Unauthenticated:** 10 requests/hour

---

### Endpoints Overview

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/health` | GET | Health check |
| `/api/v1/info` | GET | API information |
| `/api/v1/extract/pdf` | POST | Extract text from PDF |
| `/api/v1/extract/text` | POST | Process raw text |
| `/api/v1/extract/image` | POST | OCR text extraction |
| `/api/v1/analyze/invoice` | POST | Invoice analysis |
| `/api/v1/analyze/contract` | POST | Contract analysis |
| `/api/v1/analyze/resume` | POST | Resume parsing |
| `/api/v1/analyze/custom` | POST | Custom schema extraction |

---

## 📖 API Examples

### Health Check

```bash
curl http://localhost:8000/api/v1/health
```

**Response:**
```json
{
  "success": true,
  "data": {
    "status": "healthy",
    "version": "1.0.0",
    "uptime_seconds": 123.45
  },
  "processing_time_ms": 0.52
}
```

---

### Extract Text from PDF

```bash
curl -X POST "http://localhost:8000/api/v1/extract/pdf" \
  -H "X-API-Key: demo-key-1" \
  -F "file=@sample_files/sample_invoice.pdf"
```

**Response:**
```json
{
  "success": true,
  "data": {
    "text": "INVOICE\n\nInvoice Number: INV-2026-0042...",
    "metadata": {
      "file_size_bytes": 45678,
      "page_count": 2,
      "extraction_method": "PyPDF2",
      "processing_time_ms": 125.34
    }
  },
  "processing_time_ms": 125.34
}
```

---

### Analyze Invoice

```bash
curl -X POST "http://localhost:8000/api/v1/analyze/invoice-text" \
  -H "X-API-Key: demo-key-1" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "INVOICE\n\nInvoice Number: INV-2026-0042\nDate: February 15, 2026\nTotal: $9,180.00"
  }'
```

**Response:**
```json
{
  "success": true,
  "data": {
    "document_type": "invoice",
    "extracted_data": {
      "invoice_number": "INV-2026-0042",
      "date": "2026-02-15",
      "due_date": "2026-03-15",
      "vendor": {
        "name": "Acme Corp",
        "address": "123 Business Street, New York, NY 10001"
      },
      "client": {
        "name": "NovaTech Solutions",
        "address": "456 Innovation Avenue, Austin, TX 78701"
      },
      "line_items": [
        {
          "description": "Full-Stack Web Development",
          "quantity": 1,
          "unit_price": 5000.00,
          "total": 5000.00
        }
      ],
      "subtotal": 8500.00,
      "tax": 680.00,
      "total": 9180.00,
      "currency": "USD"
    },
    "confidence": 0.92,
    "warnings": []
  }
}
```

---

### Analyze Contract

```bash
curl -X POST "http://localhost:8000/api/v1/analyze/contract" \
  -H "X-API-Key: demo-key-1" \
  -H "Content-Type: application/json" \
  -d @sample_files/sample_contract.txt
```

**Response:**
```json
{
  "success": true,
  "data": {
    "document_type": "contract",
    "extracted_data": {
      "contract_type": "Service Agreement",
      "parties": [
        {"name": "Acme Corp", "role": "Service Provider"},
        {"name": "NovaTech Solutions", "role": "Client"}
      ],
      "effective_date": "2026-02-01",
      "termination_date": "2027-01-31",
      "key_terms": [
        "Monthly retainer of $5,000",
        "30-day termination notice required",
        "Intellectual property transfers to client upon payment"
      ],
      "payment_terms": "Net 15, monthly invoicing",
      "governing_law": "State of Delaware",
      "confidentiality": true,
      "non_compete": false
    },
    "confidence": 0.88
  }
}
```

---

### Analyze Resume

```bash
curl -X POST "http://localhost:8000/api/v1/analyze/resume" \
  -H "X-API-Key: demo-key-1" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "JOHN DOE\nSenior Software Engineer\nEmail: john@example.com..."
  }'
```

**Response:**
```json
{
  "success": true,
  "data": {
    "document_type": "resume",
    "extracted_data": {
      "name": "John Doe",
      "email": "john@example.com",
      "phone": "+1-555-0123",
      "location": "San Francisco, CA",
      "summary": "Senior software engineer with 8 years of experience...",
      "experience": [
        {
          "company": "Google",
          "title": "Senior Software Engineer",
          "start_date": "2020-01",
          "end_date": "present",
          "highlights": [
            "Led team of 5 engineers",
            "Reduced latency by 40%"
          ]
        }
      ],
      "education": [
        {
          "institution": "MIT",
          "degree": "B.S. Computer Science",
          "graduation_year": 2016
        }
      ],
      "skills": ["Python", "TypeScript", "AWS", "Docker"]
    },
    "confidence": 0.95
  }
}
```

---

### Custom Schema Extraction

```bash
curl -X POST "http://localhost:8000/api/v1/analyze/custom" \
  -H "X-API-Key: demo-key-1" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Acme Corporation reported annual revenue of $50 million with 200 employees.",
    "schema": {
      "fields": [
        {
          "name": "company_name",
          "type": "string",
          "description": "The company name",
          "required": true
        },
        {
          "name": "revenue",
          "type": "number",
          "description": "Annual revenue in USD",
          "required": false
        },
        {
          "name": "employees",
          "type": "number",
          "description": "Number of employees",
          "required": false
        }
      ]
    }
  }'
```

**Response:**
```json
{
  "success": true,
  "data": {
    "document_type": "custom",
    "extracted_data": {
      "company_name": "Acme Corporation",
      "revenue": 50000000,
      "employees": 200
    },
    "confidence": 0.90
  }
}
```

---

## 🏗️ Architecture

```
Client Request
     ↓
FastAPI Router
     ↓
Authentication & Rate Limiting
     ↓
┌────────────────┬─────────────────┐
│  PDF Parser    │  OCR Service    │
│  (PyPDF2)      │  (Tesseract)    │
└────────────────┴─────────────────┘
     ↓
Text Extraction
     ↓
AI Service (OpenAI GPT-4o-mini)
     ↓
Structured JSON Response
     ↓
Client
```

---

## ⚙️ Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key | (required) |
| `API_KEYS` | Comma-separated valid API keys | `demo-key-1,demo-key-2` |
| `APP_NAME` | Application name | `IntelliExtract API` |
| `APP_VERSION` | Application version | `1.0.0` |
| `DEBUG` | Debug mode | `False` |
| `RATE_LIMIT_AUTHENTICATED` | Rate limit for authenticated requests | `100` |
| `RATE_LIMIT_UNAUTHENTICATED` | Rate limit for unauthenticated requests | `10` |
| `MAX_FILE_SIZE_MB` | Maximum file upload size | `10` |
| `CORS_ORIGINS` | Allowed CORS origins | `http://localhost:3000,http://localhost:8000` |

---

## 🧪 Testing

Run tests with pytest:

```bash
pytest tests/ -v
```

Run tests with coverage:

```bash
pytest tests/ --cov=app --cov-report=html
```

---

## 📁 Project Structure

```
intelliextract/
├── app/
│   ├── __init__.py
│   ├── main.py                  # FastAPI app entry point
│   ├── config.py                # Settings and configuration
│   ├── middleware.py            # CORS, rate limiting, error handling
│   ├── auth.py                  # API key authentication
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── extract.py           # /extract endpoints
│   │   ├── analyze.py           # /analyze endpoints
│   │   └── health.py            # /health endpoint
│   ├── services/
│   │   ├── __init__.py
│   │   ├── pdf_service.py       # PDF text extraction
│   │   ├── ocr_service.py       # Image OCR extraction
│   │   ├── ai_service.py        # OpenAI integration
│   │   └── extraction_schemas.py # Predefined extraction schemas
│   └── models/
│       ├── __init__.py
│       ├── requests.py          # Request models
│       └── responses.py         # Response models
├── tests/
│   ├── __init__.py
│   ├── test_extract.py          # Tests for extraction endpoints
│   └── test_analyze.py          # Tests for analysis endpoints
├── sample_files/
│   ├── sample_invoice.txt       # Sample invoice for testing
│   ├── sample_contract.txt      # Sample contract for testing
│   └── sample_resume.txt        # Sample resume for testing
├── .env.example                 # Example environment variables
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## 🔒 Security Best Practices

- ✅ API key authentication
- ✅ Rate limiting to prevent abuse
- ✅ File size validation
- ✅ File type validation
- ✅ Error handling without sensitive data exposure
- ✅ CORS configuration
- ✅ Environment variable management

---

## 🚦 Error Handling

All errors return consistent JSON responses:

```json
{
  "error": {
    "code": "EXTRACTION_FAILED",
    "message": "Failed to extract text from PDF. The file may be corrupted.",
    "details": null
  },
  "status": 422,
  "timestamp": "2026-02-16T10:00:00Z"
}
```

**Error Codes:**
- `INVALID_FILE_TYPE` - Unsupported file format
- `FILE_TOO_LARGE` - File exceeds size limit
- `EXTRACTION_FAILED` - Text extraction failed
- `AI_PROCESSING_ERROR` - OpenAI API error
- `RATE_LIMIT_EXCEEDED` - Too many requests
- `INVALID_API_KEY` - Authentication failed
- `INVALID_SCHEMA` - Custom schema is malformed

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com/) - Modern web framework
- [OpenAI](https://openai.com/) - AI-powered text analysis
- [PyPDF2](https://pypdf2.readthedocs.io/) - PDF processing
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) - OCR engine

---

## 📧 Contact

For questions, issues, or feature requests:

- **GitHub Issues:** [Create an issue](https://github.com/yourusername/intelliextract/issues)
- **Email:** your.email@example.com

---

**Built with ❤️ using Python and FastAPI**
