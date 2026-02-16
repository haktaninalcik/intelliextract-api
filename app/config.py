"""Application configuration and settings."""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # OpenAI Configuration
    openai_api_key: str = ""
    
    # API Keys
    api_keys: str = "demo-key-1,demo-key-2,demo-key-3"
    
    # Application
    app_name: str = "IntelliExtract API"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # Rate Limiting
    rate_limit_authenticated: int = 100
    rate_limit_unauthenticated: int = 10
    
    # File Upload
    max_file_size_mb: int = 10
    
    # CORS
    cors_origins: str = "http://localhost:3000,http://localhost:8000"
    
    class Config:
        env_file = ".env"
        case_sensitive = False
    
    @property
    def api_keys_list(self) -> List[str]:
        """Return API keys as a list."""
        return [key.strip() for key in self.api_keys.split(",") if key.strip()]
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Return CORS origins as a list."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]
    
    @property
    def max_file_size_bytes(self) -> int:
        """Return max file size in bytes."""
        return self.max_file_size_mb * 1024 * 1024


settings = Settings()
