from pydantic import BaseModel, Field, HttpUrl
from typing import Dict, Optional, List


class ScraperConfig(BaseModel):
    user_agent: str = Field(
        default="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        description="User agent string for HTTP requests"
    )
    timeout: int = Field(
        default=30,
        description="Request timeout in seconds",
        ge=1,
        le=300
    )
    max_retries: int = Field(
        default=3,
        description="Maximum number of retry attempts",
        ge=0,
        le=10
    )
    retry_delay: float = Field(
        default=1.0,
        description="Delay between retry attempts in seconds",
        ge=0.1,
        le=60.0
    )
    embedding_url: str = Field(default="https://prod.stockgro.com/embedding/embed")
    serper_url: str = Field(default="https://google.serper.dev")
    serper_api_key: str = Field(default="df1aa988271427fe11350f3a2c9b6a69fdebd722")
    
    class Config:
        json_encoders = {
            # Add custom encoders if needed
        }