import ssl
from abc import ABC, abstractmethod
from typing import List, Optional
import aiohttp
from pydantic import BaseModel, Field


class SearchParameters(BaseModel):
    q: str
    gl: str
    type: str
    engine: str


class OrganicResult(BaseModel):
    title: str
    link: str
    snippet: str
    position: int
    date: Optional[str] = None
    currency: Optional[str] = None
    price: Optional[float] = None


class SerperSearchRequest(BaseModel):
    q: str = Field(description="Search query")
    gl: str = Field(default="in", description="Country code (e.g., 'in' for India)")


class SerperSearchResponse(BaseModel):
    searchParameters: SearchParameters
    organic: List[OrganicResult]
    credits: int


class SerperAPIRepo(ABC):
    @abstractmethod
    async def search(self, request: SerperSearchRequest) -> SerperSearchResponse:
        pass


class SerperAPIRepoImpl(SerperAPIRepo):
    def __init__(self, api_key: str, base_url: str = "https://google.serper.dev"):
        self.api_key = api_key
        self.base_url = base_url.rstrip('/')

    async def search(self, request: SerperSearchRequest) -> SerperSearchResponse:
        url = f"{self.base_url}/search"
        
        headers = {
            "X-API-KEY": self.api_key,
            "Content-Type": "application/json"
        }
        
        payload = request.model_dump()

        # Create SSL context that doesn't verify certificates
        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE

        connector = aiohttp.TCPConnector(ssl=ssl_context)
        async with aiohttp.ClientSession(connector=connector) as session:
            try:
                async with session.post(url, json=payload, headers=headers) as response:
                    if response.status != 200:
                        raise Exception(f"Serper API request failed: status code {response.status}")
                    
                    response_data = await response.json()
                    return SerperSearchResponse(**response_data)
                    
            except aiohttp.ClientError as e:
                raise Exception(f"HTTP request failed: {str(e)}")
            except Exception as e:
                raise Exception(f"Serper API error: {str(e)}")


def new_serper_api_repo(api_key: str, base_url: str = "https://google.serper.dev") -> SerperAPIRepo:
    return SerperAPIRepoImpl(api_key, base_url)