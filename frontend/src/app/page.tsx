"use client";

import { FormEvent, KeyboardEvent, useEffect, useRef, useState } from "react";
import { ChatApiResponse, sendChatQuestion } from "@/lib/api";

interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  text: string;
  createdAt: string;
  meta?: Omit<ChatApiResponse, "question" | "answer">;
  isError?: boolean;
}

const SAMPLE_QUESTIONS = [
  "কপালিক কপালকুণ্ডলাকে কোথায় পেয়েছিলেন?",
  "নবকুমার কীভাবে সমুদ্রতীরে পথ হারিয়েছিলেন?",
  "কপালকুণ্ডলার চরিত্রের প্রধান বৈশিষ্ট্য কী?",
];

function formatTime(): string {
  return new Date().toLocaleTimeString("bn-BD", {
    hour: "2-digit",
    minute: "2-digit",
  });
}

export default function ChatPage() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [volumeNumber, setVolumeNumber] = useState<string>("");
  const [topK, setTopK] = useState<number>(5);
  const [maxChunks, setMaxChunks] = useState<number>(3);
  const [showSettings, setShowSettings] = useState<boolean>(false);
  const [loading, setLoading] = useState<boolean>(false);
  const [copiedId, setCopiedId] = useState<string | null>(null);

  const bottomRef = useRef<HTMLDivElement | null>(null);
  const abortRef = useRef<AbortController | null>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  async function submitQuestion(rawQuestion: string) {
    const question = rawQuestion.trim();
    if (!question || loading) return;

    const userMsg: ChatMessage = {
      id: `u-${Date.now()}`,
      role: "user",
      text: question,
      createdAt: formatTime(),
    };

    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setLoading(true);

    const controller = new AbortController();
    abortRef.current = controller;

    try {
      const data = await sendChatQuestion(
        {
          question,
          top_k: topK,
          max_chunks: maxChunks,
          max_chars: 3500,
          volume_number: volumeNumber ? Number(volumeNumber) : null,
        },
        controller.signal
      );

      const assistantMsg: ChatMessage = {
        id: `a-${Date.now()}`,
        role: "assistant",
        text: data.answer,
        createdAt: formatTime(),
        meta: {
          model: data.model,
          distance_metric: data.distance_metric,
          sources: data.sources,
          included_chunk_ids: data.included_chunk_ids,
          usage: data.usage,
        },
      };

      setMessages((prev) => [...prev, assistantMsg]);
    } catch (err) {
      if ((err as Error).name === "AbortError") return;

      const errorText =
        err instanceof Error ? err.message : "সার্ভারের সাথে সংযোগ করা যায়নি।";

      setMessages((prev) => [
        ...prev,
        {
          id: `e-${Date.now()}`,
          role: "assistant",
          text: errorText,
          createdAt: formatTime(),
          isError: true,
        },
      ]);
    } finally {
      setLoading(false);
      abortRef.current = null;
    }
  }

  function handleFormSubmit(e: FormEvent) {
    e.preventDefault();
    void submitQuestion(input);
  }

  function handleKeyDown(e: KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      void submitQuestion(input);
    }
  }

  function handleNewChat() {
    abortRef.current?.abort();
    setLoading(false);
    setMessages([]);
  }

  async function handleCopy(id: string, text: string) {
    try {
      await navigator.clipboard.writeText(text);
      setCopiedId(id);
      setTimeout(() => setCopiedId((prev) => (prev === id ? null : prev)), 1500);
    } catch {
      // ignore clipboard errors
    }
  }

  return (
    <div className="flex h-screen flex-col bg-neutral-950 text-neutral-100">
      {/* Top Bar */}
      <header className="border-b border-neutral-800 bg-neutral-900/80 backdrop-blur">
        <div className="mx-auto flex max-w-4xl items-center justify-between gap-3 px-4 py-3">
          <div>
            <h1 className="text-base font-semibold sm:text-lg">
              কপালকুণ্ডলা AI চ্যাট
            </h1>
            <p className="text-xs text-neutral-400">
              বঙ্কিমচন্দ্র চট্টোপাধ্যায় (১৮৭০) • RAG + Source Citations
            </p>
          </div>

          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => setShowSettings((s) => !s)}
              className="rounded-lg border border-neutral-700 bg-neutral-950 px-3 py-1.5 text-xs text-neutral-200 hover:bg-neutral-800"
            >
              সেটিংস
            </button>
            <button
              type="button"
              onClick={handleNewChat}
              className="rounded-lg border border-neutral-700 bg-neutral-950 px-3 py-1.5 text-xs text-neutral-200 hover:bg-neutral-800"
            >
              নতুন চ্যাট
            </button>
          </div>
        </div>

        {showSettings && (
          <div className="border-t border-neutral-800 bg-neutral-950/90">
            <div className="mx-auto flex max-w-4xl flex-wrap items-center gap-4 px-4 py-3 text-xs">
              <label className="flex items-center gap-2 text-neutral-300">
                খণ্ড:
                <select
                  value={volumeNumber}
                  onChange={(e) => setVolumeNumber(e.target.value)}
                  className="rounded-md border border-neutral-700 bg-neutral-900 px-2.5 py-1.5 text-neutral-100"
                >
                  <option value="">সব খণ্ড</option>
                  <option value="1">প্রথম খণ্ড</option>
                  <option value="2">দ্বিতীয় খণ্ড</option>
                  <option value="3">তৃতীয় খণ্ড</option>
                  <option value="4">চতুর্থ খণ্ড</option>
                </select>
              </label>

              <label className="flex items-center gap-2 text-neutral-300">
                Top-K:
                <input
                  type="number"
                  min={1}
                  max={15}
                  value={topK}
                  onChange={(e) => setTopK(Number(e.target.value) || 5)}
                  className="w-16 rounded-md border border-neutral-700 bg-neutral-900 px-2 py-1 text-neutral-100"
                />
              </label>

              <label className="flex items-center gap-2 text-neutral-300">
                Max Chunks:
                <input
                  type="number"
                  min={1}
                  max={8}
                  value={maxChunks}
                  onChange={(e) => setMaxChunks(Number(e.target.value) || 3)}
                  className="w-16 rounded-md border border-neutral-700 bg-neutral-900 px-2 py-1 text-neutral-100"
                />
              </label>
            </div>
          </div>
        )}
      </header>

      {/* Messages Area */}
      <main className="flex-1 overflow-y-auto px-4 py-6">
        <div className="mx-auto max-w-4xl space-y-5">
          {messages.length === 0 ? (
            <div className="rounded-2xl border border-neutral-800 bg-neutral-900/60 p-6 text-center space-y-4">
              <div className="space-y-1">
                <h2 className="text-lg font-medium text-neutral-100">
                  উপন্যাস নিয়ে প্রশ্ন করুন
                </h2>
                <p className="text-sm text-neutral-400">
                  প্রতিটি উত্তরের সাথে প্রাসঙ্গিক পরিচ্ছেদ ও Wikisource সোর্স দেখানো হবে।
                </p>
              </div>

              <div className="flex flex-wrap justify-center gap-2">
                {SAMPLE_QUESTIONS.map((q) => (
                  <button
                    key={q}
                    type="button"
                    onClick={() => void submitQuestion(q)}
                    className="rounded-full border border-neutral-700 bg-neutral-950 px-3.5 py-1.5 text-xs text-neutral-200 hover:border-neutral-500 hover:bg-neutral-800"
                  >
                    {q}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            messages.map((msg) => (
              <div
                key={msg.id}
                className={`flex ${
                  msg.role === "user" ? "justify-end" : "justify-start"
                }`}
              >
                <div
                  className={`max-w-[88%] rounded-2xl px-4 py-3 text-sm sm:max-w-[80%] ${
                    msg.role === "user"
                      ? "bg-sky-600 text-white"
                      : msg.isError
                      ? "border border-red-800/70 bg-red-950/50 text-red-200"
                      : "border border-neutral-800 bg-neutral-900 text-neutral-100 space-y-3"
                  }`}
                >
                  <div className="flex items-center justify-between gap-4 text-[11px] opacity-75">
                    <span>{msg.role === "user" ? "আপনি" : "কপালকুণ্ডলা AI"}</span>
                    <div className="flex items-center gap-2">
                      <span>{msg.createdAt}</span>
                      {msg.role === "assistant" && !msg.isError && (
                        <button
                          type="button"
                          onClick={() => void handleCopy(msg.id, msg.text)}
                          className="rounded px-1.5 py-0.5 hover:bg-neutral-800"
                        >
                          {copiedId === msg.id ? "কপি হয়েছে" : "কপি"}
                        </button>
                      )}
                    </div>
                  </div>

                  <p className="whitespace-pre-line leading-relaxed">{msg.text}</p>

                  {msg.meta && (
                    <div className="space-y-2 border-t border-neutral-800 pt-2.5">
                      <div className="flex flex-wrap items-center justify-between gap-2 text-[11px] text-neutral-400">
                        <span>মডেল: {msg.meta.model}</span>
                        <span>
                          টোকেন: {msg.meta.usage.total_tokens ?? "—"}
                        </span>
                      </div>

                      {msg.meta.sources.length > 0 && (
                        <div className="grid gap-2 sm:grid-cols-2">
                          {msg.meta.sources.map((src) => (
                            <div
                              key={`${msg.id}-${src.chunk_id}`}
                              className="rounded-xl border border-neutral-800 bg-neutral-950/80 p-2.5 text-xs space-y-1"
                            >
                              <div className="flex items-center justify-between gap-2">
                                <span className="font-medium text-neutral-200">
                                  [Source {src.source_number}] {src.volume} —{" "}
                                  {src.chapter}
                                </span>
                                <span className="text-[11px] text-neutral-400">
                                  {src.distance.toFixed(3)}
                                </span>
                              </div>
                              <div className="flex items-center justify-between text-[11px] text-neutral-500">
                                <span>{src.chunk_id}</span>
                                {src.source_url && (
                                  <a
                                    href={src.source_url}
                                    target="_blank"
                                    rel="noreferrer"
                                    className="text-sky-400 hover:underline"
                                  >
                                    Wikisource ↗
                                  </a>
                                )}
                              </div>
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  )}
                </div>
              </div>
            ))
          )}

          {loading && (
            <div className="flex justify-start">
              <div className="rounded-2xl border border-neutral-800 bg-neutral-900 px-4 py-3 text-sm text-neutral-400">
                উপন্যাস থেকে প্রাসঙ্গিক অংশ খুঁজে উত্তর তৈরি হচ্ছে...
              </div>
            </div>
          )}

          <div ref={bottomRef} />
        </div>
      </main>

      {/* Composer */}
      <footer className="border-t border-neutral-800 bg-neutral-900/90 px-4 py-3">
        <form
          onSubmit={handleFormSubmit}
          className="mx-auto flex max-w-4xl items-end gap-2"
        >
          <textarea
            rows={2}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="প্রশ্ন লেখো... (Enter পাঠাতে, Shift+Enter নতুন লাইন)"
            className="flex-1 resize-none rounded-xl border border-neutral-700 bg-neutral-950 px-3.5 py-2.5 text-sm text-neutral-100 placeholder:text-neutral-500 focus:border-sky-500 focus:outline-none"
          />
          <button
            type="submit"
            disabled={loading || !input.trim()}
            className="rounded-xl bg-sky-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-sky-500 disabled:cursor-not-allowed disabled:opacity-50"
          >
            পাঠাও
          </button>
        </form>
      </footer>
    </div>
  );
}