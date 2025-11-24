import asyncio
from typing import List, Dict, Any
from docling.chunking import HybridChunker
from docling_core.transforms.chunker.tokenizer.huggingface import HuggingFaceTokenizer
from transformers import AutoTokenizer
from config.chunker_config import ChunkerConfig
from config.scraper_config import ScraperConfig
from httputils.embeding import new_embedding_api_repo


class DocumentChunker:
    def __init__(self, chunker_config: ChunkerConfig, scraper_config: ScraperConfig):
        self.chunker_config = chunker_config
        self.scraper_config = scraper_config

        tokenizer = HuggingFaceTokenizer(
            tokenizer=AutoTokenizer.from_pretrained(self.chunker_config.embed_model_id),
            max_tokens=self.chunker_config.max_tokens
        )

        self.chunker = HybridChunker(tokenizer=tokenizer)
        self.embedding_repo = new_embedding_api_repo(self.scraper_config.embedding_url)

    async def chunk_document(self, document) -> List[Dict[str, Any]]:
        chunks = list(self.chunker.chunk(dl_doc=document))

        # Prepare chunk data with text
        chunked_data = []
        chunk_texts = []

        for chunk in chunks:
            contextualized_text = self.chunker.contextualize(chunk=chunk)
            chunk_data = {
                "chunk_text": chunk.text,
                "chunk_contextualized_text": contextualized_text,
                "vector": None  # Will be filled with embedding
            }
            chunked_data.append(chunk_data)
            chunk_texts.append(contextualized_text)

        # Get embeddings concurrently using asyncio
        if chunk_texts:
            try:
                # Create concurrent tasks for embedding batches
                batch_size = 10  # Process in batches to avoid overloading the API
                embedding_tasks = []
                batch_metadata = []  # Track batch sizes for error handling

                for i in range(0, len(chunk_texts), batch_size):
                    batch = chunk_texts[i:i + batch_size]
                    task = self._get_embeddings_batch(batch)
                    embedding_tasks.append(task)
                    batch_metadata.append(len(batch))  # Store actual batch size

                # Wait for all embedding tasks to complete
                embedding_results = await asyncio.gather(*embedding_tasks, return_exceptions=True)

                # Flatten results and assign to chunks
                all_embeddings = []
                for batch_idx, result in enumerate(embedding_results):
                    if isinstance(result, Exception):
                        # Use the actual batch size, not the fixed batch_size variable
                        actual_batch_size = batch_metadata[batch_idx]
                        all_embeddings.extend([[0.0] * 384] * actual_batch_size)
                    else:
                        all_embeddings.extend(result)

                # Assign embeddings to chunk data
                for i, embedding in enumerate(all_embeddings):
                    if i < len(chunked_data):
                        chunked_data[i]["vector"] = embedding

            except Exception as e:
                # Fallback to zero vectors if embedding fails
                for chunk_data in chunked_data:
                    chunk_data["vector"] = [0.0] * 384

        return chunked_data

    async def _get_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """Get embeddings for a batch of texts"""
        return await self.embedding_repo.get_vectors(texts)
