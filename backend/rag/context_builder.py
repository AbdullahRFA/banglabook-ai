from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from backend.rag.retriever import RetrievedChunk

DEFAULT_MAX_CONTEXT_CHARS = 9000
DEFAULT_MAX_CHUNKS = 5


@dataclass(frozen=True)
class SourceCitation:
    source_number: int
    chunk_id: str
    volume: str
    chapter: str
    source_title: str
    source_url: str
    distance: float
    rank: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class BuiltContext:
    context_text: str
    sources: list[SourceCitation]
    included_chunk_ids: list[str]
    total_chars: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "context_text": self.context_text,
            "sources": [s.to_dict() for s in self.sources],
            "included_chunk_ids": self.included_chunk_ids,
            "total_chars": self.total_chars,
        }


def build_context(
    chunks: list[RetrievedChunk],
    max_chunks: int = DEFAULT_MAX_CHUNKS,
    max_chars: int = DEFAULT_MAX_CONTEXT_CHARS,
) -> BuiltContext:
    """Format retrieved chunks into a deduplicated, budget-aware RAG context."""
    seen_ids: set[str] = set()
    blocks: list[str] = []
    sources: list[SourceCitation] = []
    included_ids: list[str] = []
    current_chars = 0

    for chunk in chunks:
        if len(sources) >= max_chunks:
            break
        if chunk.chunk_id in seen_ids:
            continue

        source_num = len(sources) + 1
        header = (
            f"[Source {source_num} | {chunk.chunk_id} | "
            f"{chunk.volume} - {chunk.chapter}]"
        )
        body = chunk.text.strip()
        block = f"{header}\n{body}"

        separator_len = 2 if blocks else 0
        projected_len = current_chars + separator_len + len(block)

        if blocks and projected_len > max_chars:
            break

        # If even the first block exceeds max_chars, truncate cleanly to fit budget
        if not blocks and len(block) > max_chars:
            allowed_body = max(0, max_chars - len(header) - 4)
            block = f"{header}\n{body[:allowed_body]}..."

        seen_ids.add(chunk.chunk_id)
        blocks.append(block)
        included_ids.append(chunk.chunk_id)
        current_chars += separator_len + len(block)

        sources.append(
            SourceCitation(
                source_number=source_num,
                chunk_id=chunk.chunk_id,
                volume=chunk.volume,
                chapter=chunk.chapter,
                source_title=chunk.source_title,
                source_url=chunk.source_url,
                distance=chunk.distance,
                rank=chunk.rank,
            )
        )

    context_text = "\n\n".join(blocks)
    return BuiltContext(
        context_text=context_text,
        sources=sources,
        included_chunk_ids=included_ids,
        total_chars=len(context_text),
    )


if __name__ == "__main__":
    from backend.rag.retriever import KapalkundalaRetriever

    retriever = KapalkundalaRetriever(top_k=5)
    query = "কাপালিক কপালকুণ্ডলাকে কোথায় পেয়েছিলেন?"
    chunks = retriever.retrieve(query)
    built = build_context(chunks, max_chunks=3, max_chars=2500)

    print(f"Included chunks: {built.included_chunk_ids}")
    print(f"Total chars: {built.total_chars}\n")
    print(built.context_text)