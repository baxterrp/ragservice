import asyncio
from functools import lru_cache
from typing import Any, Self

from fastapi import Request
from pydantic_settings import BaseSettings, SettingsConfigDict


class SearchProviderSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="SEARCH_", extra="ignore")
    endpoint: str


@lru_cache
def get_azure_search_provider_settings() -> SearchProviderSettings:
    return SearchProviderSettings()  # pyright: ignore[reportCallIssue]


def get_search_provider(request: Request) -> AzureSearchProvider:
    return request.app.state.search_provider


class AzureSearchProvider:
    def __init__(self, settings: SearchProviderSettings):
        self._endpoint = settings.endpoint

    async def search(self, query: str) -> Any:
        # Implement the search logic here using the Azure Search API
        # For now, we'll just return a placeholder response
        await asyncio.sleep(0.1)  # Simulate an async operation
        return {"results": f"Search results for query: {query} from {self._endpoint}"}

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(self, *args) -> None:
        pass
