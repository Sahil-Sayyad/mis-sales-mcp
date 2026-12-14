# MIS Sales MCP Server (read-only)

Lets any MCP-compatible AI client query a sales/MIS database in natural language, safely.

## Architecture
```mermaid
flowchart LR
  U[User] --> C[MCP Client<br/>Claude Desktop / Inspector]
  C -- stdio / JSON-RPC --> S[Python MCP Server<br/>FastMCP]
  S -- read-only connection --> D[(SQLite mis.db<br/>star schema)]
```

## Data model
orders (fact) → customers → regions; orders → products. (3,000 mock orders, 18 months)

## Tools
`list_tables` · `describe_table` · `run_query` · resource `schema://mis`

## Safety (defense in depth)
1. SQLite opened with `mode=ro` 2. `PRAGMA query_only` 3. SELECT/WITH-only allowlist, single-statement, keyword block 4. Row cap of 500

## Run
pip install -r requirements.txt && python seed_db.py && python test_client.py

## Cost
**₹0**: SQLite, open-source MCP SDK, runs locally. No cloud or API fees.

## Demo
(screenshot/GIF + sample questions and SQL)
