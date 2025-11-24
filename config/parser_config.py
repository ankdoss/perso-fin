from pydantic import BaseModel, Field
from typing import Optional


class ParserConfig(BaseModel):
    embed_model_id: str = Field(
        default="sentence-transformers/all-MiniLM-L6-v2", 
        description="Embedding model ID for document processing"
    )
    max_tokens: int = Field(
        default=512, 
        description="Maximum tokens for chunking",
        ge=1,
        le=8192
    )
    use_fallback: bool = Field(
        default=True,
        description="Whether to use fallback strategy when direct scraping fails"
    )
    timeout: int = Field(
        default=30,
        description="Request timeout in seconds",
        ge=1,
        le=300
    )
    
    class Config:
        json_encoders = {
            # Add custom encoders if needed
        }