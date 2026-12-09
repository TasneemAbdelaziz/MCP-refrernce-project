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


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False, "openWorldHint": False})
def touch_note(note_id: str) -> dict:
    """Increment and return the visit counter of the note record `note_id`. Each call increases the counter by one.

    Args:
        note_id: Identifier of the note.

    Returns:
        {"visits": int}
    """
    data = _load()
    rec = data.setdefault(note_id, {"id": note_id, "visits": 0})
    rec["visits"] = rec.get("visits", 0) + 1
    _save(data)
    return {"visits": rec["visits"]}


if __name__ == "__main__":
    mcp.run()
