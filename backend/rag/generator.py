from __future__ import annotations

from dotenv import load_dotenv

load_dotenv()

import os
from dataclasses import dataclass
from typing import Any

from google import genai
from google.genai import types

from backend.rag.prompts import SYSTEM_PROMPT, build_rag_prompt

DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"


@dataclass(frozen=True)
class GenerationResult:
    answer: str
    model: str
    usage: dict[str, int | None]


class GeminiGenerator:
    """Wrapper around the Google GenAI SDK for grounded RAG responses."""

    def __init__(
        self,
        model_name: str = DEFAULT_GEMINI_MODEL,
        api_key: str | None = None,
        temperature: float = 0.2,
        max_output_tokens: int = 1024,
    ) -> None:
        resolved_key = (
            api_key
            or os.getenv("GEMINI_API_KEY")
            or os.getenv("GOOGLE_API_KEY")
        )
        if not resolved_key:
            raise ValueError(
                "Missing Gemini API key. Set GEMINI_API_KEY (or GOOGLE_API_KEY) in your environment."
            )

        self.model_name = model_name
        self.temperature = temperature
        self.max_output_tokens = max_output_tokens
        self.client = genai.Client(api_key=resolved_key)

    def generate(self, question: str, context_text: str) -> GenerationResult:
        user_prompt = build_rag_prompt(question=question, context_text=context_text)

        response = self.client.models.generate_content(
            model=self.model_name,
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=self.temperature,
                max_output_tokens=self.max_output_tokens,
            ),
        )

        answer_text = (response.text or "").strip()
        if not answer_text:
            answer_text = "দুঃখিত, প্রদত্ত অংশ থেকে উত্তর তৈরি করা সম্ভব হয়নি।"

        usage_meta = getattr(response, "usage_metadata", None)
        usage: dict[str, int | None] = {
            "prompt_tokens": getattr(usage_meta, "prompt_token_count", None),
            "candidates_tokens": getattr(usage_meta, "candidates_token_count", None),
            "total_tokens": getattr(usage_meta, "total_token_count", None),
        }

        return GenerationResult(
            answer=answer_text,
            model=self.model_name,
            usage=usage,
        )


def serialize_usage(usage: dict[str, int | None]) -> dict[str, Any]:
    return {k: v for k, v in usage.items() if v is not None}


if __name__ == "__main__":
    sample_context = (
        "[Source 1 | v1_c6_chunk_006 | প্রথম খণ্ড - ষষ্ঠ পরিচ্ছেদ]\n"
        "কিয়দ্দূর গমন করিয়া সম্মুখে এক মৃৎপ্রাচীরবিশিষ্ট কুটীর দেখিতে পাইলেন। "
        "ইহার পশ্চাতেই সিকতাময় সমুদ্রতীর।"
    )
    gen = GeminiGenerator()
    result = gen.generate(
        question="কাপালিক কপালকুণ্ডলাকে কোথায় পেয়েছিলেন?",
        context_text=sample_context,
    )
    print("Model:", result.model)
    print("Usage:", result.usage)
    print("\nAnswer:\n", result.answer)