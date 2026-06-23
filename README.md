# DeepQuery — AI-Powered Research & Knowledge Discovery Assistant

DeepQuery is an opinionated research assistant that synthesizes answers from multiple sources (web search, Wikipedia, and a private knowledge base) using a lightweight agent architecture, RAG (Retrieval-Augmented Generation), Groq chat models, and Gemini/Google embeddings. It helps developers, researchers, and engineers quickly get concise, sourced research answers from heterogeneous data.

Key value proposition: convert scattered information (PDFs, web pages, Wikipedia, private docs) into a single, cited, confidence-scored answer with a minimal, extensible codebase.

---

## Project overview

What DeepQuery does
- Accepts a user question and optional document selection
- Queries multiple tools: web search (Tavily), Wikipedia, and a private vector-backed knowledge base
- Synthesizes a concise answer with inline citations and a confidence score
- Offers a Streamlit UI for interactive use and a FastAPI backend for programmatic access

Who it's for
- Engineers, data scientists, researchers, and product teams who need quick, sourced summaries across private and public content

Why it exists
- Manual research is slow and fragmented. DeepQuery provides a reproducible, auditable, and extensible research pipeline that combines retrieval and LLM synthesis.

Real-world use cases
- Summarise uploaded technical PDFs and cite relevant paragraphs
- Quick literature scan: combine web search + Wikipedia + internal docs
- Create short, sourced answers for help desks and knowledge teams

Problems it solves
- Fragmented search across private and public sources
- Time spent manually aggregating and citing information
- Lack of an auditable, deterministic confidence measure over sources

---

## Features

Only features implemented in this repository are listed below:

- Multi-source research agent (Web, Wikipedia, private knowledge base)
- Document upload and ingestion (PDF/TXT) with chunking and FAISS-based vector storage
- Embeddings via Google Generative AI (Gemini) through langchain-google-genai
- Vector store persistence using FAISS (wrapped by LangChain helpers)
- Synthesis of answers using Groq Chat via langchain_groq (ChatGroq)
- Inline citation generation and a simple citation model
- Deterministic confidence heuristic (no LLM calls) implemented in ConfidenceService
- Streamlit interactive frontend (frontend/streamlit_app.py)
- FastAPI backend with /research and /documents endpoints
- Tests for agent orchestration and confidence scoring (pytest)

---

## Demo workflow (end-to-end)

1. User enters a question in the Streamlit UI (or sends POST /research).
2. Frontend sends the question to the FastAPI backend.
3. FastAPI `ResearchAgent` receives the task and iterates configured tools.
4. Tools run in order: WebSearchTool (Tavily), RetrieverTool (private vector store), WikipediaTool.
5. RetrieverTool queries the FAISS vector store (via LangChain wrapper) using Google embeddings.
6. The agent builds a numbered "sources" block and formats the synthesis prompt.
7. The LLM (ChatGroq) is invoked with the synthesis prompt and returns a single answer.
8. The ConfidenceService computes a heuristic confidence score from answer length, source count and diversity.
9. The backend returns answer, citations, confidence score, and a reasoning trace to the frontend.
10. Streamlit displays the answer, progress bar (confidence), citations, and trace.

---

## Architecture

User
 ↓
Streamlit UI (frontend/streamlit_app.py)
 ↓
FastAPI (app/main.py)
 ↓
ResearchAgent (app/agents/research_agent.py)
 ↓
Tools:
  ├─ WebSearchTool (Tavily API)
  ├─ WikipediaTool (Wikipedia REST API)
  └─ RetrieverTool → VectorStoreService (FAISS via LangChain + Google embeddings)
 ↓
Chat LLM (ChatGroq via langchain_groq)
 ↓
Final Answer (with citations + confidence)

Visual (ASCII):

```
[User] -> Streamlit UI -> FastAPI -> ResearchAgent -> {WebSearch, Wikipedia, Retriever}
                             Retriever -> FAISS (local) <- Embeddings (Google GenAI)
                                            |
                                            -> Agent builds prompt -> ChatGroq -> Answer
``` 

---

## Tech stack (what's actually used)

- Python 3.11+ — core language
- FastAPI — backend HTTP API serving research endpoints
- Uvicorn — ASGI server used to run the API
- Streamlit — simple interactive UI for demo and manual research
- LangChain (helpers) — FAISS persistence and some wrappers
- langchain-google-genai — Google Generative AI embeddings (Gemini)
- langchain-groq / langchain_groq — Groq Chat integration (ChatGroq)
- FAISS (faiss-cpu via LangChain community vectorstores) — vector store
- Pydantic v2 / pydantic-settings — request/response models and config
- PyPDF2 — PDF text extraction
- requests — lightweight HTTP client for external tools
- pytest — tests

