import asyncio
from collections.abc import AsyncIterator
from functools import lru_cache
from itertools import batched
from typing import Any, Self

from azure.identity.aio import DefaultAzureCredential, get_bearer_token_provider
from fastapi import Request
from openai import AsyncOpenAI
from pydantic_settings import BaseSettings, SettingsConfigDict

from ragservice.schemas.contracts import EmbeddingVector


def get_llm_provider(request: Request) -> AzureLLMProvider:
    return request.app.state.llm_provider


class AzureLLMProviderSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_prefix="LLM_", extra="ignore"
    )
    endpoint: str
    llm_model: str
    embedding_model: str
    token_max: int
    max_concurrent_batches: int
    chunk_size: int


@lru_cache
def get_azure_llm_provider_settings() -> AzureLLMProviderSettings:
    return AzureLLMProviderSettings()  # pyright: ignore[reportCallIssue]


class AzureLLMProvider:
    def __init__(self, settings: AzureLLMProviderSettings):
        self._endpoint = settings.endpoint
        self._llm_model = settings.llm_model
        self._embedding_model = settings.embedding_model
        self._tokens_max = settings.token_max
        self._chunk_size = settings.chunk_size
        self._semaphore = asyncio.Semaphore(settings.max_concurrent_batches)
        self._credential = DefaultAzureCredential()
        self._client = AsyncOpenAI(
            base_url=self._endpoint,
            api_key=get_bearer_token_provider(
                self._credential, "https://ai.azure.com/.default"
            ),
        )

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(self, *args) -> None:
        await self._credential.close()
        await self._client.close()

    async def ask(
        self,
        messages: list[Any],
    ) -> AsyncIterator[str]:
        stream = await self._client.chat.completions.create(
            model=self._llm_model,
            messages=messages,
            max_tokens=self._tokens_max,
            stream=True,
        )
        async for chunk in stream:
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta.content
            if delta:
                yield delta

    async def embed(self, chunks: list[str]) -> list[EmbeddingVector]:
        batches = batched(chunks, self._chunk_size)
        results = await asyncio.gather(
            *(self._embed_batch(list(batch)) for batch in batches)
        )

        return [vector for batch_result in results for vector in batch_result]

    async def _embed_batch(self, batch: list[str]) -> list[EmbeddingVector]:
        async with self._semaphore:
            result = await self._client.embeddings.create(
                model=self._embedding_model, input=batch
            )

            return [item.embedding for item in result.data]
