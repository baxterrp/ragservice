import os
from functools import lru_cache
from typing import Any, Self

from azure.identity.aio import DefaultAzureCredential, get_bearer_token_provider
from fastapi import Request
from openai import AsyncOpenAI
from openai.types.chat import (
    ChatCompletion,
)
from pydantic_settings import BaseSettings, SettingsConfigDict


def get_provider(request: Request) -> AzureLLMProvider:
    return request.app.state.provider


class AzureLLMProviderSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")
    endpoint: str
    model: str
    token_max: int


@lru_cache
def get_azure_llm_provider_settings() -> AzureLLMProviderSettings:
    return AzureLLMProviderSettings()  # pyright: ignore[reportCallIssue]


class AzureLLMProvider:
    def __init__(self, settings: AzureLLMProviderSettings):
        self._endpoint = settings.endpoint
        self._model = settings.model
        self._tokens_max = settings.token_max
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
        tools: list[Any],
    ) -> ChatCompletion:
        return await self._client.chat.completions.create(
            model=self._model,
            messages=messages,
            stream=False,
            tools=tools,
            max_tokens=self._tokens_max,
        )
