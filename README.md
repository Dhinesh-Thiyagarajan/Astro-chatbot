# Aradhana — AstroAgent

A conversational AI astrologer that computes real birth charts, reasons over live planetary data with tools, and responds with warmth and care.

---

## Preview

![Onboarding — birth details form](docs/ui-onboarding.png)
*Enter your birth date, time, and place to get started*

![Chat UI](docs/ui-chat.png)
*Conversational interface with tool activity badges*

![Reading 1](docs/ui-reading-1.png)
*Live birth chart reading — planets, houses, and interpretation*

![Reading 2](docs/ui-reading-2.png)
*Follow-up questions answered in context*

![Sidebar — session history](docs/ui-sidebar.png)
*Session sidebar for conversation history*

> **Demo video:** A 3–5 minute screen recording walking through a live conversation and eval output is included separately with the submission.

---

## Stack

| Layer | Technology | Why |
|---|---|---|
| Agent framework | LangGraph 0.2 | Stateful graph with conditional routing and tool loops |
| LLM | **Ollama (local)** — `qwen2.5:7b` | See note below |
| Ephemeris | pyswisseph (Swiss Ephemeris) | Industry-standard, accurate to arcseconds |
| Geocoding | geopy (Nominatim) + timezonefinder | No API key required |
| RAG | ChromaDB + sentence-transformers | In-process, 45 curated astrology notes |
| API | FastAPI + SSE | Async, streaming-native |
| Frontend | React + Vite + Tailwind | Fast, responsive chat UI |

---

## Why Ollama (Local LLM)

> All free-tier cloud APIs (Gemini, OpenAI) were exhausted during development — Gemini free tier allows only **20 requests/day** and **5 requests/minute**, which ran out quickly during testing. Rather than block on quota resets, we switched to **Ollama running `qwen2.5:7b` locally**. On an Apple M3 with 16GB RAM, responses come back in **2–5 seconds** with no rate limits, no API key, and no cost.

---

## Agent Graph

```
START → router → chart_node ──────┐
              → horoscope_node ───┼→ tool_node (loop) → END
              → qa_node ──────────┘
              → off_topic_node ──────────────────────→ END
```

**Tools:**
- `geocode_place` — resolves place name → lat/lon/timezone
- `compute_birth_chart` — Swiss Ephemeris natal chart (Placidus houses)
- `get_daily_transits` — current planetary positions + aspects to natal chart
- `knowledge_lookup` — RAG over 45 curated astrology reference notes

---

## Setup

### Prerequisites
- Python 3.9+, Node 18+
- [Ollama](https://ollama.com) installed

### 1. Pull the model
```bash
ollama pull qwen2.5:7b
ollama serve
```

### 2. Backend
```bash
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # set USE_OLLAMA=true (already default)
uvicorn app.main:app --port 8000 --reload
```

### 3. Frontend
```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173**

---

## Running Tests

```bash
cd backend
# 118 offline unit tests — no API key needed
venv/bin/python3 -m pytest tests/ -m "not network" -v
```

---

## Running Evals

```bash
cd backend
venv/bin/python3 ../evals/run_evals.py
# With LLM-as-judge scoring:
venv/bin/python3 ../evals/run_evals.py --judge
```

30-case golden set covers: valid/invalid charts, guardrails, adversarial prompts, chart math accuracy, geocoding edge cases.

---

## What We Built vs What We'd Fix

| Done ✅ | Known Limitation |
|---|---|
| Real ephemeris math (pyswisseph) | Local model weaker than GPT-4o on nuanced readings |
| 4 tools with graceful error handling | Sessions lost on server restart (in-memory only) |
| 118 passing unit tests | Streaming shows tool activity but tokens appear after completion |
| Guardrails for medical/legal/financial | Intent router is keyword-based, not LLM-classified |
| 30-case eval harness with scorecard | Eval LLM-judge skipped (no cloud quota) |

---

## Project Structure

```
Assignment/
├── backend/
│   ├── app/
│   │   ├── graph/        # LangGraph nodes, state, builder
│   │   ├── tools/        # geocode, birth_chart, transits, knowledge_lookup
│   │   ├── rag/          # ChromaDB vector store + 45 astrology notes
│   │   └── api/          # FastAPI routes, session store, models
│   └── tests/            # 118 pytest unit tests
├── frontend/
│   └── src/              # React chat UI, birth form, streaming hooks
├── evals/
│   ├── golden_set/       # golden_set_v1.jsonl (30 cases)
│   └── run_evals.py      # one-command eval harness
├── docs/                 # screenshots for README
└── EVALUATION.md         # honest reflection on what the eval revealed
```
