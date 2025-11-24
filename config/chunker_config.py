from pydantic import BaseModel, Field
from typing import Optional


class ChunkerConfig(BaseModel):
    embed_model_id: str = Field(
        default="sentence-transformers/all-MiniLM-L6-v2",
        description="Embedding model ID for chunking"
    )
    max_tokens: int = Field(
        default=512,
        description="Maximum number of tokens per chunk",
        ge=1,
        le=8192
    )
    overlap_tokens: int = Field(
        default=50,
        description="Number of overlapping tokens between chunks",
        ge=0
    )
    chunk_strategy: str = Field(
        default="hybrid",
        description="Chunking strategy to use",
        pattern="^(hybrid|sentence|paragraph|token)$"
    )
    
    class Config:
        json_encoders = {
            # Add custom encoders if needed
        }