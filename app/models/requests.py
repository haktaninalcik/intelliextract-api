"""Request models for API endpoints."""
from pydantic import BaseModel, Field
from typing import List, Optional, Any


class TextExtractionRequest(BaseModel):
    """Request model for text extraction."""
    text: str = Field(..., description="Raw text to process", min_length=1)
    
    class Config:
        json_schema_extra = {
            "example": {
                "text": "This is a sample document text to process."
            }
        }


class CustomFieldSchema(BaseModel):
    """Schema definition for a custom extraction field."""
    name: str = Field(..., description="Field name")
    type: str = Field(..., description="Field type (string, number, boolean, array, object)")
    description: str = Field(..., description="Description of what to extract")
    required: bool = Field(default=True, description="Whether this field is required")
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "company_name",
                "type": "string",
                "description": "The name of the company",
                "required": True
            }
        }


class CustomExtractionSchema(BaseModel):
    """Schema for custom extraction."""
    fields: List[CustomFieldSchema] = Field(..., description="List of fields to extract")
    
    class Config:
        json_schema_extra = {
            "example": {
                "fields": [
                    {
                        "name": "company_name",
                        "type": "string",
                        "description": "The company name",
                        "required": True
                    },
                    {
                        "name": "revenue",
                        "type": "number",
                        "description": "Annual revenue in USD",
                        "required": False
                    }
                ]
            }
        }


class CustomAnalysisRequest(BaseModel):
    """Request model for custom analysis with user-defined schema."""
    text: str = Field(..., description="Text to analyze", min_length=1)
    schema: CustomExtractionSchema = Field(..., description="Custom extraction schema")
    
    class Config:
        json_schema_extra = {
            "example": {
                "text": "Acme Corporation reported annual revenue of $50 million with 200 employees.",
                "schema": {
                    "fields": [
                        {
                            "name": "company_name",
                            "type": "string",
                            "description": "The company name"
                        },
                        {
                            "name": "revenue",
                            "type": "number",
                            "description": "Annual revenue"
                        }
                    ]
                }
            }
        }


class AnalysisRequest(BaseModel):
    """Request model for document analysis from text."""
    text: str = Field(..., description="Document text to analyze", min_length=1)
    
    class Config:
        json_schema_extra = {
            "example": {
                "text": "INVOICE\n\nInvoice Number: INV-2026-001\nDate: February 15, 2026..."
            }
        }