(see requirements.txt for exact pinned packages)

---

## AI concepts used

- Retrieval-Augmented Generation (RAG): private docs are embedded and searched; retrieved fragments augment the LLM prompt before synthesis.
- Embeddings: GoogleGenerativeAIEmbeddings (Gemini) convert text chunks to vectors for semantic similarity search.
- Vector database: FAISS stores embeddings and performs k-NN search.
- Agentic orchestration: ResearchAgent iterates tools and aggregates ToolResult objects before calling the LLM.
- Tool-calling pattern: Tools implement BaseTool.run(query) to return structured results (ToolResult). This keeps SRP per-tool.
- Prompt engineering: RESEARCH_SYNTHESIS_PROMPT forms the context the LLM uses for synthesis and inline citations.
- Confidence heuristic: lightweight, deterministic scorer (ConfidenceService) based on source count, answer length, and source diversity.

How DeepQuery uses them: the agent collects top results from each tool, builds a numbered source block, injects it into the synthesis prompt, and asks ChatGroq to produce a sourced answer.

---

## Folder structure (actual)

```
DeepQuery/
├── .env.example            # example env vars
├── README.md               # (this file) replaced by DeepQuery README
├── requirements.txt        # Python dependencies
├── frontend/
│   └── streamlit_app.py    # Streamlit UI
├── app/
│   ├── main.py             # FastAPI app, lifespan initialisation
│   ├── agents/
│   │   └── research_agent.py
│   ├── routers/
│   │   └── research.py     # /research and /documents endpoints
│   ├── services/
│   │   ├── vectorstore.py  # FAISS + LangChain embeddings and persistence
│   │   ├── confidence.py   # deterministic confidence heuristic
│   │   └── document_parser.py  # PDF / TXT extraction
│   ├── tools/
│   │   ├── web_search_tool.py  # Tavily wrapper
│   │   ├── retriever_tool.py   # Wrapper over vectorstore
│   │   └── wikipedia_tool.py   # Wikipedia summary fetcher
│   └── models/
│       └── schemas.py      # Pydantic request/response schemas
├── data/
│   └── vectorstore/        # persisted FAISS index (index.faiss, index.pkl)
└── tests/
    ├── test_research_agent.py
    └── test_confidence.py
```

Notes:
- `app/main.py` initialises the VectorStoreService and ResearchAgent at application lifespan time using settings from `app/core/config.py`.
- Uploaded documents are turned into chunked vectors and stored under `data/vectorstore` by default.

---

## Backend components (brief)

