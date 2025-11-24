from abc import ABC, abstractmethod
import requests
import signal
from contextlib import contextmanager
from docling.document_converter import DocumentConverter
from docling.datamodel.base_models import InputFormat


@contextmanager
def timeout(seconds):
    def signal_handler(_signum, _frame):
        raise TimeoutError(f"Operation timed out after {seconds} seconds")
    
    # Set the signal handler
    signal.signal(signal.SIGALRM, signal_handler)
    signal.alarm(seconds)
    
    try:
        yield
    finally:
        # Disable the alarm
        signal.alarm(0)


class ScrapingStrategy(ABC):
    @abstractmethod
    def scrape(self, url: str):
        pass


class DirectUrlStrategy(ScrapingStrategy):
    def scrape(self, url: str):
        try:
            with timeout(30):  # 30 second timeout
                converter = DocumentConverter()
                result = converter.convert(url)
                return result.document
        except (TimeoutError, Exception):
            print("SCRAPE_TIMEDOUT")
            # If timeout or any other error occurs, return empty string
            return ""


class RequestsStrategy(ScrapingStrategy):
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0'
        }
    
    def scrape(self, url: str):
        session = requests.Session()
        session.headers.update(self.headers)
        
        try:
            response = session.get(url, timeout=5)
            if response.status_code > 399:
                return ""
            
            converter = DocumentConverter()
            result = converter.convert_string(
                content=response.text,
                format=InputFormat.HTML,
                name="scraped_page.html"
            )
            
            return result.document
        except:
            return ""
        finally:
            session.close()