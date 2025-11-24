from config import ChunkerConfig, ScraperConfig
from .strategies import DirectUrlStrategy, RequestsStrategy
from .chunker import DocumentChunker
from internalmodels import ParseResult, ChunkData, ParserConfig


class DocLinkParser:
    def __init__(self):
        self.direct_strategy = DirectUrlStrategy()
        self.requests_strategy = RequestsStrategy()
        self.chunker = DocumentChunker(ChunkerConfig(), ScraperConfig())
    
    async def parse(self, url: str, use_chunker: bool = False) -> ParseResult:
        chunks = []
        document = self._scrape_with_fallback(url)
        print("SCRAPE_ENDED")
        if document == "":
            return ParseResult(
                complete_markdown=None,
                is_chunked=use_chunker,
                chunks=chunks,
                source=url
            )
        print("MARKDOWN_STARTED")
        markdown = document.export_to_markdown()
        print("MARKDOWN_ENDED")

        if use_chunker:
            print("CHUNKER_STARTED")
            chunk_data = await self.chunker.chunk_document(document)
            chunks = [ChunkData(**chunk) for chunk in chunk_data]
            print("CHUNKER_ENDED")
        
        return ParseResult(
            complete_markdown=None if use_chunker else markdown,
            is_chunked=use_chunker,
            chunks=chunks,
            source=url
        )
    
    def _scrape_with_fallback(self, url: str):
        print("SCRAPE_STARTED")
        try:
            return self.direct_strategy.scrape(url)
        except Exception:
            return self.requests_strategy.scrape(url)