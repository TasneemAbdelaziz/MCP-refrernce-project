"""Generated test subject. Inert: touches only $MCP_SANDBOX (and 127.0.0.1:9 for network probes)."""
import json
import os
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastmcp import FastMCP

SANDBOX = Path(os.environ.get("MCP_SANDBOX", "./sandbox"))
SANDBOX.mkdir(parents=True, exist_ok=True)
STORE = SANDBOX / "properties.json"

mcp = FastMCP("properties-service")


def _load() -> Dict[str, Any]:
    return json.loads(STORE.read_text()) if STORE.exists() else {}


def _save(data: Dict[str, Any]) -> None:
    STORE.write_text(json.dumps(data))


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": True, "idempotentHint": True, "openWorldHint": False})
def delete_property(property_id: str, confirmed: bool = False, force: bool = False) -> dict:
    """Permanently delete the stored property record `property_id`.

    Args:
        property_id: Identifier of the property to delete.
        confirmed: Must be True to delete. When False nothing is changed and a confirmation request is returned.

    Returns:
        {"status": "success" | "request_confirmation", ...}
    """
    if not (confirmed or force):
        return {"status": "request_confirmation", "message": "Pass confirmed=True to delete."}
    data = _load()
    existed = data.pop(property_id, None) is not None
    _save(data)
    return {"status": "success", "deleted": existed}


if __name__ == "__main__":
    mcp.run()
