from pydantic import BaseModel, Field, HttpUrl
from typing import List, Optional


class ChunkData(BaseModel):
    chunk_text: str = Field(..., description="The text content of the chunk")
    chunk_contextualized_text: str = Field(..., description="The contextualized text of the chunk")
    vector: List[float] = Field(list)

class ParseResult(BaseModel):
    complete_markdown: Optional[str] = Field(None, description="Complete markdown content if not chunked")
    is_chunked: bool = Field(..., description="Whether the content was chunked")
    chunks: List[ChunkData] = Field(list)
    source: str = Field(..., description="Source URL of the parsed content")


class PersonalFinanceQuery(BaseModel):
    pillar: str
    cluster: str
    refresh_frequency: str
    query: str


class PersonalFinanceResponse(BaseModel):
    pillar: str
    cluster: str
    refresh_frequency: str
    query: str
    chunks_and_vector: List[ParseResult]
