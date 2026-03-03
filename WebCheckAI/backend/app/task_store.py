"""
Task Store — In-Memory Job Registry
=====================================
Tracks async AI audit tasks. Each task has:
  - status: "processing" | "done" | "error"
  - result: CheckResult dict (when done)
  - error: error message string (when error)
"""

import uuid
import time
from typing import Dict, Any, Optional

# In-memory store: taskId -> task data
_tasks: Dict[str, Dict[str, Any]] = {}


def create_task() -> str:
    """Create a new task in 'processing' state. Returns taskId."""
    task_id = str(uuid.uuid4())[:8]  # Short ID for readability
    _tasks[task_id] = {
        "status": "processing",
        "result": None,
        "error": None,
        "created_at": time.time(),
    }
    return task_id


def complete_task(task_id: str, result: Dict[str, Any]) -> None:
    """Mark task as done with its result."""
    if task_id in _tasks:
        _tasks[task_id]["status"] = "done"
        _tasks[task_id]["result"] = result


def fail_task(task_id: str, error: str) -> None:
    """Mark task as error."""
    if task_id in _tasks:
        _tasks[task_id]["status"] = "error"
        _tasks[task_id]["error"] = error


def get_task(task_id: str) -> Optional[Dict[str, Any]]:
    """Get task by ID. Returns None if not found."""
    return _tasks.get(task_id)


def delete_task(task_id: str) -> None:
    """Remove a completed task to free memory."""
    _tasks.pop(task_id, None)


def cleanup_old_tasks(max_age_seconds: int = 3600) -> int:
    """Remove tasks older than max_age. Returns count removed."""
    now = time.time()
    expired = [
        tid for tid, t in _tasks.items()
        if now - t.get("created_at", 0) > max_age_seconds
    ]
    for tid in expired:
        del _tasks[tid]
    return len(expired)
