from dataclasses import dataclass

from pydantic import BaseModel


class QuestionRequest(BaseModel):
    prompt: str
    hybrid: bool = False


class CitedPromptResponse(BaseModel):
    answer: str
    cited_chunks: list[int]


class CitedChunk(BaseModel):
    text: str
    source: str
    score: float


class AnswerResponse(BaseModel):
    answer: str
    cited_chunks: list[CitedChunk] | None = None


type EmbeddingVector = list[float]


@dataclass
class ChunkRecord:
    id: str
    document_hash: str
    text: str
    source: str
    embedding: EmbeddingVector


@dataclass
class EmbeddingSearchResult:
    text: str
    source: str
    score: float
