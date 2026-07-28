import asyncio
from dataclasses import dataclass

from fastapi import APIRouter

router = APIRouter(prefix="/health", tags=["health_check"])


@router.get("/")
async def get_health():
    await asyncio.sleep(.1)
    return HealthResponse("healthy")


@dataclass
class HealthResponse:
    status: str
