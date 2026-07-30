from collections.abc import Iterator


def chunk_lines(lines: Iterator[str], chunk_size: int) -> Iterator[str]:
    chunks = []
    for line in lines:
        chunks.extend(line.split())
        if len(chunks) >= chunk_size:
            yield " ".join(chunks[:chunk_size])
            chunks = chunks[chunk_size:]
    if chunks:
        yield " ".join(chunks)
