from dataclasses import dataclass

from pydantic import BaseModel


class QuestionRequest(BaseModel):
    prompt: str


class AnswerResponse(BaseModel):
    answer: str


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
