import asyncio
from concurrent.futures import ThreadPoolExecutor
from typing import List

from config import ScraperConfig
from internalmodels import PersonalFinanceQuery, PersonalFinanceResponse
from httputils.serper import new_serper_api_repo, SerperSearchRequest
from doclinkscraper import DocLinkParser


class PersonalFinanceScrapeDriver:
    def __init__(self):
        self.config = ScraperConfig()
        self.parser = DocLinkParser()

    def scrape(self, queries: List[PersonalFinanceQuery]) -> List[PersonalFinanceResponse]:
        def sync_worker(query: PersonalFinanceQuery) -> PersonalFinanceResponse:
            return asyncio.run(self.worker_for_each_query(query))
        
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(sync_worker, query) for query in queries]
            results = [future.result() for future in futures]
            return results

    async def worker_for_each_query(self, query: PersonalFinanceQuery) -> PersonalFinanceResponse:
        serper = new_serper_api_repo(self.config.serper_api_key, self.config.serper_url)
        serper_result = await serper.search(SerperSearchRequest(q=query.query))
        tasks = []
        print("SERPER_SEARCH_RESULT_CAME", len(serper_result.organic))
        for item in serper_result.organic:
            tasks.append(self.parser.parse(item.link, use_chunker=True))
        result = await asyncio.gather(*tasks)

        return PersonalFinanceResponse(
            pillar=query.pillar, cluster=query.cluster,
            refresh_frequency=query.refresh_frequency, query=query.query,
            chunks_and_vector=result
        )
