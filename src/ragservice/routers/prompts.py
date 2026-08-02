import asyncio
import hashlib

from fastapi import APIRouter, Depends, File, Form, UploadFile, status

from ragservice.chunking import chunk_lines
from ragservice.providers.azure_llm_provider import AzureLLMProvider, get_llm_provider
from ragservice.providers.azure_search_provider import (
    AzureSearchProvider,
    get_search_provider,
)
from ragservice.schemas import contracts

router = APIRouter(tags=["llm", "messages"])


@router.post(
    "/ask", status_code=status.HTTP_200_OK, response_model=contracts.AnswerResponse
)
async def ask(
    request: contracts.QuestionRequest,
    llm_provider: AzureLLMProvider = Depends(get_llm_provider),
    search_provider: AzureSearchProvider = Depends(get_search_provider)
):
    prompt_embedding = await llm_provider.embed(chunks=[request.prompt])
    (embedding,) = prompt_embedding  # Unpack the single embedding from the list
    result = await search_provider.search(vector=embedding, k=5)

    for r in result:
        print(r.text)

    return contracts.AnswerResponse(answer="you guessed it, this is a stub response for now")


# POST /ingest accepting text documents with metadata:
@router.post("/ingest", status_code=status.HTTP_200_OK)
async def upload_file(
    file: UploadFile = File(...),
    source: str = Form(...),
    llm_provider: AzureLLMProvider = Depends(get_llm_provider),
    search_provider: AzureSearchProvider = Depends(get_search_provider),
):

    # chunk file
    raw_file = await file.read()
    file_text = raw_file.decode("utf-8")
    lines = iter(file_text.splitlines())
    chunks = list(chunk_lines(lines, 10))

    # get file embedding
    embedding = await llm_provider.embed(chunks=chunks)

    # combine and save chunks and embeddings as ChunkRecord objects
    mapped_embedded_chunks = list(zip(chunks, embedding, strict=True))
    document_hash = hashlib.sha256(raw_file).hexdigest()

    chunk_records = [
        contracts.ChunkRecord(
            id=hashlib.sha256(f"{document_hash}{offset}".encode()).hexdigest(),
            document_hash=document_hash,
            text=text,
            source=source,
            embedding=vector,
        )
        for (offset, (text, vector)) in enumerate(mapped_embedded_chunks)
    ]

    # upload to Azure Search
    await search_provider.upload(chunk_records)

    return {"chunks": len(chunk_records), "document_hash": document_hash}
