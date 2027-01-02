# 📚 BanglaBook AI — কপালকুণ্ডলা RAG Chatbot
### End-to-End Bengali Retrieval-Augmented Generation (RAG) System for *Kapalkundala* (1870)

![Python](https://img.shields.io/badge/Python-3.11%2B-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?logo=fastapi&logoColor=white)
![Next.js](https://img.shields.io/badge/Frontend-Next.js%2016-000000?logo=next.js&logoColor=white)
![ChromaDB](https://img.shields.io/badge/Vector%20DB-ChromaDB-orange)
![Google Gemini](https://img.shields.io/badge/LLM-Gemini%203.5%20Flash%20Lite-4285F4?logo=google)
![Embeddings](https://img.shields.io/badge/Embeddings-BAAI%2Fbge--m3-yellow)
![Status](https://img.shields.io/badge/Project-Completed-success)

**BanglaBook AI** is an end-to-end Bengali Retrieval-Augmented Generation (RAG) chatbot built on Bankim Chandra Chattopadhyay's classic 1870 Bengali novel ***Kapalkundala*** (*কপালকুণ্ডলা*).

The system combines multilingual dense embeddings (`BAAI/bge-m3`), ChromaDB vector search, a grounded Bengali prompt pipeline, Google Gemini (`gemini-3.5-flash-lite`), a FastAPI backend, and a Next.js (App Router + TypeScript + Tailwind CSS) chat interface to answer questions strictly from the novel with transparent source citations and Wikisource links.

---

## 📌 Table of Contents

- [📚 BanglaBook AI — কপালকুণ্ডলা RAG Chatbot](#-banglabook-ai--কপালকুণ্ডলা-rag-chatbot)
    - [End-to-End Bengali Retrieval-Augmented Generation (RAG) System for *Kapalkundala* (1870)](#end-to-end-bengali-retrieval-augmented-generation-rag-system-for-kapalkundala-1870)
  - [📌 Table of Contents](#-table-of-contents)
  - [🎯 Project Overview](#-project-overview)
  - [❗ Problem Statement](#-problem-statement)
  - [🎯 Project Objectives](#-project-objectives)
  - [📸 UI Screenshots](#-ui-screenshots)
    - [Character Analysis with Source Citations](#character-analysis-with-source-citations)
    - [Plot Q\&A (Nabakumar's Journey)](#plot-qa-nabakumars-journey)
    - [Anti-Hallucination / Grounded Fallback](#anti-hallucination--grounded-fallback)
    - [Retrieval Settings \& Volume Filter](#retrieval-settings--volume-filter)
  - [✨ Key Features](#-key-features)
  - [🏗️ System Architecture](#️-system-architecture)
    - [Architecture Explanation](#architecture-explanation)
  - [🤖 RAG Pipeline Architecture](#-rag-pipeline-architecture)
  - [🛠️ Technology Stack](#️-technology-stack)
  - [🔄 System Workflow](#-system-workflow)
  - [🗄️ Vector Database \& Knowledge Base](#️-vector-database--knowledge-base)
  - [🔌 API Endpoints](#-api-endpoints)
    - [`GET /health`](#get-health)
    - [`POST /chat`](#post-chat)
  - [📄 Sample Output](#-sample-output)
  - [📁 Project Structure](#-project-structure)
  - [⚙️ Installation and Setup](#️-installation-and-setup)
    - [Prerequisites](#prerequisites)
    - [1. Clone the Repository](#1-clone-the-repository)
    - [2. Backend Setup](#2-backend-setup)
    - [3. Frontend Setup](#3-frontend-setup)
  - [▶️ How to Run](#️-how-to-run)
    - [Terminal 1 — FastAPI Backend](#terminal-1--fastapi-backend)
    - [Terminal 2 — Next.js Frontend](#terminal-2--nextjs-frontend)
    - [Test Individual RAG Modules](#test-individual-rag-modules)
  - [⚠️ Limitations](#️-limitations)
  - [🚀 Future Improvements](#-future-improvements)
  - [⚖️ Disclaimer](#️-disclaimer)
  - [👨‍💻 Author](#-author)
  - [⭐ Acknowledgement](#-acknowledgement)

---

## 🎯 Project Overview

Answering questions about classic Bengali literature requires both strong semantic understanding of archaic/formal Bengali (*Sadhu-bhasha*) and strict factual grounding to prevent hallucinated plot details.

**BanglaBook AI** solves this through a modular RAG architecture:

- Ingests and chunks *Kapalkundala* (1870) from Bengali Wikisource with volume and chapter metadata.
- Embeds all 217 text chunks using `BAAI/bge-m3` on Apple Silicon (MPS).
- Indexes vectors in ChromaDB (`kapalkundala_book` collection).
- Retrieves relevant passages based on semantic similarity and optional volume filtering.
- Builds a deduplicated, token-budget-aware context block with numbered source tags (`[Source 1]`, `[Source 2]`, etc.).
- Generates grounded Bengali answers via Google Gemini (`gemini-3.5-flash-lite`) that explicitly acknowledge missing information when the context is insufficient.
- Serves answers through a FastAPI backend and a modern Next.js chat UI with clickable Wikisource citations.

---

## ❗ Problem Statement

Standard general-purpose LLMs often struggle with classic Bengali novels because they may:

1. Hallucinate events, character relationships, or chapter details not present in the original text.
2. Fail to cite exact chapters or source passages for verification.
3. Mix up plotlines across different volumes of the novel.
4. Lose context or give overly verbose, ungrounded answers in Bengali.

A reliable literary RAG assistant should:

- Retrieve the most relevant passages directly from the source text.
- Enforce strict grounding rules so the model never invents facts.
- Provide verifiable source metadata (volume, chapter, chunk ID, distance score, and Wikisource URL).
- Allow users to filter searches by volume and tune retrieval parameters (`top_k`, `max_chunks`).

---

## 🎯 Project Objectives

- Build a complete, modular Bengali RAG pipeline from ingestion to UI.
- Use `BAAI/bge-m3` multilingual embeddings for high-quality Bengali semantic search.
- Store and query 217 novel chunks in ChromaDB with rich metadata.
- Implement budget-aware context construction and deduplication.
- Integrate Google GenAI SDK (`google-genai`) with `gemini-3.5-flash-lite`.
- Expose `/health` and `/chat` REST endpoints via FastAPI.
- Build a responsive Next.js 16 chat UI with sample prompts, volume filtering, copy support, and source citation cards.

---

---

## 📸 UI Screenshots

### Character Analysis with Source Citations
![Kapalkundala Character Analysis](docs/screenshots/Screenshot%202027-01-02%20at%209.19.18 AM.png)
*Query: "কপালকুণ্ডলার চরিত্রের প্রধান বৈশিষ্ট্য কী?" — Grounded Bengali response (`gemini-3.5-flash-lite`, 1024 tokens) citing Volume 4, Chapter 9 and Volume 2, Chapter 5 with L2 distance scores and Wikisource links.*

### Plot Q&A (Nabakumar's Journey)
![Nabakumar Plot Q&A](docs/screenshots/Screenshot%202027-01-02%20at%209.19.37 AM.png)
*Query: "নবকুমার কীভাবে সমুদ্রতীরে পথ হারিয়েছিলেন?" — Detailed multi-source answer (1181 tokens) combining Volume 1, Chapters 2 & 3 chunks with inline `[Source 1]` and `[Source 2]` citations.*

### Anti-Hallucination / Grounded Fallback
![Grounded Fallback Response](docs/screenshots/Screenshot%202027-01-02%20at%209.19.54 AM.png)
*Query: "কপালিক কপালকুণ্ডলাকে কোথায় পেয়েছিলেন?" — Demonstrates strict RAG grounding (1276 tokens): when retrieved context lacks the direct answer, the model clearly states it instead of hallucinating.*

### Retrieval Settings & Volume Filter
![BanglaBook AI Retrieval Settings](docs/screenshots/Screenshot%202027-01-02%20at%209.31.14 AM.png)
*Configurable retrieval controls including খণ্ড (Volume) filter, `Top-K`, and `Max Chunks`.*


---



## ✨ Key Features

| Feature | Description |
|---|---|
| Grounded Bengali RAG | Answers strictly from retrieved passages of *Kapalkundala* (1870). |
| Hallucination Guardrails | Explicitly states when retrieved context lacks enough information. |
| Multilingual Embeddings | Uses `BAAI/bge-m3` accelerated on Apple Silicon (`mps`). |
| ChromaDB Vector Search | Stores 217 indexed chunks in the `kapalkundala_book` collection. |
| Volume Filtering | Filter retrieval to specific volumes (প্রথম খণ্ড – চতুর্থ খণ্ড). |
| Source Citations | Returns `[Source N]` tags with volume, chapter, `chunk_id`, L2 distance, and Wikisource URL. |
| Budget-Aware Context | Deduplicates retrieved chunks and enforces `max_chunks` and `max_chars` limits. |
| FastAPI Backend | Exposes typed `/health` and `/chat` endpoints with CORS support. |
| Next.js 16 Chat UI | Multi-turn chat interface with sample questions, retrieval settings, and copy buttons. |

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A["User Question (Next.js Chat UI)"] --> B["POST /chat (FastAPI Backend)"]
    B --> C["KapalkundalaRAGPipeline"]

    C --> D["KapalkundalaRetriever"]
    D --> E["BAAI/bge-m3 Embeddings"]
    E --> F["ChromaDB (kapalkundala_book)"]
    F --> G["Top-K Retrieved Chunks"]

    G --> H["Context Builder (Deduplicate + Budget)"]
    H --> I["Prompt Builder (System + User Prompt)"]
    I --> J["GeminiGenerator (gemini-3.5-flash-lite)"]

    J --> K["Grounded Bengali Answer + Citations"]
    K --> B
    B --> L["JSON Response (Answer + Sources + Usage)"]
    L --> A
```

### Architecture Explanation

1. **Frontend (Next.js):** Captures the user's Bengali question and optional retrieval settings (`volume_number`, `top_k`, `max_chunks`).
2. **Backend (FastAPI):** Initializes `KapalkundalaRAGPipeline` once at startup via `lifespan` so the embedding model is not reloaded per request.
3. **Retriever:** Embeds the query with `BAAI/bge-m3` and queries ChromaDB (`l2` distance metric).
4. **Context Builder:** Removes duplicate chunks, applies character/chunk budgets, and formats numbered `[Source N]` blocks.
5. **Generator:** Calls Google Gemini (`gemini-3.5-flash-lite`) via the `google-genai` SDK using strict Bengali grounding instructions.
6. **Response:** Returns the generated answer, structured source citations, included chunk IDs, and token usage metrics.

---

## 🤖 RAG Pipeline Architecture

The RAG core lives inside `backend/rag/` and is split into focused, testable modules:

| Module | Responsibility |
|---|---|
| `backend/rag/retriever.py` | Loads ChromaDB collection (`kapalkundala_book`), resolves chunk IDs/metadata, and retrieves top-k chunks with optional volume filtering. |
| `backend/rag/context_builder.py` | Deduplicates chunks, enforces `max_chunks` and `max_chars` budgets, and builds `SourceCitation` objects. |
| `backend/rag/prompts.py` | Holds the grounded Bengali `SYSTEM_PROMPT` and `build_rag_prompt()` template requiring inline `[Source N]` citations. |
| `backend/rag/generator.py` | Wraps `google-genai` SDK (`GeminiGenerator`) for `gemini-3.5-flash-lite` with API key resolution and token usage tracking. |
| `backend/rag/pipeline.py` | Orchestrates retrieval, context building, and generation inside `KapalkundalaRAGPipeline` and returns a serializable `RAGResponse`. |

---

## 🛠️ Technology Stack

| Layer | Technology |
|---|---|
| Language | Python 3.11, TypeScript |
| Embeddings | HuggingFace `BAAI/bge-m3` (MPS device) |
| Vector Database | ChromaDB (`kapalkundala_book`, L2 space) |
| LLM & SDK | Google Gemini (`gemini-3.5-flash-lite`) via `google-genai` |
| Backend Framework | FastAPI, Uvicorn, Pydantic |
| Frontend Framework | Next.js 16 (App Router), React, Tailwind CSS |
| Environment Management | `python-dotenv`, `.venv`, `.env.local` |

---

## 🔄 System Workflow

1. **Phase 0 – Setup:** Configure Python 3.11 virtual environment, MPS acceleration, and repository structure.
2. **Phase 1 – Ingestion:** Collect *Kapalkundala* (1870) text from Bengali Wikisource.
3. **Phase 2 – Chunking:** Split chapters into overlapping chunks preserving volume, chapter, title, and URL metadata.
4. **Phase 3 – Embeddings:** Generate dense Bengali embeddings using `BAAI/bge-m3`.
5. **Phase 4 – Vector DB Indexing:** Store 217 vectors in ChromaDB (`kapalkundala_book`).
6. **Phase 5 – RAG Pipeline:** Build `retriever.py`, `context_builder.py`, `prompts.py`, `generator.py`, and `pipeline.py`.
7. **Phase 6 – FastAPI Backend:** Implement `/health` and `/chat` endpoints with CORS middleware.
8. **Phase 7 – Next.js Frontend:** Build a responsive multi-turn Bengali chat UI with source citation cards.

---

## 🗄️ Vector Database & Knowledge Base

- **Source Text:** *Kapalkundala* (1870) by Bankim Chandra Chattopadhyay (Bengali Wikisource)
- **Collection Name:** `kapalkundala_book`
- **Total Indexed Chunks:** `217`
- **Distance Metric:** `l2` (default ChromaDB space)
- **Metadata Fields per Chunk:**
  - `chunk_id` (e.g., `v1_c6_chunk_006`)
  - `volume` (e.g., `প্রথম খণ্ড`)
  - `chapter` (e.g., `ষষ্ঠ পরিচ্ছেদ`)
  - `source_title`
  - `source_url` (direct Wikisource link)

---

## 🔌 API Endpoints

### `GET /health`
Verifies server status, active ChromaDB collection, and configured Gemini model.

```json
{
  "status": "ok",
  "collection": "kapalkundala_book",
  "model": "gemini-3.5-flash-lite"
}
```

### `POST /chat`
Accepts a Bengali question and optional retrieval parameters.

**Request Body:**
```json
{
  "question": "কপালকুণ্ডলা ও নবকুমারের প্রথম পরিচয় কীভাবে হয়েছিল?",
  "top_k": 5,
  "max_chunks": 3,
  "max_chars": 3500,
  "volume_number": null
}
```

**Response:** Returns `question`, `answer`, `model`, `distance_metric`, `sources`, `included_chunk_ids`, and `usage`.

---

## 📄 Sample Output

**CLI Pipeline Test (`python -m backend.rag.pipeline`):**

```text
Model: gemini-3.5-flash-lite
Metric: l2 (default)
Included chunks: ['v1_c6_chunk_006', 'v1_c8_chunk_002', 'v4_c9_chunk_005']
Usage: {'prompt_tokens': 1114, 'candidates_tokens': 118, 'total_tokens': 1232}

Answer:
 প্রদত্ত কনটেক্সটে কাপালিক কপালকুণ্ডলাকে কোথায় পেয়েছিলেন, সে বিষয়ে সরাসরি কোনো তথ্য দেওয়া হয়নি। তবে প্রথম খণ্ডের ষষ্ঠ পরিচ্ছেদে দেখা যায়, সমুদ্রতীর দিয়ে যাওয়ার সময় পূর্বদৃষ্ট রমণী (যাকে কাপালিক "কপালকুণ্ডলে!" বলে ডেকেছিলেন) দ্রুতবেগে তাঁদের পাশ দিয়ে চলে গিয়েছিল [Source 1]। এছাড়া চতুর্থ খণ্ডের নবম পরিচ্ছেদে নবকুমার ও কাপালিক কপালকুণ্ডলার সম্মুখে উপস্থিত হয়েছিলেন [Source 3]।

দেওয়া অংশে সম্পূর্ণ তথ্য পাওয়া যায়নি।

Sources:
- [Source 1] v1_c6_chunk_006 (প্রথম খণ্ড - ষষ্ঠ পরিচ্ছেদ, dist=0.809574)
- [Source 2] v1_c8_chunk_002 (প্রথম খণ্ড - অষ্টম পরিচ্ছেদ, dist=0.827363)
- [Source 3] v4_c9_chunk_005 (চতুর্থ খণ্ড - নবম পরিচ্ছেদ, dist=0.842376)
```

---

## 📁 Project Structure

```text
banglabook-ai/
├── backend/
│   ├── api/
│   │   └── main.py              # FastAPI app (/health, /chat, CORS)
│   ├── rag/
│   │   ├── retriever.py         # ChromaDB + BAAI/bge-m3 retriever
│   │   ├── context_builder.py   # Deduplication & token/char budgeting
│   │   ├── prompts.py           # Grounded Bengali prompt templates
│   │   ├── generator.py         # Google GenAI SDK wrapper
│   │   └── pipeline.py          # End-to-end RAG orchestrator
│   ├── data/
│   │   ├── raw/
│   │   └── processed/
│   └── vectorstore/             # ChromaDB persistent index (gitignored)
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   └── page.tsx         # Next.js 16 Chat UI
│   │   └── lib/
│   │       └── api.ts           # Typed API client for /chat
│   ├── .env.local               # NEXT_PUBLIC_API_BASE_URL
│   ├── .gitignore
│   └── package.json
├── .env                         # GEMINI_API_KEY (gitignored)
├── .gitignore
└── README.md
```

---

## ⚙️ Installation and Setup

### Prerequisites
- Python 3.11+
- Node.js 18+ and npm
- A Google Gemini API key (`GEMINI_API_KEY`)

### 1. Clone the Repository
```bash
git clone https://github.com/AbdullahRFA/banglabook-ai.git
cd banglabook-ai
```

### 2. Backend Setup
```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install fastapi uvicorn python-dotenv google-genai chromadb sentence-transformers torch
```

Create a `.env` file in the repository root:
```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```

### 3. Frontend Setup
```bash
cd frontend
npm install
```

Create `frontend/.env.local`:
```env
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000
```

---

## ▶️ How to Run

Open **two terminals**:

### Terminal 1 — FastAPI Backend
```bash
cd banglabook-ai
source .venv/bin/activate
uvicorn backend.api.main:app --reload --port 8000
```
- API Docs: `http://127.0.0.1:8000/docs`
- Health Check: `http://127.0.0.1:8000/health`

### Terminal 2 — Next.js Frontend
```bash
cd banglabook-ai/frontend
npm run dev
```
- Chat UI: `http://localhost:3000`

### Test Individual RAG Modules
```bash
python -m backend.rag.generator
python -m backend.rag.pipeline
```

---

## ⚠️ Limitations

- **Retrieval Recall:** Dense L2 retrieval alone can occasionally miss early-chapter narrative passages for broad chronological questions.
- **Unused Citations:** Retrieved chunks included in the context budget are listed in `sources` even if the LLM cites only a subset in its final answer.
- **Memory Footprint:** Running `BAAI/bge-m3` locally with PyTorch requires significant RAM compared to lightweight API-only embeddings.
- **Single-Turn Backend:** Chat history is displayed in the frontend UI, while each `/chat` request is currently answered independently.

---

## 🚀 Future Improvements

- Add hybrid search (BM25 + dense vector retrieval) and reranking for stronger Bengali recall.
- Filter `sources` to highlight only passages actually cited in the answer.
- Add conversation memory / query rewriting for follow-up questions.
- Expand the corpus to include additional classic Bengali novels.
- Add automated retrieval evaluation (`Recall@K`, `MRR`) with a curated Bengali Q&A benchmark.
- Containerize the backend with Docker for deployment on Hugging Face Spaces (16 GB RAM) and host the frontend on Vercel.

---

## ⚖️ Disclaimer

**BanglaBook AI** is an educational and portfolio AI project built using the public-domain 1870 novel *Kapalkundala* by Bankim Chandra Chattopadhyay sourced from Bengali Wikisource. Generated answers depend on the retrieved chunks and should always be verified against the linked source passages.

---

## 👨‍💻 Author

**Abdullah Nazmus-Sakib**

Computer Science and Engineering Graduate  
Jahangirnagar University

**Interests:** Artificial Intelligence, RAG Systems, Multi-Agent Systems, Software Engineering, and AI-powered Applications.

- GitHub: [AbdullahRFA](https://github.com/AbdullahRFA)
- LinkedIn: [Abdullah Nazmus-Sakib](https://www.linkedin.com/in/abdullahrfa/)

---

## ⭐ Acknowledgement

**Built with Python, ChromaDB, `BAAI/bge-m3`, Google Gemini, FastAPI, and Next.js.**