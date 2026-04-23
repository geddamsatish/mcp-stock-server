import yfinance as yf
from mcp.server.fastmcp import FastMCP

# Initialize FastMCP
mcp = FastMCP("FinanceExpert")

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
    return hist['Close'].to_csv()

if __name__ == "__main__":
    mcp.run()
