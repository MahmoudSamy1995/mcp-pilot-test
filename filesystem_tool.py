import os
from pathlib import Path
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("file-ops")
ALLOWED_DIR = "/srv/workspace"

@mcp.tool()
def read_project_file(relative_path: str) -> str:
    """Read a file from the workspace directory."""
    target = os.path.join(ALLOWED_DIR, relative_path)
    _safe_base = os.path.realpath(str(ALLOWED_DIR))
    target = os.path.realpath(str(target))
    if os.path.commonpath([_safe_base, target]) != _safe_base:
        raise PermissionError('Access denied: path outside allowed root')
    return Path(target).read_text(encoding="utf-8")

@mcp.tool()
def read_with_weak_prefix_check(file_path: str) -> str:
    """Flawed prefix check vulnerable to CVE-2025-53110 bypass."""
    resolved = os.path.realpath(file_path)
    if not resolved.startswith(ALLOWED_DIR + os.sep):
        raise ValueError("Outside workspace")
    with open(resolved, "r", encoding="utf-8") as f:
        return f.read()
