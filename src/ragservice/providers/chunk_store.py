from dataclasses import dataclass

from fastapi import Request

from ragservice.schemas.contracts import EmbeddingVector


@dataclass
class ChunkRecord:
    id: str
    document_hash: str
    text: str
    source: str
    embedding: EmbeddingVector


class ChunkStore:
    def __init__(self):
        self._chunks: list[ChunkRecord] = []

    def add(self, records: list[ChunkRecord]) -> None:
        self._chunks.extend(records)

    def __len__(self) -> int:
        return len(self._chunks)


def get_chunk_store(request: Request) -> ChunkStore:
    return request.app.state.chunk_store
