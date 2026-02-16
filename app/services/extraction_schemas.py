"""Predefined extraction schemas for different document types."""

INVOICE_SCHEMA = {
    "type": "object",
    "properties": {
        "invoice_number": {"type": "string", "description": "Invoice number or ID"},
        "date": {"type": "string", "description": "Invoice date (YYYY-MM-DD format)"},
        "due_date": {"type": "string", "description": "Payment due date (YYYY-MM-DD format)"},
        "vendor": {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "address": {"type": "string"}
            }
        },
        "client": {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "address": {"type": "string"}
            }
        },
        "line_items": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "description": {"type": "string"},
                    "quantity": {"type": "number"},
                    "unit_price": {"type": "number"},
                    "total": {"type": "number"}
                }
            }
        },
        "subtotal": {"type": "number"},
        "tax": {"type": "number"},
        "total": {"type": "number"},
        "currency": {"type": "string", "description": "Currency code (e.g., USD, EUR)"}
    }
}

INVOICE_PROMPT = """You are a document processing expert. Extract invoice data from the provided text.

Extract the following information and return ONLY valid JSON (no markdown, no backticks, no explanation):

{
  "invoice_number": "string",
  "date": "YYYY-MM-DD",
  "due_date": "YYYY-MM-DD",
  "vendor": {
    "name": "string",
    "address": "string"
  },
  "client": {
    "name": "string",
    "address": "string"
  },
  "line_items": [
    {
      "description": "string",
      "quantity": number,
      "unit_price": number,
      "total": number
    }
  ],
  "subtotal": number,
  "tax": number,
  "total": number,
  "currency": "string"
}

If a field cannot be found, use null. Be precise with numbers and dates."""

CONTRACT_PROMPT = """You are a legal document analyst. Extract key contract terms from the provided text.

Extract the following information and return ONLY valid JSON (no markdown, no backticks, no explanation):

{
  "contract_type": "string (e.g., Service Agreement, NDA, Employment Contract)",
  "parties": [
    {
      "name": "string",
      "role": "string (e.g., Service Provider, Client, Employer)"
    }
  ],
  "effective_date": "YYYY-MM-DD",
  "termination_date": "YYYY-MM-DD or null if not specified",
  "key_terms": ["array of key terms and conditions"],
  "obligations": {
    "party1_name": ["array of obligations"],
    "party2_name": ["array of obligations"]
  },
  "payment_terms": "string describing payment terms",
  "governing_law": "string (jurisdiction/state)",
  "confidentiality": boolean,
  "non_compete": boolean
}

If a field cannot be found, use null. Extract actual party names for obligations object keys."""

RESUME_PROMPT = """You are an HR document analyst. Extract structured resume data from the provided text.

Extract the following information and return ONLY valid JSON (no markdown, no backticks, no explanation):

{
  "name": "string",
  "email": "string",
  "phone": "string",
  "location": "string (city, state/country)",
  "summary": "string (professional summary or objective)",
  "experience": [
    {
      "company": "string",
      "title": "string",
      "start_date": "YYYY-MM or YYYY",
      "end_date": "YYYY-MM or 'present'",
      "highlights": ["array of key achievements"]
    }
  ],
  "education": [
    {
      "institution": "string",
      "degree": "string",
      "field": "string",
      "graduation_year": number
    }
  ],
  "skills": ["array of skills"],
  "languages": ["array of languages with proficiency"]
}

If a field cannot be found, use null or empty array as appropriate."""


def get_system_prompt(document_type: str, custom_schema: dict = None) -> str:
    """
    Get the system prompt for a specific document type.
    
    Args:
        document_type: Type of document (invoice, contract, resume, custom)
        custom_schema: Custom schema for custom extraction
        
    Returns:
        System prompt string
    """
    prompts = {
        "invoice": INVOICE_PROMPT,
        "contract": CONTRACT_PROMPT,
        "resume": RESUME_PROMPT
    }
    
    if document_type == "custom" and custom_schema:
        import json
        schema_str = json.dumps(custom_schema, indent=2)
        return f"""You are a document processing expert. Extract the following fields from the text.

Return ONLY valid JSON (no markdown, no backticks, no explanation) matching this schema:

{schema_str}

If a field cannot be found, use null or an appropriate default value based on the field type."""
    
    return prompts.get(document_type, prompts["invoice"])
