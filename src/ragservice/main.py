from fastapi import FastAPI

from ragservice.routers import health

app = FastAPI()
app.include_router(health.router)
