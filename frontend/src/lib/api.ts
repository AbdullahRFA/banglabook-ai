export interface SourceItem {
  source_number: number;
  chunk_id: string;
  volume: string;
  chapter: string;
  source_title: string;
  source_url: string;
  distance: number;
  rank: number;
}

export interface ChatApiResponse {
  question: string;
  answer: string;
  model: string;
  distance_metric: string;
  sources: SourceItem[];
  included_chunk_ids: string[];
  usage: Record<string, number | null>;
}

export interface ChatRequestPayload {
  question: string;
  top_k?: number;
  max_chunks?: number;
  max_chars?: number;
  volume_number?: number | null;
}

const API_BASE = (
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8000"
).replace(/\/+$/, "");

export async function sendChatQuestion(
  payload: ChatRequestPayload,
  signal?: AbortSignal
): Promise<ChatApiResponse> {
  const res = await fetch(`${API_BASE}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    signal,
    body: JSON.stringify({
      question: payload.question,
      top_k: payload.top_k ?? 5,
      max_chunks: payload.max_chunks ?? 3,
      max_chars: payload.max_chars ?? 3500,
      volume_number: payload.volume_number ?? null,
    }),
  });

  if (!res.ok) {
    let detail = await res.text();
    try {
      const parsed = JSON.parse(detail) as { detail?: string };
      if (parsed.detail) detail = parsed.detail;
    } catch {
      // keep raw text
    }
    throw new Error(`API ত্রুটি (${res.status}): ${detail}`);
  }

  return (await res.json()) as ChatApiResponse;
}