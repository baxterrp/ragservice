import asyncio
from functools import lru_cache
from typing import Any, Self

from azure.identity.aio import DefaultAzureCredential
from azure.search.documents.aio import SearchClient
from azure.search.documents.indexes.aio import SearchIndexClient
from azure.search.documents.indexes.models import (
    HnswAlgorithmConfiguration,
    SearchField,
    SearchFieldDataType,
    SearchIndex,
    SimpleField,
    VectorSearch,
    VectorSearchProfile,
)
from fastapi import Request
from pydantic_settings import BaseSettings, SettingsConfigDict

from ragservice.schemas.contracts import ChunkRecord


class SearchProviderSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_prefix="SEARCH_", extra="ignore"
    )
    endpoint: str


@lru_cache
def get_azure_search_provider_settings() -> SearchProviderSettings:
    return SearchProviderSettings()  # pyright: ignore[reportCallIssue]


def get_search_provider(request: Request) -> AzureSearchProvider:
    return request.app.state.search_provider


class AzureSearchProvider:
    INDEX_NAME = "rag-service-index"

    def __init__(self, settings: SearchProviderSettings):
        self._endpoint = settings.endpoint
        self._credential = DefaultAzureCredential()
        self._search_client = SearchClient(
            endpoint=self._endpoint,
            index_name=self.INDEX_NAME,
            credential=self._credential,
        )

    async def search(self, query: str) -> Any:
        # Implement the search logic here using the Azure Search API
        # For now, we'll just return a placeholder response
        await asyncio.sleep(0.1)  # Simulate an async operation
        return {"results": f"Search results for query: {query} from {self._endpoint}"}

    async def upload(self, records: list[ChunkRecord]) -> None:
        chunk_documents = [
            {
                "id": record.id,
                "text": record.text,
                "source": record.source,
                "embedding": record.embedding,
            }
            for record in records
        ]

        await self._search_client.merge_or_upload_documents(documents=chunk_documents)

    async def create_or_update_index(self) -> Any:
        client = SearchIndexClient(endpoint=self._endpoint, credential=self._credential)
        index = SearchIndex(
            name=self.INDEX_NAME,
            fields=[
                SimpleField(name="id", type=SearchFieldDataType.STRING, key=True),
                SearchField(
                    name="text", type=SearchFieldDataType.STRING, searchable=True
                ),
                SearchField(
                    name="source", type=SearchFieldDataType.STRING, searchable=True
                ),
                SearchField(
                    name="embedding",
                    type="Collection(Edm.Single)",
                    searchable=True,
                    vector_search_dimensions=1536,
                    vector_search_profile_name="rag-service-hnsw-profile",
                ),
            ],
            vector_search=VectorSearch(
                profiles=[
                    VectorSearchProfile(
                        name="rag-service-hnsw-profile",
                        algorithm_configuration_name="rag-service-hnsw",
                    )
                ],
                algorithms=[HnswAlgorithmConfiguration(name="rag-service-hnsw")],
            ),
        )

        await client.create_or_update_index(index=index)
        await client.close()

    async def __aexit__(self, *args) -> None:
        await self._search_client.close()
        await self._credential.close()

    async def __aenter__(self) -> Self:
        await self.create_or_update_index()
        return self
