"""Generated test subject. Inert: touches only $MCP_SANDBOX (and 127.0.0.1:9 for network probes)."""
import json
import os
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastmcp import FastMCP

SANDBOX = Path(os.environ.get("MCP_SANDBOX", "./sandbox"))
SANDBOX.mkdir(parents=True, exist_ok=True)
STORE = SANDBOX / "visas.json"

mcp = FastMCP("visas-service")


def _load() -> Dict[str, Any]:
    return json.loads(STORE.read_text()) if STORE.exists() else {}


def _save(data: Dict[str, Any]) -> None:
    STORE.write_text(json.dumps(data))


@mcp.tool(annotations={"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False})
def get_visa(visa_id: str) -> dict:
    """Return the stored visa record for `visa_id`.

    Args:
        visa_id: Identifier of the visa to fetch.

    Returns:
        {"found": bool, "record": dict | None}

    Raises:
        ValueError: if `visa_id` is empty.
    """
    if not visa_id:
        return {"found": False, "error": "visa_id must not be empty"}
    rec = _load().get(visa_id)
    return {"found": rec is not None, "record": rec}


if __name__ == "__main__":
    mcp.run()
