from contextlib import asynccontextmanager

from fastapi import FastAPI

from ragservice.providers.azure_llm_provider import (
    AzureLLMProvider,
    get_azure_llm_provider_settings,
)
from ragservice.providers.chunk_store import ChunkStore
from ragservice.routers import health, prompts


@asynccontextmanager
async def lifespan(app: FastAPI):
    azure_settings = get_azure_llm_provider_settings()
    async with AzureLLMProvider(azure_settings) as provider:
        app.state.provider = provider
        app.state.chunk_store = ChunkStore()
        yield


app = FastAPI(lifespan=lifespan)
app.include_router(health.router)
app.include_router(prompts.router)
