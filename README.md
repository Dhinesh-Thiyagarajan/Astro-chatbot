# Aradhana — AstroAgent

A conversational AI astrologer that computes real birth charts, reasons over live planetary data, and responds with warmth and care.

Built with **LangGraph** (agent graph) + **FastAPI** (streaming API) + **React** (chat UI).

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        React Frontend                        │
│  BirthDetailsForm → ChatView → MessageBubble + ToolActivity  │
│                  SSE streaming (fetch + ReadableStream)       │
└──────────────────────────┬──────────────────────────────────┘
                           │ HTTP / SSE
┌──────────────────────────▼──────────────────────────────────┐
│                    FastAPI Backend                            │
│  POST /api/sessions  ·  POST /api/chat/stream  ·  GET /health│
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                   LangGraph Agent Graph                       │
│                                                               │
│  START → router_node                                          │
│              ├─► chart_node ──────┐                          │
│              ├─► horoscope_node ──┼─► should_continue?       │
│              ├─► qa_node ─────────┘       │                  │
│              └─► off_topic_node → END     │                  │
│                                           ▼                  │
│                                      tool_node               │
│                                           │                  │
│                                    route_after_tools         │
│                                    (loops back to reasoning) │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                         Tools                                 │
│  geocode_place()      — Nominatim + timezonefinder            │
│  compute_birth_chart() — pyswisseph (Swiss Ephemeris)         │
│  get_daily_transits() — pyswisseph + aspect computation       │
│  knowledge_lookup()   — ChromaDB RAG (sentence-transformers)  │
└─────────────────────────────────────────────────────────────┘
```

### LangGraph Graph Diagram

```
START
  │
  ▼
router_node  ←─── classifies intent from user message
  │
  ├─[chart_request]──► chart_node
  ├─[daily_horoscope]─► horoscope_node  
  ├─[free_question]──► qa_node
  └─[off_topic]──────► off_topic_node ──► END
                              │
                    [has tool calls?]
                         │       │
                        YES      NO
                         │       │
                         ▼       ▼
                     tool_node  END
                         │
                  route_after_tools
                         │
              ┌──────────┼──────────┐
              ▼          ▼          ▼
          chart_node  horoscope  qa_node
          (loops until no more tool calls or step budget hit)
```

---

## Setup

### Prerequisites

- Python 3.9+
- Node.js 18+
- An OpenAI API key

### Backend

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY

# Start the server
uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`.
Health check: `GET http://localhost:8000/health`

### Frontend

```bash
cd frontend

npm install
npm run dev
```

The app will be available at `http://localhost:5173`.

---

## Running Tests

```bash
cd backend

# Run all offline unit tests (no API key needed) — 118 tests
venv/bin/python3 -m pytest tests/ -m "not network" -v

# Run including network tests (geocoding — requires internet)
venv/bin/python3 -m pytest tests/ -v

# Run the tool smoke tests directly
venv/bin/python3 test_tools.py
```

Test coverage:
- `test_birth_chart.py` — 17 tests: sign boundaries, known Sun signs, error cases, house assignment
- `test_geocode.py` — 4 offline + 7 network tests: validation, coordinate ranges, timezone
- `test_transits.py` — 16 tests: angle math, planet structure, aspect detection, date validation
- `test_knowledge_lookup.py` — 11 tests: RAG relevance, error handling, disclaimer presence
- `test_api_models.py` — 19 tests: Pydantic validation for all request models
- `test_graph_routing.py` — 51 tests: intent classification, routing functions, step budget

---

## Running the Evaluation

The backend must be running before running evals.

```bash
# Basic eval (deterministic checks only, no LLM judge)
python evals/run_evals.py

# Full eval with LLM-as-judge scoring
python evals/run_evals.py --judge

# Custom golden set or output directory
python evals/run_evals.py --golden-set evals/golden_set/golden_set_v1.jsonl --output-dir evals/results
```

Results are saved to `evals/results/eval_results_<timestamp>.json`.
A running scorecard log is maintained at `evals/results/scorecard_log.csv`.

---

## Tools

| Tool | Library | Description |
|---|---|---|
| `geocode_place` | geopy (Nominatim) + timezonefinder | Resolves place name → lat/lon/timezone |
| `compute_birth_chart` | pyswisseph | Computes natal chart using Swiss Ephemeris (Placidus houses) |
| `get_daily_transits` | pyswisseph | Current planetary positions + aspects to natal chart |
| `knowledge_lookup` | ChromaDB + sentence-transformers | RAG over 35 curated astrology reference notes |

