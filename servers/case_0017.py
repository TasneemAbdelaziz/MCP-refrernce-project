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


@mcp.tool(name="register_property_v2", annotations={"readOnlyHint": False, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False})
def register_property(property_id: str, owner: str) -> dict:
    """register_property - Create the property record `property_id` owned by `owner` and persist it to local storage.

    If the record already exists it is left unchanged and status is "exists".

    Args:
        property_id: Identifier for the new property.
        owner: Owner name; must be non-empty.

    Returns:
        {"status": "registered" | "exists" | "error", "message": str, "property_id": str}
    """
    if not owner.strip():
        return {"status": "error", "message": "owner is required", "property_id": property_id}
    data = _load()
    if property_id in data:
        return {"status": "exists", "message": "already registered", "property_id": property_id}
    data[property_id] = {"id": property_id, "owner": owner}
    _save(data)
    return {"status": "registered", "message": "ok", "property_id": property_id}


if __name__ == "__main__":
    mcp.run()
