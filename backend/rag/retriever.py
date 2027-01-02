from __future__ import annotations

from dataclasses import asdict, dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import torch
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

DEFAULT_VECTOR_DB_PATH = "backend/data/vectorstore"
DEFAULT_COLLECTION_NAME = "kapalkundala_book"
DEFAULT_MODEL_NAME = "BAAI/bge-m3"
DEFAULT_TOP_K = 6


@dataclass(frozen=True)
class RetrievedChunk:
    rank: int
    chunk_id: str
    distance: float
    text: str
    volume: str
    chapter: str
    volume_number: int | None
    chapter_number: int | None
    chunk_index: int | None
    source_title: str
    source_url: str
    book_title: str
    author: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def get_device() -> str:
    """Select Apple Silicon MPS when available, otherwise CPU."""
    if torch.backends.mps.is_available():
        return "mps"
    return "cpu"


@lru_cache(maxsize=2)
def load_embedding_model(
    model_name: str = DEFAULT_MODEL_NAME,
    batch_size: int = 8,
) -> HuggingFaceEmbeddings:
    """Load and cache the HuggingFace embedding model for reuse across requests."""
    device = get_device()
    return HuggingFaceEmbeddings(
        model_name=model_name,
        model_kwargs={"device": device},
        encode_kwargs={
            "normalize_embeddings": True,
            "batch_size": batch_size,
        },
    )


class KapalkundalaRetriever:
    """Reusable retriever over the persisted ChromaDB collection."""

    def __init__(
        self,
        vector_db_path: str | Path = DEFAULT_VECTOR_DB_PATH,
        collection_name: str = DEFAULT_COLLECTION_NAME,
        model_name: str = DEFAULT_MODEL_NAME,
        top_k: int = DEFAULT_TOP_K,
        max_distance: float | None = None,
        expected_vectors: int | None = 217,
        embeddings: HuggingFaceEmbeddings | None = None,
    ) -> None:
        self.vector_db_path = Path(vector_db_path)
        self.collection_name = collection_name
        self.model_name = model_name
        self.top_k = top_k
        self.max_distance = max_distance

        self.embeddings = embeddings or load_embedding_model(model_name=model_name)
        self.vectorstore = Chroma(
            collection_name=self.collection_name,
            persist_directory=str(self.vector_db_path),
            embedding_function=self.embeddings,
        )

        total_vectors = self.vectorstore._collection.count()
        if expected_vectors is not None and total_vectors != expected_vectors:
            raise ValueError(
                f"Expected {expected_vectors} vectors in '{self.collection_name}', "
                f"found {total_vectors}."
            )

    @property
    def distance_metric(self) -> str:
        metadata = self.vectorstore._collection.metadata or {}
        return str(metadata.get("hnsw:space", "l2 (default)"))

    def _build_id_lookup(self, documents: list[Any]) -> dict[tuple[Any, Any, Any], str]:
        if not documents:
            return {}

        first_meta = documents[0].metadata or {}
        if "chunk_id" in first_meta:
            return {}

        where_clauses: list[dict[str, Any]] = []
        for doc in documents:
            meta = doc.metadata or {}
            if (
                "volume_number" in meta
                and "chapter_number" in meta
                and "chunk_index" in meta
            ):
                where_clauses.append(
                    {
                        "$and": [
                            {"volume_number": meta["volume_number"]},
                            {"chapter_number": meta["chapter_number"]},
                            {"chunk_index": meta["chunk_index"]},
                        ]
                    }
                )

        if not where_clauses:
            return {}

        fetched = self.vectorstore._collection.get(
            where={"$or": where_clauses},
            include=["metadatas"],
        )

        lookup: dict[tuple[Any, Any, Any], str] = {}
        for doc_id, meta in zip(fetched.get("ids", []), fetched.get("metadatas", [])):
            meta = meta or {}
            key = (
                meta.get("volume_number"),
                meta.get("chapter_number"),
                meta.get("chunk_index"),
            )
            lookup[key] = doc_id

        return lookup

    @staticmethod
    def _resolve_chunk_id(
        metadata: dict[str, Any],
        id_lookup: dict[tuple[Any, Any, Any], str],
    ) -> str:
        if metadata.get("chunk_id"):
            return str(metadata["chunk_id"])

        key = (
            metadata.get("volume_number"),
            metadata.get("chapter_number"),
            metadata.get("chunk_index"),
        )
        if key in id_lookup:
            return id_lookup[key]

        if (
            "volume_number" in metadata
            and "chapter_number" in metadata
            and "chunk_index" in metadata
        ):
            return (
                f"v{metadata['volume_number']}"
                f"_c{metadata['chapter_number']}"
                f"_chunk_{int(metadata['chunk_index']) + 1:03d}"
            )

        return "Unknown"

    def retrieve(
        self,
        query: str,
        top_k: int | None = None,
        max_distance: float | None = None,
        volume_number: int | None = None,
    ) -> list[RetrievedChunk]:
        """Retrieve relevant Bengali novel chunks for a user query."""
        cleaned_query = query.strip()
        if not cleaned_query:
            raise ValueError("Query must not be empty.")

        k = top_k if top_k is not None else self.top_k
        threshold = max_distance if max_distance is not None else self.max_distance
        chroma_filter = {"volume_number": volume_number} if volume_number is not None else None

        raw_results = self.vectorstore.similarity_search_with_score(
            query=cleaned_query,
            k=k,
            filter=chroma_filter,
        )

        documents = [doc for doc, _ in raw_results]
        id_lookup = self._build_id_lookup(documents)

        chunks: list[RetrievedChunk] = []
        rank = 0
        for doc, distance in raw_results:
            dist = float(distance)
            if threshold is not None and dist > threshold:
                continue

            rank += 1
            meta = doc.metadata or {}
            chunk_id = self._resolve_chunk_id(meta, id_lookup)

            chunks.append(
                RetrievedChunk(
                    rank=rank,
                    chunk_id=chunk_id,
                    distance=dist,
                    text=doc.page_content,
                    volume=str(meta.get("volume", "Unknown")),
                    chapter=str(meta.get("chapter", "Unknown")),
                    volume_number=meta.get("volume_number"),
                    chapter_number=meta.get("chapter_number"),
                    chunk_index=meta.get("chunk_index"),
                    source_title=str(meta.get("source_title", "Unknown")),
                    source_url=str(meta.get("source_url", "")),
                    book_title=str(meta.get("book_title", "কপালকুণ্ডলা (বঙ্কিমচন্দ্র চট্টোপাধ্যায়, ১৮৭০)")),
                    author=str(meta.get("author", "বঙ্কিমচন্দ্র চট্টোপাধ্যায়")),
                )
            )

        return chunks


if __name__ == "__main__":
    retriever = KapalkundalaRetriever(top_k=5)
    sample_query = "কাপালিক কপালকুণ্ডলাকে কোথায় পেয়েছিলেন?"
    matches = retriever.retrieve(sample_query)

    print(f"Metric: {retriever.distance_metric}")
    print(f"Query: {sample_query}\n")
    for item in matches:
        print(
            f"[{item.rank}] {item.chunk_id} | dist={item.distance:.6f} | "
            f"{item.volume} - {item.chapter}"
        )
        print(f"    {item.text[:140]}...\n")