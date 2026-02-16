# IntelliExtract API - Quick Start Guide

## Prerequisites

- Python 3.11 or higher
- OpenAI API key (get it from https://platform.openai.com/api-keys)
- (Optional) Tesseract OCR for image text extraction

## Installation Steps

### 1. Set up Python Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Edit `.env` and add your OpenAI API key:

```env
OPENAI_API_KEY=sk-your-actual-openai-api-key-here
API_KEYS=demo-key-1,demo-key-2,demo-key-3
```

### 4. Run the API Server

```bash
uvicorn app.main:app --reload
```

The server will start at: **http://localhost:8000**

### 5. Access API Documentation

Open your browser and navigate to:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

## Testing the API

### Test Health Endpoint

```bash
curl http://localhost:8000/api/v1/health
```

### Test Text Extraction

```bash
curl -X POST "http://localhost:8000/api/v1/extract/text" \
  -H "Content-Type: application/json" \
  -d '{"text": "This is a test document"}'
```

### Test Invoice Analysis

```bash
curl -X POST "http://localhost:8000/api/v1/analyze/invoice-text" \
  -H "X-API-Key: demo-key-1" \
  -H "Content-Type: application/json" \
  -d @sample_files/sample_invoice.txt
```

Or using the text field:

```bash
curl -X POST "http://localhost:8000/api/v1/analyze/invoice-text" \
  -H "X-API-Key: demo-key-1" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "INVOICE\n\nInvoice Number: INV-001\nDate: 2026-02-15\nTotal: $500.00"
  }'
```

## Running with Docker

### Build and Run

```bash
docker-compose up --build
```

The API will be available at: **http://localhost:8000**

### Stop the Container

```bash
docker-compose down
```

## Running Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_extract.py

# Run with coverage
pytest --cov=app --cov-report=html
```

## Troubleshooting

### OpenAI API Key Error

If you see: `OpenAI API key not configured`

- Make sure `.env` file exists in the project root
- Verify `OPENAI_API_KEY` is set correctly in `.env`
- Restart the server after updating `.env`

### OCR Not Available

If image extraction fails with: `OCR functionality requires pytesseract`

Install Tesseract OCR:

- **macOS:** `brew install tesseract`
- **Ubuntu/Debian:** `sudo apt-get install tesseract-ocr`
- **Windows:** Download from https://github.com/UB-Mannheim/tesseract/wiki

### Port Already in Use

If port 8000 is busy:

```bash
uvicorn app.main:app --reload --port 8001
```

## Next Steps

1. Explore the API documentation at `/docs`
2. Try different document types with sample files
3. Create custom extraction schemas
4. Integrate with your application

## Support

- Check the main README.md for detailed documentation
- Review sample files in `sample_files/` directory
- Open an issue on GitHub for bugs or feature requests

Happy extracting! 🚀
