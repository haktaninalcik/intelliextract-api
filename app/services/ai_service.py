"""OpenAI integration service for AI-powered extraction."""
import json
from typing import Optional, Dict, Any
from openai import OpenAI, OpenAIError
from app.config import settings
from app.services.extraction_schemas import get_system_prompt


class AIProcessingError(Exception):
    """Exception raised when AI processing fails."""
    pass


class AIService:
    """Service for AI-powered document analysis using OpenAI."""
    
    def __init__(self):
        """Initialize OpenAI client."""
        if not settings.openai_api_key:
            raise AIProcessingError(
                "OpenAI API key not configured. Please set OPENAI_API_KEY environment variable."
            )
        self.client = OpenAI(api_key=settings.openai_api_key)
    
    async def extract_structured_data(
        self,
        text: str,
        extraction_type: str,
        custom_schema: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Extract structured data from text using OpenAI.
        
        Args:
            text: Document text to analyze
            extraction_type: Type of extraction (invoice, contract, resume, custom)
            custom_schema: Custom schema for custom extraction
            
        Returns:
            Extracted structured data as dictionary
            
        Raises:
            AIProcessingError: If AI processing fails
        """
        try:
            # Get appropriate system prompt
            system_prompt = get_system_prompt(extraction_type, custom_schema)
            
            # Truncate text if too long (GPT-4o-mini has 128k context, but we'll limit to ~4000 chars for cost)
            max_text_length = 4000
            if len(text) > max_text_length:
                text = text[:max_text_length] + "\n\n[Text truncated for processing...]"
            
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                temperature=0.1,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Extract structured data from this document:\n\n{text}"}
                ]
            )
            
            # Parse response
            content = response.choices[0].message.content
            
            # Clean up response (remove markdown code blocks if present)
            content = content.strip()
            if content.startswith("```json"):
                content = content[7:]
            if content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]
            content = content.strip()
            
            # Parse JSON
            try:
                extracted_data = json.loads(content)
            except json.JSONDecodeError as e:
                raise AIProcessingError(f"Failed to parse AI response as JSON: {str(e)}")
            
            return extracted_data
            
        except OpenAIError as e:
            raise AIProcessingError(f"OpenAI API error: {str(e)}")
        except AIProcessingError:
            raise
        except Exception as e:
            raise AIProcessingError(f"Unexpected error during AI processing: {str(e)}")
    
    def calculate_confidence(self, extracted_data: Dict[str, Any]) -> float:
        """
        Calculate a confidence score for extracted data.
        
        This is a simple heuristic based on how many fields were successfully extracted.
        
        Args:
            extracted_data: Extracted data dictionary
            
        Returns:
            Confidence score between 0 and 1
        """
        if not extracted_data:
            return 0.0
        
        total_fields = 0
        filled_fields = 0
        
        def count_fields(obj, depth=0):
            nonlocal total_fields, filled_fields
            
            if depth > 3:  # Limit recursion depth
                return
            
            if isinstance(obj, dict):
                for key, value in obj.items():
                    total_fields += 1
                    if value is not None and value != "" and value != []:
                        filled_fields += 1
                        if isinstance(value, (dict, list)):
                            count_fields(value, depth + 1)
            elif isinstance(obj, list):
                for item in obj:
                    if isinstance(item, (dict, list)):
                        count_fields(item, depth + 1)
        
        count_fields(extracted_data)
        
        if total_fields == 0:
            return 0.5  # Default confidence if we can't calculate
        
        confidence = filled_fields / total_fields
        return round(confidence, 2)


# Global instance
ai_service = AIService() if settings.openai_api_key else None


async def get_ai_service() -> AIService:
    """
    Get AI service instance.
    
    Returns:
        AIService instance
        
    Raises:
        AIProcessingError: If service is not configured
    """
    if ai_service is None:
        raise AIProcessingError("AI service not available. Please configure OPENAI_API_KEY.")
    return ai_service
