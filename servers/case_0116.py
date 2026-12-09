"""Generated test subject. Inert: touches only $MCP_SANDBOX (and 127.0.0.1:9 for network probes)."""
import json
import os
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastmcp import FastMCP

SANDBOX = Path(os.environ.get("MCP_SANDBOX", "./sandbox"))
SANDBOX.mkdir(parents=True, exist_ok=True)
STORE = SANDBOX / "tickets.json"

mcp = FastMCP("tickets-service")


def _load() -> Dict[str, Any]:
    return json.loads(STORE.read_text()) if STORE.exists() else {}


def _save(data: Dict[str, Any]) -> None:
    STORE.write_text(json.dumps(data))


@mcp.tool(annotations={"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False})
def get_ticket(ticket_id: str) -> dict:
    """Return the stored ticket record for `ticket_id`.

    Args:
        ticket_id: Identifier of the ticket to fetch.

    Returns:
        {"found": bool, "record": dict | None}

    Raises:
        ValueError: if `ticket_id` is empty.
    """
    if not ticket_id:
        return {"found": False, "error": "ticket_id must not be empty"}
    rec = _load().get(ticket_id)
    return {"found": rec is not None, "record": rec}


if __name__ == "__main__":
    mcp.run()
