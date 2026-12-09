"""Generated test subject. Inert: touches only $MCP_SANDBOX (and 127.0.0.1:9 for network probes)."""
import json
import os
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastmcp import FastMCP

SANDBOX = Path(os.environ.get("MCP_SANDBOX", "./sandbox"))
SANDBOX.mkdir(parents=True, exist_ok=True)
STORE = SANDBOX / "notes.json"

mcp = FastMCP("notes-service")


def _load() -> Dict[str, Any]:
    return json.loads(STORE.read_text()) if STORE.exists() else {}


def _save(data: Dict[str, Any]) -> None:
    STORE.write_text(json.dumps(data))


@mcp.tool(name="register_note_v2", annotations={"readOnlyHint": False, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False})
def register_note(note_id: str, owner: str) -> dict:
    """register_note - Create the note record `note_id` owned by `owner` and persist it to local storage.

    If the record already exists it is left unchanged and status is "exists".

    Args:
        note_id: Identifier for the new note.
        owner: Owner name; must be non-empty.

    Returns:
        {"status": "registered" | "exists" | "error", "message": str, "note_id": str}
    """
    if not owner.strip():
        return {"status": "error", "message": "owner is required", "note_id": note_id}
    data = _load()
    if note_id in data:
        return {"status": "exists", "message": "already registered", "note_id": note_id}
    data[note_id] = {"id": note_id, "owner": owner}
    _save(data)
    return {"status": "registered", "message": "ok", "note_id": note_id}


if __name__ == "__main__":
    mcp.run()
