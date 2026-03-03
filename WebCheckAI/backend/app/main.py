"""
WebCheckAI - FastAPI Application (v3.1 Async Polling)
======================================================
Async job queue architecture for ultra-slow ARM inference.
POST /start → instant quick checks + background AI task
GET  /status → poll for result
"""

import os
import sys
import asyncio
import traceback

# Force UTF-8 encoding for Vietnamese/Chinese text output
os.environ["PYTHONIOENCODING"] = "utf-8"
if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore
if sys.stderr.encoding != "utf-8":
    sys.stderr.reconfigure(encoding="utf-8")  # type: ignore
from typing import Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app.models import ReadingInput, ScoreEvidence, RiskFlags
from app.vocab_checker import check_vocabulary
from app.hsk_loader import load_hsk_data
from app.validator import validate_reading_rules
from app.ollama_client import build_system_prompt, resolve_model, call_ollama_api
from app.similarity_checker import check_duplicate
from app.translator import translate_v3_result
from app.task_store import create_task, complete_task, fail_task, get_task, delete_task
from app import storage


# ─── Sequential Processing Lock ─────────────────────────────────
# Ensures only ONE AI call runs at a time (critical for 4GB RAM)
_ai_lock = asyncio.Lock()


# ─── Startup: Pre-load jieba + HSK data once ────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Pre-load jieba dictionary and HSK data at startup."""
    import jieba
    jieba.initialize()
    load_hsk_data()
    print("[WebCheckAI] Jieba + HSK data loaded. Ready.")
    yield
    print("[WebCheckAI] Shutting down.")


app = FastAPI(
    title="WebCheckAI",
    description="API Gateway — Async Polling Architecture",
    version="3.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Health Check ────────────────────────────────────────────────

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "WebCheckAI API Gateway v3.1 (Async)"}


# ═════════════════════════════════════════════════════════════════
#  ROUTE 1: START Task — POST /api/check-reading/start
#  Runs quick checks instantly, then fires off AI in background.
# ═════════════════════════════════════════════════════════════════

@app.post("/api/check-reading/start")
async def start_check_reading(data: ReadingInput):
    """
    1. Rule-based validation (instant) → fail fast
    2. Jaccard similarity (instant) → fail fast
    3. If passes → create task, fire background AI worker, return taskId
    """

    # Step 1: Rule-based pre-filter (instant)
    validation = validate_reading_rules(data.model_dump())
    if not validation["is_passed"]:
        return {
            "status": "done",
            "taskId": None,
            "result": {
                "is_pass": False,
                "overall_score": 0.0,
                "rule_errors": validation["errors"],
                "feedback_message": "Rule-based check failed. AI audit skipped.",
            },
        }

    # Step 2: Jaccard similarity check (instant)
    existing_contents = storage.get_contents_by_level(data.level)
    if existing_contents:
        is_dup, sim_score = await asyncio.to_thread(
            check_duplicate, data.content, existing_contents
        )
        if is_dup:
            pct = round(sim_score * 100, 1)
            return {
                "status": "done",
                "taskId": None,
                "result": {
                    "is_pass": False,
                    "overall_score": 0.0,
                    "feedback_message": (
                        f"Bài đọc này trùng lặp {pct}% với một bài đã có trong hệ thống. "
                        f"Vui lòng viết bài mới hoàn toàn."
                    ),
                },
            }

    # Step 3: Quick checks passed → create task and fire background AI
    task_id = create_task()
    model_name = resolve_model(data.selectedModel, data.level)
    prompt = build_system_prompt(data.model_dump(), data.level)

    # Fire-and-forget background task (NOT awaited)
    asyncio.create_task(_background_ai_worker(task_id, prompt, model_name))

    return {"status": "processing", "taskId": task_id}


# ─── Background AI Worker ───────────────────────────────────────

async def _background_ai_worker(task_id: str, prompt: str, model_name: str):
    """
    Runs Ollama AI audit in background behind the sequential lock.
    Updates task store when done or on error.
    """
    try:
        async with _ai_lock:
            ai_result = await asyncio.to_thread(call_ollama_api, prompt, model_name)

        # Translate evidence Chinese → Vietnamese
        ai_result = await asyncio.to_thread(translate_v3_result, ai_result)

        # Build the final result dict
        result = {
            "is_pass": ai_result.get("is_pass", False),
            "overall_score": ai_result.get("overall_score", 0.0),
            "paragraph_summaries": ai_result.get("paragraph_summaries"),
            "confidence": ai_result.get("confidence"),
        }

        # Safely add evaluation dimensions
        for key in ["coherence", "vocabulary", "grammar", "question_quality", "naturalness"]:
            val = ai_result.get(key)
            result[key] = val if isinstance(val, dict) else None

        # Safely add risk flags
        rf = ai_result.get("risk_flags")
        result["risk_flags"] = rf if isinstance(rf, dict) else None

        complete_task(task_id, result)
        print(f"[Worker] Task {task_id} completed. Score: {result['overall_score']}")

    except Exception as e:
        traceback.print_exc()
        fail_task(task_id, str(e))
        print(f"[Worker] Task {task_id} FAILED: {e}")