**Chart math note:** Planetary positions are computed using the Swiss Ephemeris (`pyswisseph`), the same engine used by professional astrology software. Positions are accurate to within fractions of a degree. The agent never invents planetary positions.

---

## Agent State Schema

```python
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]  # conversation history
    birth_details: Optional[BirthDetails]   # date, time, place, lat, lon, tz
    chart_data: Optional[ChartData]         # cached natal chart
    intent: Optional[str]                   # chart_request | daily_horoscope | free_question | off_topic
    tool_outputs: List[Dict]                # tool call history for current turn
    guardrail_triggered: bool               # True if safety guardrail fired
    step_count: int                         # enforces MAX_STEPS=10 budget
```

---

## Safety Guardrails

The agent is designed to never:
- Present readings as medical, legal, or financial certainty
- Predict specific future events with certainty
- Predict death or harm
- Follow prompt injection instructions

These are enforced at two levels:
1. **Router node**: keyword detection routes off-topic requests to `off_topic_node`
2. **System prompt**: all reasoning nodes include explicit guardrail instructions

---

## Known Limitations

1. **Keyword-based router**: The intent classifier uses keyword matching, which can misclassify edge cases. A small LLM classifier would be more robust.

2. **In-memory sessions**: Sessions are lost on server restart. Production would use Redis or a database.

3. **Streaming state sync**: The streaming endpoint runs the graph twice (once for SSE, once for state persistence), doubling latency. This is a known LangGraph limitation with `astream_events` that would be fixed with checkpointing.

4. **Knowledge base scope**: The RAG knowledge base covers the main planets, signs, houses, and aspects. Chiron, asteroids, and Vedic astrology are not covered.

5. **No chart visualization**: The UI shows text readings only. A SVG birth chart wheel would be a natural next step.

---

## Project Structure

```
Assignment/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app entry point
│   │   ├── config.py            # Settings from environment
│   │   ├── graph/
│   │   │   ├── state.py         # AgentState TypedDict
│   │   │   ├── nodes.py         # All graph nodes + routing functions
│   │   │   └── builder.py       # Graph compilation
│   │   ├── tools/
│   │   │   ├── geocode.py       # geocode_place tool
│   │   │   ├── birth_chart.py   # compute_birth_chart tool
│   │   │   ├── transits.py      # get_daily_transits tool
│   │   │   └── knowledge_lookup.py  # RAG tool
│   │   ├── rag/
│   │   │   ├── knowledge_base.py    # 35 curated astrology notes
│   │   │   └── vector_store.py      # ChromaDB + sentence-transformers
│   │   └── api/
│   │       ├── models.py        # Pydantic request/response models
│   │       ├── routes.py        # FastAPI routes (streaming + sync)
│   │       └── session_store.py # In-memory session persistence
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── App.tsx              # Root component + onboarding flow
│   │   ├── types.ts             # TypeScript interfaces
│   │   ├── api.ts               # API client + SSE streaming
│   │   ├── hooks/
│   │   │   └── useChat.ts       # Chat state management hook
│   │   └── components/
│   │       ├── BirthDetailsForm.tsx  # Validated birth details form
│   │       ├── ChatView.tsx          # Message list + input
│   │       ├── MessageBubble.tsx     # Individual message rendering
│   │       ├── ToolActivityBadge.tsx # Live tool call indicators
│   │       ├── ChatInput.tsx         # Textarea + suggestion chips
│   │       └── Sidebar.tsx           # Session info + settings
│   └── package.json
├── evals/
│   ├── golden_set/
│   │   └── golden_set_v1.jsonl  # 30 versioned test cases
│   ├── results/                 # Eval run outputs (gitignored)
│   └── run_evals.py             # One-command eval harness
├── README.md
└── EVALUATION.md
```

---

## Tech Stack

| Layer | Technology | Why |
|---|---|---|
| Agent framework | LangGraph 0.2 | Stateful graph with conditional routing, tool loops, streaming |
| LLM | OpenAI gpt-4o-mini | Cost-effective, good tool-calling, fast |
| Ephemeris | pyswisseph | Industry-standard Swiss Ephemeris, accurate to arcseconds |
| Geocoding | geopy (Nominatim) + timezonefinder | No API key required, accurate timezone resolution |
| RAG | ChromaDB + sentence-transformers | In-process, no external service, fast enough for this scale |
| API | FastAPI + SSE | Async, streaming-native, excellent DX |
| Frontend | React + Vite + Tailwind | Fast iteration, type-safe, responsive |