- Routers (app/routers/research.py): /research (POST), /documents (POST multipart), /documents (GET), and health endpoint in app/main.py.
- Agents (app/agents/research_agent.py): ResearchAgent orchestrates tools, builds prompt from RESEARCH_SYNTHESIS_PROMPT, calls ChatGroq, computes confidence and citations.
- Tools (app/tools/*): BaseTool defines interface; WebSearchTool (Tavily), WikipediaTool, RetrieverTool for the private KB.
- Services (app/services/*): VectorStoreService (FAISS + Google embeddings), ConfidenceService (heuristic), document_parser (PDF/TXT extraction).
- Models (app/models/schemas.py): Pydantic v2 models used for request and response validation.
- Config (app/core/config.py): pydantic-settings Settings with env file `.env` support.

---

## API Reference

All endpoints are served by the FastAPI app at `app.main:app` (default Uvicorn host http://127.0.0.1:8000).

| Method | Route | Purpose | Request | Response |
|--------|-------|---------|---------|----------|
| GET | /health | Liveness/health check | n/a | {"status": "ok"} |
| POST | /research | Run a research query against configured tools and KB | JSON: { "question": "...", "document_ids": ["id1","id2"] } (document_ids optional) | ResearchResponse: {"answer": str, "citations": [{source,title,snippet}], "confidence_score": float, "reasoning_trace": [str]} |
| POST | /documents | Upload a PDF or TXT to ingest into the private KB | multipart/form-data: file field | DocumentInfo: {"id": str, "filename": str, "chunk_count": int, "uploaded_at": ISO datetime} |
| GET | /documents | List uploaded documents in vector store | n/a | DocumentListResponse: {"documents": [DocumentInfo,...]} |

Example: POST /research

Request (curl):

```bash
curl -sS -X POST "http://localhost:8000/research" -H "Content-Type: application/json" -d '{"question":"What is Retrieval-Augmented Generation?"}'
```

Sample response (abridged):

```json
{
  "answer": "Retrieval-Augmented Generation (RAG) combines...",
  "citations": [{"source":"web_search","title":"...","snippet":"..."}],
  "confidence_score": 0.78,
  "reasoning_trace": ["Querying web_search...","Synthesising answer with LLM..."]
}
```

Upload document (curl):

```bash
curl -sS -X POST "http://localhost:8000/documents" -F "file=@/path/to/paper.pdf"
```

---

## Environment variables (from app/core/config.py and .env.example)

| Variable | Purpose | Required |
|----------|---------|----------|
| GROQ_API_KEY | API key for Groq Chat (used by ChatGroq) | optional (LLM calls will fail without) |
| GOOGLE_API_KEY | API key for Google Generative AI (embeddings / Gemini) | optional (embeddings will fail without) |
| TAVILY_API_KEY | Tavily search API key for WebSearchTool | optional (web search skipped without) |
| CHAT_MODEL | Chat model identifier passed to ChatGroq (default in Settings) | optional |
| EMBEDDING_MODEL | Embedding model identifier passed to GoogleGenerativeAIEmbeddings | optional |
| VECTORSTORE_PATH | Local path to persist FAISS vectorstore (default: ./data/vectorstore) | optional |

Defaults are defined in `app/core/config.py` and `.env.example` — copy `.env.example` to `.env` and populate keys.

---

## Installation & quickstart

Prerequisites: Python 3.11+, pip

```bash
# Clone repository
git clone <repo-url> DeepQuery
cd DeepQuery

# Create virtual environment
python -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment (copy example and edit)
cp .env.example .env
# edit .env to add API keys (GROQ_API_KEY, GOOGLE_API_KEY, TAVILY_API_KEY)

# Start backend (development)
uvicorn app.main:app --reload

# Start frontend (Streamlit)
streamlit run frontend/streamlit_app.py

# Run tests
pytest tests/ -v
```

Notes:
- Vector store is persisted under the path in `VECTORSTORE_PATH` (default `./data/vectorstore`).
- If embeddings or saved FAISS index are incompatible, VectorStoreService will reset the store to avoid runtime errors.

---

## Example usage (questions supported)

- "Summarize the attached PDF and list the top 3 takeaways."
- "What are the latest developments in quantum computing?" (web + wiki + KB)
- "Compare LangChain and LlamaIndex." (web + wiki)
- "Summarize this uploaded PDF." (private KB)
- "Research the impact of AI on healthcare." (multi-source research)

---

## Testing

- Unit tests live in `tests/` and focus on the ResearchAgent orchestration and the confidence heuristic.
- Run `pytest tests/ -v` to run tests. The tests patch external LLM calls to avoid network dependence.

What is covered:
- Agent invokes all configured tools and aggregates sources
- Reasoning trace includes querying and synthesis steps
- ConfidenceService heuristics across source counts and diversity

---

## Design principles

- Single Responsibility per tool/service (BaseTool, RetrieverTool, WebSearchTool, WikipediaTool)
- Dependency Injection: ResearchAgent receives tools and services via constructor
- Clear separation of concerns: routers are thin, agent owns orchestration, services own persistence and scoring
- Extensibility: new tools can be added by implementing BaseTool.run(query)

---

## Future improvements (practical roadmap)

- Streaming LLM responses to the frontend
- Conversation memory / session context for follow-up questions
- Authentication & access control for private KB uploads
- Pluggable vector stores (Milvus, Pinecone) and cloud deployment
- Multi-agent workflows and tool scheduling
- Richer citation metadata (passage offsets / document links)

---

## Resume highlights (what to call out)

- Architected DeepQuery: a modular research assistant using RAG + Groq + Gemini embeddings
- Implemented FAISS-backed document ingestion with chunking and persistence
- Built agent orchestration and deterministic confidence scoring
- Implemented an interactive Streamlit UI + FastAPI backend
- Wrote unit tests that mock external LLM calls for reproducible CI

---

## Codebase verification

This README was authored after direct inspection of the repository source files (`app/*`, `frontend/streamlit_app.py`, and `tests/`). All endpoints, environment variables, and major components documented above are present in the codebase.

---

If you want, commit the README to git or request additional edits (e.g., example screenshots, CI integration, or cloud deployment notes).

---

*Generated by DeepQuery tooling audit.*
