import json
import ssl
from abc import ABC, abstractmethod
from typing import List
import aiohttp


class EmbeddingAPIRepo(ABC):
    @abstractmethod
    async def get_vectors(self, input_texts: List[str]) -> List[List[float]]:
        pass


class EmbeddingAPIRepoImpl(EmbeddingAPIRepo):
    def __init__(self, embedding_api_url: str):
        self.embedding_api_url = embedding_api_url

    async def get_vectors(self, input_texts: List[str]) -> List[List[float]]:
        payload = {
            "texts": input_texts,
            "normalize": True,
            "model": "all-MiniLM-L6-v2",
            "related": False
        }

        # Create SSL context that doesn't verify certificates
        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE

        connector = aiohttp.TCPConnector(ssl=ssl_context)
        async with aiohttp.ClientSession(connector=connector) as session:
            try:
                async with session.post(
                    self.embedding_api_url,
                    json=payload,
                    headers={"Content-Type": "application/json"}
                ) as response:
                    if response.status != 200:
                        raise Exception(f"Failed to fetch vectors: status code {response.status}")
                    
                    response_data = await response.json()
                    
                    embeddings = response_data.get("embeddings", [])
                    if not embeddings:
                        raise Exception("Unexpected response format")
                    
                    return embeddings
                    
            except aiohttp.ClientError as e:
                raise Exception(f"HTTP request failed: {str(e)}")
            except json.JSONDecodeError as e:
                raise Exception(f"Failed to parse response JSON: {str(e)}")


def new_embedding_api_repo(embedding_api_url: str) -> EmbeddingAPIRepo:
    return EmbeddingAPIRepoImpl(embedding_api_url)