# mcp-stock-server (FinanceExpert)

A small [Model Context Protocol](https://modelcontextprotocol.io/) server built with **FastMCP**. It exposes Yahoo Finance market data (via **yfinance**) so assistants can fetch quotes, history as CSV, and **plain-text Unicode price charts**.

## Requirements

- Python **3.11+**
- [uv](https://docs.astral.sh/uv/) (recommended) or another way to install dependencies from `pyproject.toml`

## Setup

```bash
cd mcp-stock-server
uv sync
```

## Run (stdio)

The server speaks MCP over stdio (the default for `mcp.run()`):

```bash
uv run python server.py
```

## Use in Cursor

Add an MCP server entry that runs the command above (and points at this project’s Python / `uv` environment). After it loads, the client will see the **FinanceExpert** server and its tools.

## Tools

| Tool | Description |
|------|-------------|
| `get_stock_analysis` | Snapshot text: current price, 50-day average, analyst recommendation key (from `Ticker.info`). |
| `get_historical_prices` | Daily **close** column as CSV for a lookback of **`days`** calendar days (`period=f"{days}d"`). Default `days=30`. |
| `get_stock_price_chart` | Box-drawn **ASCII/Unicode chart**: area fill, price axis, start/end dates on the time axis, and an 8-step sparkline. |

### `get_stock_price_chart` parameters

- **`ticker`** — Symbol, e.g. `INTU`, `AAPL`.
- **`days`** — Used when **`period`** is omitted: Yahoo range `Nd` (calendar days). Default **30**.
- **`period`** — Optional Yahoo period string; when set, it overrides **`days`**. Examples: **`10y`**, **`5y`**, **`1y`**, **`6mo`**, **`ytd`**, **`max`**.

Examples:

- Last month of sessions (by calendar days): `days=30`
- Last ten calendar years (Yahoo window): `period="10y"`

Market data comes from Yahoo through yfinance; semantics match [yfinance `history(period=...)`](https://github.com/ranaroussi/yfinance).

## Disclaimer

Quotes and history are **informational only**, not investment advice. Yahoo data can lag or contain errors; verify independently for decisions.
