import asyncio

from fastapi import APIRouter, Depends, File, Form, UploadFile, status

from ragservice.chunking import chunk_lines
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


# POST /ingest accepting text documents with metadata:
@router.post("/ingest")
async def upload_file(file: UploadFile = File(...), source: str = Form(...)):
    raw_file = await file.read()
    file_text = raw_file.decode("utf-8")
    lines = iter(file_text.splitlines())
    chunks = list(chunk_lines(lines, 10))

    return {"filename": file.filename, "source": source, "chunks": len(chunks)}
