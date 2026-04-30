# FinSight — Multi-Agent Financial Document Analyst

A production-grade AI system that uses **4 specialized agents** orchestrated via **LangGraph** to analyze financial documents — bank statements, balance sheets, P&L reports, invoices, and CSV/Excel exports.

Built with **Gemini 1.5 Pro**, **LangChain**, **FAISS**, **FastAPI**, and **Next.js**.

---

## Architecture

```
User uploads document (PDF / CSV / Excel)
              │
              ▼
    ┌─────────────────┐
    │  Parser Agent   │  Extracts text & structure, identifies doc type
    └────────┬────────┘
             │
             ▼
    ┌──────────────────────┐
    │   Analysis Agent     │  Finds patterns, anomalies, trends, risk flags
    └────────┬─────────────┘
             │
             ▼
    ┌──────────────────────┐
    │   Insight Agent      │  Generates plain-English findings & health score
    └────────┬─────────────┘
             │
             ▼
    ┌──────────────────────┐
    │  FAISS Vector Store  │  Indexes document chunks for RAG-based Q&A
    └──────────────────────┘
             │
    ┌────────┴────────────────────────┐
    │  Q&A Agent (on demand)          │  Answers questions via RAG
    │  Balance Sheet Agent (on demand)│  Investor analysis, ratios, verdict
    └─────────────────────────────────┘
```

All agents are coordinated by `DocumentOrchestrator` using a **LangGraph StateGraph**.

---

## Tech Stack

| Layer | Technology |
|---|---|
| LLM | Gemini 1.5 Pro (via `langchain-google-genai`) |
| Embeddings | Google `text-embedding-004` |
| Agent Orchestration | LangGraph StateGraph |
| Vector Store | FAISS (CPU) |
| Document Parsing | PyMuPDF (PDF), Pandas (CSV/Excel) |
| Backend API | FastAPI + Uvicorn |
| Frontend | Next.js 14 + Tailwind CSS |

---

## Setup

### Prerequisites
- Python 3.10+
- Node.js 18+
- A [Gemini API Key](https://aistudio.google.com/app/apikey)

---

### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variable
cp .env.example .env
# Edit .env and set GEMINI_API_KEY=your_key_here

# Run the API
uvicorn main:app --reload --port 8000
```

API will be available at `http://localhost:8000`  
Docs at `http://localhost:8000/docs`

---

### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Run dev server
npm run dev
```

App will be available at `http://localhost:3000`

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/upload` | Upload a document, get session_id |
| POST | `/api/analyze/{session_id}` | Run 4-agent pipeline |
| POST | `/api/balance-sheet/{session_id}` | Investor analysis |
| POST | `/api/chat/{session_id}` | Q&A with document |
| GET | `/api/sessions/{session_id}` | Session status |

---

## Features

- **Parser Agent** — Identifies document type, entity, currency, time period
- **Analysis Agent** — Detects anomalies, spending categories, trends, risk flags
- **Insight Agent** — Financial health score (0–100), plain-English recommendations
- **Q&A Agent** — Chat with your document via RAG (FAISS + Gemini)
- **Balance Sheet Agent** — Investor-grade analysis: ratios, bull/bear case, verdict (Strong Buy → Strong Sell), investor score

---

## Supported File Types

- PDF (bank statements, reports, invoices)
- CSV (transaction exports)
- Excel / XLSX (multi-sheet financial models)

---

## Project Structure

```
financial-analyst/
├── backend/
│   ├── main.py                    # FastAPI app
│   ├── requirements.txt
│   ├── .env.example
│   ├── agents/
│   │   ├── orchestrator.py        # LangGraph pipeline
│   │   ├── parser_agent.py        # Document parsing agent
│   │   ├── analysis_agent.py      # Pattern & anomaly detection
│   │   ├── insight_agent.py       # Plain-English insights
│   │   ├── qa_agent.py            # RAG Q&A agent
│   │   └── balance_sheet_agent.py # Investor analysis agent
│   └── utils/
│       ├── document_processor.py  # PDF/CSV/Excel extraction
│       └── vector_store.py        # FAISS builder
└── frontend/
    ├── src/
    │   ├── app/
    │   │   ├── page.tsx            # Main app page
    │   │   ├── layout.tsx
    │   │   └── globals.css
    │   ├── components/
    │   │   ├── UploadZone.tsx      # File upload
    │   │   ├── AnalysisPanel.tsx   # Analysis results UI
    │   │   ├── BalanceSheetPanel.tsx # Investor view UI
    │   │   └── ChatPanel.tsx       # Q&A chat UI
    │   └── lib/
    │       └── api.ts              # API client
    ├── package.json
    ├── tailwind.config.js
    └── next.config.js
```

---

## Form Answers (Razorpay AI Engineers)

**Project:** Multi-Agent Financial Document Intelligence System

**Problem it solves:** Financial documents — statements, balance sheets, invoices — require hours of manual analysis. This system deploys 4 specialized AI agents in a LangGraph pipeline to auto-parse, detect anomalies, generate insights, and let users chat with their data. The investor module adds equity-style analysis with ratios, verdicts, and bull/bear cases.

**Your contribution:** Designed the full agent graph with LangGraph StateGraph, built RAG pipeline using FAISS + Gemini embeddings, implemented investor-grade ratio analysis, and built the full Next.js UI with real-time agent progress visualization.

**Measurable impact:** Processes a 12-month bank statement (800+ transactions) in ~10 seconds, surfaces anomalies automatically, answers follow-up questions with RAG accuracy, and delivers investor verdicts with ratio breakdowns.

**Tools:** Gemini 1.5 Pro, LangChain, LangGraph, FAISS, Python ML Stack, Next.js
