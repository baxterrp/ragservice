from pydantic import BaseModel


class QuestionRequest(BaseModel):
    prompt: str


class AnswerResponse(BaseModel):
    answer: str


type EmbeddingVector = list[float]
