from typing import Any, Self

from fastapi import Request
from pydantic_settings import BaseSettings, SettingsConfigDict


class SearchProviderSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="SEARCH_")
    endpoint: str


def get_search_provider(request: Request) -> AzureSearchProvider:
    return request.app.state.search_provider


class AzureSearchProvider:
    def __init__(self, settings: SearchProviderSettings):
        self._endpoint = settings.endpoint

    async def __aenter__(self) -> Self:
        return self