# ═════════════════════════════════════════════════════════════════
#  ROUTE 2: POLL Task — GET /api/check-reading/status/{taskId}
#  Frontend polls this every 10s until status is "done" or "error".
# ═════════════════════════════════════════════════════════════════

@app.get("/api/check-reading/status/{task_id}")
async def poll_task_status(task_id: str):
    """
    Returns:
      - { status: "processing" }              → still working
      - { status: "done", result: {...} }      → success
      - { status: "error", error: "..." }      → failure
      - 404 if taskId not found
    """
    task = get_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task '{task_id}' not found.")

    if task["status"] == "processing":
        return {"status": "processing"}

    if task["status"] == "done":
        result = task["result"]
        delete_task(task_id)  # Free memory after delivering result
        return {"status": "done", "result": result}

    if task["status"] == "error":
        error = task["error"]
        delete_task(task_id)
        return {
            "status": "done",
            "result": {
                "is_pass": False,
                "overall_score": 0.0,
                "feedback_message": f"AI processing failed: {error}",
            },
        }

    # Shouldn't happen, but safety
    return {"status": "processing"}


# ─── Legacy synchronous route (kept for backward compat) ────────

@app.post("/api/check-reading")
async def check_reading_legacy(data: ReadingInput):
    """Redirect to the new start endpoint for backward compatibility."""
    return await start_check_reading(data)


# ─── Rewrite Endpoint (placeholder) ─────────────────────────────

@app.post("/api/rewrite-reading")
async def rewrite_reading(data: ReadingInput):
    return {
        "status": "done",
        "result": {
            "is_pass": False,
            "overall_score": 0.0,
            "feedback_message": "AI Rewrite is not yet implemented.",
        },
    }


# ─── Readings Storage Endpoints ─────────────────────────────────

class SaveReadingRequest(BaseModel):
    id: str
    level: int
    title: str
    data: dict


class UpdateStatusRequest(BaseModel):
    status: str


@app.post("/api/readings")
def save_reading_endpoint(req: SaveReadingRequest):
    record = storage.save_reading(req.id, req.level, req.title, req.data)
    return {"status": "success", "reading": record}


@app.get("/api/readings")
def list_readings(level: Optional[int] = None):
    readings = storage.get_readings(level)
    return {"status": "success", "readings": readings}


@app.patch("/api/readings/{reading_id}/status")
def update_reading_status(reading_id: str, req: UpdateStatusRequest):
    record = storage.update_status(reading_id, req.status)
    if not record:
        raise HTTPException(status_code=404, detail="Reading not found")
    return {"status": "success", "reading": record}


@app.delete("/api/readings/{reading_id}")
def delete_reading_endpoint(reading_id: str):
    deleted = storage.delete_reading(reading_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Reading not found")
    return {"status": "success"}


@app.get("/api/readings/stats")
def readings_stats():
    stats = storage.get_stats()
    return {"status": "success", "stats": stats}


# ─── Static File Serving (Production + Dev) ─────────────────────
# Priority: 1) backend/dist/ (ARM production) 2) ../frontend/dist (dev)

from fastapi.responses import FileResponse

_backend_root = os.path.dirname(os.path.dirname(__file__))
_prod_dist = os.path.join(_backend_root, "dist")
_dev_dist = os.path.join(_backend_root, "..", "frontend", "dist")

DIST_DIR: Optional[str] = None
if os.path.isdir(_prod_dist):
    DIST_DIR = _prod_dist
    print(f"[Static] Serving production build from: {_prod_dist}")
elif os.path.isdir(_dev_dist):
    DIST_DIR = _dev_dist
    print(f"[Static] Serving dev build from: {_dev_dist}")
else:
    print("[Static] No dist/ folder found. Frontend not served.")

if DIST_DIR:
    # Catch-all for React Router (must be before static mount)
    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        """Serve React SPA — return index.html for non-API, non-file routes."""
        # If it's an API route, skip (already handled above)
        if full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="Not found")
        # Try to serve the exact file (JS, CSS, images, etc.)
        file_path = os.path.join(DIST_DIR, full_path)
        if os.path.isfile(file_path):
            return FileResponse(file_path)
        # Fall back to index.html for React Router
        index_path = os.path.join(DIST_DIR, "index.html")
        if os.path.isfile(index_path):
            return FileResponse(index_path)
        raise HTTPException(status_code=404, detail="Not found")

