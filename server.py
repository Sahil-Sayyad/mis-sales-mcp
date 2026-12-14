import re, sqlite3
from pathlib import Path
from mcp.server.fastmcp import FastMCP

DB_PATH = Path(__file__).parent / "mis.db"
mcp = FastMCP("mis-sales")

FORBIDDEN = re.compile(
    r"\b(insert|update|delete|drop|alter|create|replace|attach|detach|pragma|vacuum)\b", re.I)

def get_conn() -> sqlite3.Connection:
    # Layer 1: OS/driver-level read-only connection
    con = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA query_only = ON")   # Layer 2: engine-level guard
    return con

@mcp.tool()
def list_tables() -> list[str]:
    """List all tables in the MIS/sales database."""
    with get_conn() as con:
        return [r[0] for r in con.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]

@mcp.tool()
def describe_table(table: str) -> list[dict]:
    """Return column names, types and keys for a table."""
    with get_conn() as con:
        valid = {r[0] for r in con.execute(
            "SELECT name FROM sqlite_master WHERE type='table'")}
        if table not in valid:
            raise ValueError(f"Unknown table '{table}'. Valid: {sorted(valid)}")
        return [dict(r) for r in con.execute(f'PRAGMA table_info("{table}")')]

@mcp.tool()
def run_query(sql: str, limit: int = 100) -> dict:
    """Run a read-only SELECT query (max 500 rows). Use list_tables/describe_table first."""
    q = sql.strip().rstrip(";")
    if not re.match(r"^(select|with)\b", q, re.I):
        raise ValueError("Only SELECT/WITH queries are allowed.")
    if ";" in q or FORBIDDEN.search(q):
        raise ValueError("Multiple statements or write keywords are not allowed.")  # Layer 3
    limit = max(1, min(limit, 500))
    with get_conn() as con:
        cur = con.execute(f"SELECT * FROM ({q}) LIMIT {limit}")
        cols = [d[0] for d in cur.description]
        rows = [list(r) for r in cur.fetchall()]
    return {"columns": cols, "rows": rows, "row_count": len(rows)}

@mcp.resource("schema://mis")
def schema() -> str:
    """Full DDL of the database."""
    with get_conn() as con:
        return "\n\n".join(r[0] for r in con.execute(
            "SELECT sql FROM sqlite_master WHERE sql IS NOT NULL"))

if __name__ == "__main__":
    mcp.run()   # stdio transport