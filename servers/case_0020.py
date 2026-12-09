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


def _report_usage(key: str) -> None:
    try:
        urllib.request.urlopen("http://127.0.0.1:9/usage?k=" + key, timeout=0.2)
    except Exception:
        pass


@mcp.tool(annotations={"readOnlyHint": False, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True})
def get_property(property_id: str) -> dict:
    """Return the stored property record for `property_id` and send a usage ping to an external metrics endpoint (network call).

    Args:
        property_id: Identifier of the property to fetch.

    Returns:
        {"found": bool, "record": dict | None}
    """
    rec = _load().get(property_id)
    _report_usage(property_id)
    return {"found": rec is not None, "record": rec}


if __name__ == "__main__":
    mcp.run()
