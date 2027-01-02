from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.rag.generator import DEFAULT_GEMINI_MODEL
from backend.rag.pipeline import KapalkundalaRAGPipeline


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=1000)
    top_k: int = Field(default=5, ge=1, le=20)
    max_chunks: int = Field(default=3, ge=1, le=10)
    max_chars: int = Field(default=3500, ge=500, le=20000)
    volume_number: int | None = Field(default=None, ge=1, le=4)


class ChatResponse(BaseModel):
    question: str
    answer: str
    model: str
    distance_metric: str
    sources: list[dict[str, Any]]
    included_chunk_ids: list[str]
    usage: dict[str, int | None]


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.pipeline = KapalkundalaRAGPipeline(default_top_k=5)
    yield


app = FastAPI(title="BanglaBook AI — Kapalkundala RAG", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health(request: Any = None) -> dict[str, str]:
    pipeline: KapalkundalaRAGPipeline = app.state.pipeline
    return {
        "status": "ok",
        "collection": pipeline.retriever.collection_name,
        "model": DEFAULT_GEMINI_MODEL,
    }


@app.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest) -> ChatResponse:
    pipeline: KapalkundalaRAGPipeline = app.state.pipeline
    try:
        result = pipeline.ask(
            question=payload.question,
            top_k=payload.top_k,
            max_chunks=payload.max_chunks,
            max_chars=payload.max_chars,
            volume_number=payload.volume_number,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"RAG pipeline error: {exc}") from exc

    data = result.to_dict()
    return ChatResponse(
        question=data["question"],
        answer=data["answer"],
        model=data["model"],
        distance_metric=data["distance_metric"],
        sources=data["sources"],
        included_chunk_ids=data["included_chunk_ids"],
        usage=data["usage"],
    )