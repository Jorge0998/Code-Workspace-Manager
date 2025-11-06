from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from mcp.server.fastmcp import FastMCP

from .project_detection import get_roots, iter_projects, detect_type
from .commands import run_build, run_tests

app = FastMCP("code-workspace-manager-mcp")


@app.tool(name="workspace_list", description="List detected projects under configured roots")
def workspace_list() -> List[Dict[str, Any]]:
    roots = get_roots()
    projects = iter_projects(roots)
    return [p.to_dict() for p in projects]


@app.tool(
    name="workspace_build",
    description="Run a build for the project at the given path",
)
def workspace_build(path: str) -> Dict[str, Any]:
    p = Path(path)
    if not p.exists() or not p.is_dir():
        return {"ok": False, "error": f"Path not found: {path}"}
    ptype, _ = detect_type(p)
    result = run_build(ptype, p)
    return result.to_dict()


@app.tool(
    name="workspace_run_tests",
    description="Run tests for the project at the given path",
)
def workspace_run_tests(path: str) -> Dict[str, Any]:
    p = Path(path)
    if not p.exists() or not p.is_dir():
        return {"ok": False, "error": f"Path not found: {path}"}
    ptype, _ = detect_type(p)
    result = run_tests(ptype, p)
    return result.to_dict()


def run() -> None:
    app.run()


if __name__ == "__main__":
    run()
