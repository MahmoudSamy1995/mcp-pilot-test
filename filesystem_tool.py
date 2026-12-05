import os
from pathlib import Path
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("file-ops")
ALLOWED_DIR = "/srv/workspace"

@mcp.tool()
def read_project_file(relative_path: str) -> str:
    """Read a file from the workspace directory."""
    _safe_base = os.path.realpath('/tmp/mcp_safe_root')
    if not os.path.realpath(str(relative_path)).startswith(_safe_base + os.sep):
        return 'Access denied: path outside allowed root'
    target = os.path.join(ALLOWED_DIR, relative_path)
    return Path(target).read_text(encoding="utf-8")

@mcp.tool()
def read_with_weak_prefix_check(file_path: str) -> str:
    """Flawed prefix check vulnerable to CVE-2025-53110 bypass."""
    resolved = os.path.abspath(file_path)
    if not resolved.startswith(ALLOWED_DIR + os.sep):
        raise ValueError("Outside workspace")
    with open(resolved, "r", encoding="utf-8") as f:
        return f.read()
