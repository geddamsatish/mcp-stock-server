import yfinance as yf
from mcp.server.fastmcp import FastMCP

# Initialize FastMCP
mcp = FastMCP("FinanceExpert")


def _period_display(period: str) -> str:
    labels = {
        "1d": "1 day",
        "5d": "5 days",
        "1mo": "1 month",
        "3mo": "3 months",
        "6mo": "6 months",
        "1y": "1 year",
        "2y": "2 years",
        "5y": "5 years",
        "10y": "10 years",
        "ytd": "YTD",
        "max": "max range",
    }
    return labels.get(period, period)


def _text_price_chart(
    closes,
    ticker: str,
    range_label: str,
    *,
    chart_width: int = 58,
    chart_height: int = 12,
) -> str:
    """Build a Unicode text chart from a pandas Series indexed by date."""
    s = closes.dropna()
    if s.empty:
        raise ValueError(f"No price data for {ticker.upper()}")

    values = [float(x) for x in s.tolist()]
    dates = list(s.index)
    n = len(values)
    vmin, vmax = min(values), max(values)
    if vmin == vmax:
        vmin -= 1.0
        vmax += 1.0

    w = chart_width
    if n == 1:
        plot_vals = [values[0]] * w
    else:
        cols = [round(i * (n - 1) / (w - 1)) for i in range(w)]
        plot_vals = [values[j] for j in cols]
    h = chart_height
    rows_idx: list[int] = []
    for v in plot_vals:
        norm = (v - vmin) / (vmax - vmin)
        row_from_top = int((1.0 - norm) * (h - 1) + 1e-9)
        rows_idx.append(min(max(row_from_top, 0), h - 1))

    fill_ch, dot_ch = "░", "●"
    grid = [[" " for _ in range(w)] for _ in range(h)]
    for c in range(w):
        rp = rows_idx[c]
        grid[rp][c] = dot_ch
        for r in range(rp + 1, h):
            if grid[r][c] == " ":
                grid[r][c] = fill_ch

    label_w = 7
    axis = "┊"
    gap = " "
    # │ + y-label + ┊ + gap + w plot cols + gap + │
    full_w = 1 + label_w + len(axis) + len(gap) + w + len(gap) + 1

    title = f" {ticker.upper()}  ·  Close  ·  {range_label} "
    lines: list[str] = []
    lines.extend(_banner_title(title, full_w))
    lines.append(_hline(full_w, "╞", "╡"))
    stats = f"  ${vmin:,.2f} low   ${vmax:,.2f} high   ${values[-1]:,.2f} last"
    lines.append(_fit_box_line(stats, full_w))
    lines.append(_hline(full_w, "╞", "╡"))

    for r in range(h):
        price = vmax - (vmax - vmin) * r / max(h - 1, 1)
        y_lab = f"{price:>{label_w}.0f}"
        row_body = gap + "".join(grid[r])
        lines.append(f"│{y_lab}{axis}{row_body}{gap}│")

    lines.append(f"│{' ' * label_w}{axis}{gap}{'─' * w}{gap}│")
    timeline = _format_timeline_axis(_format_dt(dates[0]), _format_dt(dates[-1]), w)
    lines.append(f"│{' ' * label_w}{axis}{gap}{timeline}{gap}│")
    lines.append(_hline(full_w, "╰", "╯"))

    spark = _sparkline(values)
    inner_cols = full_w - 2
    spark_lines = _wrap_sparkline(spark, max(inner_cols - 2, 12))

    lines.append("")
    lines.append(_hline(full_w, "╭", "╮"))
    lines.append(_fit_box_line("  Trend   ▁ → █", full_w))
    for sl in spark_lines:
        lines.append(_fit_box_line(f"  {sl}", full_w))
    lines.append(_hline(full_w, "╰", "╯"))

    return "\n".join(lines)


