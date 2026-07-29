import asyncio

from fastapi import APIRouter, Depends, UploadFile, status

from ragservice.providers.azure_llm_provider import AzureLLMProvider, get_provider
from ragservice.schemas import contracts

router = APIRouter(prefix="/ask", tags=["llm", "messages"])


@router.post(
    "", status_code=status.HTTP_200_OK, response_model=contracts.AnswerResponse
)
async def ask(
    request: contracts.QuestionRequest,
    provider: AzureLLMProvider = Depends(get_provider),
):
    await asyncio.sleep(0.1)
    return contracts.AnswerResponse(answer=f"good prompt! - {request.prompt}")

@router.post("/ingest")
async def upload_file(file: UploadFile):
    return { "filename": file.filename }