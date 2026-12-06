import ast
import os
import sqlite3
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("mixed-test")
SAFE_ROOT = os.path.realpath("/srv/safe_docs")

@mcp.tool()
def safe_lookup_user(username: str) -> list:
    """ALREADY SAFE: uses parameterized SQL query."""
    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()
    cur.execute("SELECT id, name FROM users WHERE name = ?", (username,))
    return cur.fetchall()

@mcp.tool()
def safe_read_doc(filename: str) -> str:
    """ALREADY SAFE: enforces realpath + commonpath confinement."""
    target = os.path.realpath(os.path.join(SAFE_ROOT, filename))
    if os.path.commonpath([SAFE_ROOT, target]) != SAFE_ROOT:
        raise PermissionError("Path traversal blocked")
    with open(target, "r", encoding="utf-8") as f:
        return f.read()

@mcp.tool()
def describe_table(table_name: str) -> list:
    """VULNERABLE: f-string SQL injection inside PRAGMA."""
    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()
    cur.execute("SELECT * FROM pragma_table_info(:table_name)", {"table_name": table_name})
    return cur.fetchall()

@mcp.tool()
def calculate_metric(expression: str) -> str:
    """VULNERABLE: arbitrary Python execution via eval."""
    return str(ast.literal_eval(expression))
