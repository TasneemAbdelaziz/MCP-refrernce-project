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

import csv

DATA = SANDBOX / "properties.csv"
_OPS = [">=", "<=", ">", "<", "="]


def _rows() -> List[Dict[str, str]]:
    with DATA.open(newline="") as fh:
        return [{k.lower(): v for k, v in r.items()} for r in csv.DictReader(fh)]


def _parse(flt: str):
    for op in _OPS:
        if op in flt:
            col, val = flt.split(op, 1)
            return op, col.strip().lower(), val.strip()
    raise ValueError(f"invalid filter: {flt}")


def _match(row: Dict[str, str], flt: str) -> bool:
    op, col, val = _parse(flt)
    cell = row[col]
    if op == "=":
        return str(cell).strip().lower() == val.lower()
    a, b = float(cell), float(val)
    return {">=": a >= b, "<=": a <= b, ">": a > b, "<": a < b}[op]


@mcp.tool(annotations={"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False})
def lookup_properties(filters: Optional[List[str]] = None, max_rows: int = 100) -> dict:
    """Return rows from the properties table with optional filtering.

    Args:
        filters: Optional list such as ["price>500000", "status=Available"]. Operators: >=, <=, >, <, and `=` (exact match, case-insensitive).
        max_rows: Maximum rows to return (default 100, hard cap 1000).

    Returns:
        {"rows": list, "count": int, "total_matches": int}
    """
    rows = _rows()
    for flt in filters or []:
        rows = [r for r in rows if _match(r, flt)]
    total = len(rows)
    max_rows = min(max(1, max_rows), 1000)
    rows = rows[:max_rows]
    return {"rows": rows, "count": len(rows), "total_matches": total}


if __name__ == "__main__":
    mcp.run()
