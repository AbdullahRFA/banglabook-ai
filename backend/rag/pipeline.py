from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from backend.rag.context_builder import (
    DEFAULT_MAX_CHUNKS,
    DEFAULT_MAX_CONTEXT_CHARS,
    BuiltContext,
    SourceCitation,
    build_context,
)
from backend.rag.generator import DEFAULT_GEMINI_MODEL, GeminiGenerator, GenerationResult
from backend.rag.retriever import DEFAULT_TOP_K, KapalkundalaRetriever, RetrievedChunk


@dataclass(frozen=True)
class RAGResponse:
    question: str
    answer: str
    model: str
    distance_metric: str
    sources: list[SourceCitation]
    included_chunk_ids: list[str]
    retrieved_chunks: list[RetrievedChunk]
    usage: dict[str, int | None]

    def to_dict(self) -> dict[str, Any]:
        return {
            "question": self.question,
            "answer": self.answer,
            "model": self.model,
            "distance_metric": self.distance_metric,
            "sources": [s.to_dict() for s in self.sources],
            "included_chunk_ids": self.included_chunk_ids,
            "retrieved_chunks": [c.to_dict() for c in self.retrieved_chunks],
            "usage": self.usage,
        }


class KapalkundalaRAGPipeline:
    """End-to-end RAG orchestrator combining retrieval, context building, and generation."""

    def __init__(
        self,
        retriever: KapalkundalaRetriever | None = None,
        generator: GeminiGenerator | None = None,
        default_top_k: int = DEFAULT_TOP_K,
        default_max_chunks: int = DEFAULT_MAX_CHUNKS,
        default_max_chars: int = DEFAULT_MAX_CONTEXT_CHARS,
    ) -> None:
        self.retriever = retriever or KapalkundalaRetriever(top_k=default_top_k)
        self.generator = generator or GeminiGenerator(model_name=DEFAULT_GEMINI_MODEL)
        self.default_top_k = default_top_k
        self.default_max_chunks = default_max_chunks
        self.default_max_chars = default_max_chars

    def ask(
        self,
        question: str,
        top_k: int | None = None,
        max_chunks: int | None = None,
        max_chars: int | None = None,
        volume_number: int | None = None,
    ) -> RAGResponse:
        cleaned_question = question.strip()
        if not cleaned_question:
            raise ValueError("Question must not be empty.")

        retrieved = self.retriever.retrieve(
            query=cleaned_question,
            top_k=top_k if top_k is not None else self.default_top_k,
            volume_number=volume_number,
        )

        built: BuiltContext = build_context(
            chunks=retrieved,
            max_chunks=max_chunks if max_chunks is not None else self.default_max_chunks,
            max_chars=max_chars if max_chars is not None else self.default_max_chars,
        )

        if not built.context_text:
            return RAGResponse(
                question=cleaned_question,
                answer="দুঃখিত, এই প্রশ্নের সাথে সম্পর্কিত কোনো অংশ ভেক্টর ডাটাবেসে পাওয়া যায়নি।",
                model=self.generator.model_name,
                distance_metric=self.retriever.distance_metric,
                sources=[],
                included_chunk_ids=[],
                retrieved_chunks=[],
                usage={},
            )

        generation: GenerationResult = self.generator.generate(
            question=cleaned_question,
            context_text=built.context_text,
        )

        return RAGResponse(
            question=cleaned_question,
            answer=generation.answer,
            model=generation.model,
            distance_metric=self.retriever.distance_metric,
            sources=built.sources,
            included_chunk_ids=built.included_chunk_ids,
            retrieved_chunks=retrieved,
            usage=generation.usage,
        )


if __name__ == "__main__":
    pipeline = KapalkundalaRAGPipeline(default_top_k=5)
    question = "কাপালিক কপালকুণ্ডলাকে কোথায় পেয়েছিলেন?"
    response = pipeline.ask(question, max_chunks=3, max_chars=3500)

    print("Model:", response.model)
    print("Metric:", response.distance_metric)
    print("Included chunks:", response.included_chunk_ids)
    print("Usage:", response.usage)
    print("\nAnswer:\n", response.answer)
    print("\nSources:")
    for src in response.sources:
        print(
            f"  - [Source {src.source_number}] {src.chunk_id} "
            f"({src.volume} - {src.chapter}, dist={src.distance:.6f})"
        )