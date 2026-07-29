import asyncio
from dataclasses import dataclass

from fastapi import APIRouter

router = APIRouter(prefix="/health", tags=["health_check"])


@router.get("/")
async def get_health():
    await asyncio.sleep(0.1)
    return HealthResponse("healthy", 200)


@dataclass
class HealthResponse:
    status: str
    code: int
