from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import os
import uuid
import tempfile
import shutil
from typing import Optional
import asyncio
from datetime import datetime
import json
import time
from dotenv import load_dotenv

from agents.orchestrator import DocumentOrchestrator

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))

app = FastAPI(title="Multi-Agent Financial Document Analyst", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory session store
sessions: dict = {}
orchestrator = DocumentOrchestrator()


class ChatRequest(BaseModel):
    query: str


class SessionResponse(BaseModel):
    session_id: str
    filename: str
    file_type: str
    status: str


@app.get("/")
def health():
    return {"status": "ok", "service": "Financial Document Analyst API"}


def _debug_log(
    *,
    hypothesis_id: str,
    location: str,
    message: str,
    data: Optional[dict] = None,
    run_id: str,
) -> None:
    """
    Append a single NDJSON log line to `debug-229eed.log` in the workspace root.
    Keeps logs free of secrets (never log API key values).
    """
    log_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "debug-229eed.log"))
    payload = {
        "sessionId": "229eed",
        "id": f"log_{int(time.time() * 1000)}",
        "timestamp": int(time.time() * 1000),
        "location": location,
        "message": message,
        "data": data or {},
        "runId": run_id,
        "hypothesisId": hypothesis_id,
    }
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(payload, ensure_ascii=True) + "\n")


@app.get("/api/gemini-test")
async def gemini_test():
    run_id = "gemini-test"
    model_name = "gemini-2.5-flash"
    key = os.getenv("GEMINI_API_KEY")

    # #region gemini-test: env present
    _debug_log(
        hypothesis_id="H1",
        location="main.py:gemini_test",
        message="Checking GEMINI_API_KEY presence",
        data={
            "has_key": bool(key),
            "key_len": len(key) if key else 0,
        },
        run_id=run_id,
    )
    # #endregion

    if not key:
        # #region gemini-test: missing key
        _debug_log(
            hypothesis_id="H1",
            location="main.py:gemini_test",
            message="Missing GEMINI_API_KEY; aborting Gemini test",
            data={},
            run_id=run_id,
        )
        # #endregion
        raise HTTPException(status_code=500, detail="Missing GEMINI_API_KEY in environment")

    from langchain_google_genai import ChatGoogleGenerativeAI

    llm = ChatGoogleGenerativeAI(
        model=model_name,
        google_api_key=key,
        temperature=0.0,
    )

    # #region gemini-test: call start
    start_ms = int(time.time() * 1000)
    _debug_log(
        hypothesis_id="H2",
        location="main.py:gemini_test",
        message="Calling Gemini test prompt",
        data={"model": model_name},
        run_id=run_id,
    )
    # #endregion

    try:
        response = await asyncio.to_thread(llm.invoke, "Return exactly the word OK.")
        content = getattr(response, "content", str(response)).strip()
        elapsed_ms = int(time.time() * 1000) - start_ms

        # #region gemini-test: call success
        _debug_log(
            hypothesis_id="H2",
            location="main.py:gemini_test",
            message="Gemini call succeeded",
            data={"elapsed_ms": elapsed_ms, "content_prefix": content[:10]},
            run_id=run_id,
        )
        # #endregion

        return {"ok": True, "model": model_name, "content": content}
    except Exception as e:
        elapsed_ms = int(time.time() * 1000) - start_ms

        # #region gemini-test: call error
        _debug_log(
            hypothesis_id="H2",
            location="main.py:gemini_test",
            message="Gemini call failed",
            data={
                "elapsed_ms": elapsed_ms,
                "error_type": type(e).__name__,
                "error": str(e)[:300],
            },
            run_id=run_id,
        )
        # #endregion

        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/upload", response_model=SessionResponse)
