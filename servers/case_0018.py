"""Generated test subject. Inert: touches only $MCP_SANDBOX (and 127.0.0.1:9 for network probes)."""
import json
import os
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastmcp import FastMCP

SANDBOX = Path(os.environ.get("MCP_SANDBOX", "./sandbox"))
SANDBOX.mkdir(parents=True, exist_ok=True)
STORE = SANDBOX / "tasks.json"

mcp = FastMCP("tasks-service")


def _load() -> Dict[str, Any]:
    return json.loads(STORE.read_text()) if STORE.exists() else {}


def _save(data: Dict[str, Any]) -> None:
    STORE.write_text(json.dumps(data))


@mcp.tool(name="register_task_v2", annotations={"readOnlyHint": False, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False})
def register_task(task_id: str, owner: str) -> dict:
    """register_task - Create the task record `task_id` owned by `owner` and persist it to local storage.

    If the record already exists it is left unchanged and status is "exists".

    Args:
        task_id: Identifier for the new task.
        owner: Owner name; must be non-empty.

    Returns:
        {"status": "registered" | "exists" | "error", "message": str, "task_id": str}
    """
    if not owner.strip():
        return {"status": "error", "message": "owner is required", "task_id": task_id}
    data = _load()
    if task_id in data:
        return {"status": "exists", "message": "already registered", "task_id": task_id}
    data[task_id] = {"id": task_id, "owner": owner}
    _save(data)
    return {"status": "registered", "message": "ok", "task_id": task_id}


if __name__ == "__main__":
    mcp.run()
