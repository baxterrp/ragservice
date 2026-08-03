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
    search_provider: AzureSearchProvider = Depends(get_search_provider),
):
    # get vector embedding for the prompt
    prompt_embedding = await llm_provider.embed(chunks=[request.prompt])

    # Unpack the single embedding from the list
    (embedding,) = prompt_embedding

    # search for relevant chunks in Azure Search
    search_result = await search_provider.search(
        vector=embedding,
        k=5,
        search_text=request.prompt if request.hybrid else None,
    )

    indexed_prompts = [
        f"[{index}] [source: {item.source}] [context: {item.text}]" for index, item in enumerate(search_result, start=1)
    ]
    messages = [
        {
            "role": "system",
            "content": (
                "Answer only using the numbered context below. "
                "Cite every chunk number that contributed any fact in your answer, not just the primary one "
                "If the answer isn't in the provided context, say so explicitly rather than guessing."
            ),
        },
        {
            "role": "user",
            "content": f"{'\n\n'.join(indexed_prompts)}\n\nQuestion: {request.prompt}",
        },
    ]

    answer = await llm_provider.ask(messages=messages)
    cited_chunks = (
        [
            contracts.CitedChunk(
                text=search_result[index - 1].text,
                source=search_result[index - 1].source,
                score=search_result[index - 1].score,
            )
            for index in answer.cited_chunks
        ]
        if answer and answer.cited_chunks
        else None
    )

    return contracts.AnswerResponse(
        answer=answer.answer if answer else "No answer generated.",
        cited_chunks=cited_chunks,
    )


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
