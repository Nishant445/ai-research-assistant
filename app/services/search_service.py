from tavily import TavilyClient
from pydantic import ValidationError

from app.config import settings
from app.schemas.research import ResearchSource


class SearchService:

    def __init__(self):
        api_key = settings.tavily_api_key.get_secret_value()

        if not api_key:
            raise ValueError("TAVILY_API_KEY is missing.")

        self.client = TavilyClient(api_key=api_key)

    def search(
        self,
        query: str,
        max_results: int | None = None,
    ) -> list[ResearchSource]:

        query = query.strip()

        if not query:
            raise ValueError("Search query cannot be empty.")

        if max_results is None:
            max_results = settings.max_sources_per_task

        if not 1 <= max_results <= 10:
            raise ValueError("max_results must be between 1 and 10.")

        response = self.client.search(
            query=query,
            search_depth="basic",
            max_results=max_results,
            include_answer=False,
            include_raw_content=True,
            include_images=False,
            timeout=60,
        )

        sources = []

        for result in response.get("results", []):

            content = (result.get("raw_content") or result.get("content") or "").strip()

            if not content:
                continue

            try:
                source = ResearchSource(
                    title=result.get("title") or "Untitled",
                    url=result.get("url"),
                    content=content[:12000],
                    score=result.get("score") or 0.0,
                    query=query,
                )

                sources.append(source)

            except ValidationError:
                continue

        return sources
