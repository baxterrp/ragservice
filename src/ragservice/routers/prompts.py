import asyncio
from dataclasses import dataclass

from fastapi import APIRouter, status

router = APIRouter(prefix="/prompt", tags=["llm", "messages"])

@router.post("", status_code=status.HTTP_200_OK)
async def ask(request: QuestionRequest):
    await asyncio.sleep(.1)
    return AnswerResponse("good prompt!")

@dataclass
class QuestionRequest:
    prompt: str

@dataclass
class AnswerResponse:
    answer: str