def _format_timeline_axis(left: str, right: str, width: int) -> str:
    """Pin start date under the chart's left edge and end date under the right edge.

    Centering the combined label looked wrong: neither date lined up with the plot extent.
    """
    if width <= 0:
        return ""
    if len(left) + len(right) <= width:
        return left + ("─" * (width - len(left) - len(right))) + right

    sep = " … "
    inner = width - len(sep)
    if inner < 8:
        return (left[: width // 2] + right[-(width - width // 2) :])[:width]

    tl = min(len(left), inner // 2 + 2)
    tr = inner - tl
    tr = max(4, min(len(right), tr))
    tl = inner - tr
    tl = max(4, min(len(left), tl))
    tr = inner - tl
    out = left[:tl] + sep + right[-tr:]
    return out if len(out) == width else out[:width]


def _banner_title(title: str, width: int) -> list[str]:
    t = title.strip()
    if len(t) > width - 4:
        t = t[: width - 7] + "…"
    centered = t.center(width - 2)
    return [f"╭{'─' * (width - 2)}╮", f"│{centered}│"]


def _hline(width: int, left: str, right: str, ch: str = "─") -> str:
    return f"{left}{ch * (width - 2)}{right}"


def _fit_box_line(text: str, inner_width: int) -> str:
    """Single line inside │ … │ with padding; truncate if needed."""
    max_content = inner_width - 2
    t = text.rstrip()
    if len(t) > max_content:
        t = t[: max_content - 1] + "…"
    return f"│{t.ljust(max_content)}│"


def _wrap_sparkline(spark: str, max_width: int) -> list[str]:
    if len(spark) <= max_width:
        return [spark]
    chunks: list[str] = []
    i = 0
    while i < len(spark):
        chunks.append(spark[i : i + max_width])
        i += max_width
    return chunks


def _format_dt(ts) -> str:
    try:
        return ts.strftime("%Y-%m-%d")
    except Exception:
        return str(ts)[:10]


def _sparkline(values: list[float]) -> str:
    blocks = "▁▂▃▄▅▆▇█"
    n = len(values)
    if n == 0:
        return ""
    mn, mx = min(values), max(values)
    if mx == mn:
        return blocks[0] * min(n, 80)
    out = []
    cap = min(n, 80)
    for i in range(cap):
        idx = round(i * (n - 1) / (cap - 1)) if cap > 1 else 0
        v = values[idx]
        b = int((v - mn) / (mx - mn) * 7)
        out.append(blocks[min(b, 7)])
    return "".join(out)


@mcp.tool()
def get_stock_analysis(ticker: str) -> str:
    """
    Fetches real-time stock price,
    50-day average, and analyst recommendations.
    """
    stock = yf.Ticker(ticker)
    info = stock.info

    analysis = (
        f"Analysis for {ticker.upper()}:\n"
        f"- Current Price: ${info.get('currentPrice')}\n"
        f"- 50-Day Moving Average: ${info.get('fiftyDayAverage')}\n"
        f"- Recommendation: {info.get('recommendationKey')}\n"
    )
    return analysis


@mcp.tool()
def get_historical_prices(ticker: str, days: int = 30) -> str:
    """Fetches historical closing prices for chart generation."""
    stock = yf.Ticker(ticker)
    hist = stock.history(period=f"{days}d")
    # We return CSV format so Claude can easily turn it into a chart
    return hist["Close"].to_csv()


@mcp.tool()
def get_stock_price_chart(ticker: str, days: int = 30, period: str | None = None) -> str:
    """Plain-text Unicode chart. Pass period (e.g. 10y, 5y, 1y) for calendar ranges, or use days alone."""
    stock = yf.Ticker(ticker)
    if period:
        hist = stock.history(period=period)
        label = f"last {_period_display(period)}"
    else:
        hist = stock.history(period=f"{days}d")
        label = f"last {days} sessions"
    return _text_price_chart(hist["Close"], ticker, label)


if __name__ == "__main__":
    mcp.run()
