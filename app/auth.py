"""API key authentication."""
from fastapi import Security, HTTPException, status
from fastapi.security import APIKeyHeader
from typing import Dict
from app.config import settings


api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def verify_api_key(api_key: str = Security(api_key_header)) -> Dict[str, any]:
    """
    Verify API key and return authentication status with rate limit.
    
    Args:
        api_key: API key from header
        
    Returns:
        Dictionary with authentication status and rate limit
    """
    if api_key and api_key in settings.api_keys_list:
        return {
            "authenticated": True,
            "rate_limit": settings.rate_limit_authenticated,
            "api_key": api_key
        }
    
    # Allow unauthenticated access with lower rate limit
    return {
        "authenticated": False,
        "rate_limit": settings.rate_limit_unauthenticated,
        "api_key": None
    }


async def require_api_key(api_key: str = Security(api_key_header)) -> str:
    """
    Require valid API key (strict authentication).
    
    Args:
        api_key: API key from header
        
    Returns:
        Valid API key
        
    Raises:
        HTTPException: If API key is invalid
    """
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key required. Please provide X-API-Key header."
        )
    
    if api_key not in settings.api_keys_list:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key."
        )
    
    return api_key
