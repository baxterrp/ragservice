from fastapi import FastAPI

from ragservice.routers import health, prompts

app = FastAPI()
app.include_router(health.router)
app.include_router(prompts.router)
