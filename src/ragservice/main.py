from contextlib import asynccontextmanager

from fastapi import FastAPI

from ragservice.providers.azure_llm_provider import (
    AzureLLMProvider,
    get_azure_llm_provider_settings,
)
from ragservice.routers import health, prompts


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_azure_llm_provider_settings()
    async with AzureLLMProvider(settings) as provider:
        app.state.provider = provider
        yield


app = FastAPI(lifespan=lifespan)
app.include_router(health.router)
app.include_router(prompts.router)