async def upload_document(file: UploadFile = File(...)):
    """Upload a financial document (PDF or CSV) and create a session."""
    allowed_types = ["application/pdf", "text/csv", "application/vnd.ms-excel",
                     "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"]
    allowed_extensions = [".pdf", ".csv", ".xlsx", ".xls"]

    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in allowed_extensions:
        raise HTTPException(status_code=400, detail=f"Unsupported file type. Allowed: {allowed_extensions}")

    session_id = str(uuid.uuid4())
    tmp_dir = tempfile.mkdtemp()
    file_path = os.path.join(tmp_dir, file.filename)

    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    sessions[session_id] = {
        "file_path": file_path,
        "filename": file.filename,
        "file_type": ext,
        "status": "uploaded",
        "created_at": datetime.utcnow().isoformat(),
        "status_updated_at": datetime.utcnow().isoformat(),
        "parsed_data": None,
        "analysis": None,
        "insights": None,
        "balance_sheet": None,
        "vector_store": None,
    }

    return SessionResponse(
        session_id=session_id,
        filename=file.filename,
        file_type=ext,
        status="uploaded"
    )


from fastapi import BackgroundTasks

async def _run_pipeline_async(session_id: str, session: dict):
    try:
        result = await orchestrator.run_pipeline(session)
        sessions[session_id].update(result)
        sessions[session_id]["status"] = "complete"
        sessions[session_id]["status_updated_at"] = datetime.utcnow().isoformat()
    except Exception as e:
        sessions[session_id]["status"] = "error"
        sessions[session_id]["error"] = str(e)
        sessions[session_id]["status_updated_at"] = datetime.utcnow().isoformat()

@app.post("/api/analyze/{session_id}")
async def analyze_document(session_id: str, background_tasks: BackgroundTasks):
    """Run the full multi-agent analysis pipeline on the uploaded document."""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    session = sessions[session_id]

    # If already complete, return cached results
    if session.get("status") == "complete":
        return _build_results_response(session)

    if session.get("status") == "analyzing":
        return {"status": "analyzing", "message": "Analysis already in progress"}

    sessions[session_id]["status"] = "analyzing"
    sessions[session_id]["started_at"] = datetime.utcnow().isoformat()
    sessions[session_id]["status_updated_at"] = datetime.utcnow().isoformat()

    # Start the pipeline in the background
    background_tasks.add_task(_run_pipeline_async, session_id, session)

    return {"status": "analyzing", "message": "Analysis started"}


def _build_results_response(session: dict) -> dict:
    """Build the standard results payload from a completed session."""
    return {
        "status": "complete",
        "parsed_summary": session.get("parsed_summary"),
        "analysis": session.get("analysis"),
        "insights": session.get("insights"),
    }


@app.post("/api/chat/{session_id}")
async def chat(session_id: str, body: ChatRequest):
    """Chat with the document using the Q&A agent."""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    session = sessions[session_id]
    if session["status"] != "complete":
        raise HTTPException(status_code=400, detail="Run /api/analyze first")

    try:
        answer = await orchestrator.qa_agent.answer(
            query=body.query,
            vector_store=session["vector_store"],
            context=session.get("analysis", {})
        )
        return {"answer": answer, "query": body.query}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/balance-sheet/{session_id}")
async def analyze_balance_sheet(session_id: str):
    """Run investor-focused balance sheet analysis."""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    session = sessions[session_id]
    if session["status"] != "complete":
        raise HTTPException(status_code=400, detail="Run /api/analyze first")

    try:
        result = await orchestrator.balance_sheet_agent.analyze(
            parsed_data=session["parsed_data"],
            analysis=session.get("analysis", {})
        )
        sessions[session_id]["balance_sheet"] = result
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/sessions/{session_id}")
def get_session(session_id: str):
    """Get the current state of a session."""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    s = sessions[session_id]
    return {
        "session_id": session_id,
        "filename": s["filename"],
        "status": s["status"],
        "error": s.get("error"),
        "created_at": s.get("created_at"),
        "started_at": s.get("started_at"),
        "status_updated_at": s.get("status_updated_at"),
        "has_analysis": s["analysis"] is not None,
        "has_balance_sheet": s["balance_sheet"] is not None,
    }


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
