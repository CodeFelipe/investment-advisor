"""
Stock Variation Module - Calculate and compare percentage variations across time horizons.
"""
from typing import List, Dict, Optional

import pandas as pd
import yfinance as yf


# Default tickers from the user's investment list
DEFAULT_TICKERS: List[str] = ["ABBV", "APH", "CRSP", "KMB", "KMI", "PLD", "VALE"]

# Variation periods: display label -> yfinance period string
VARIATION_PERIODS: Dict[str, str] = {
    "1D": "5d",    # Fetch 5 days so we always have at least 2 trading days
    "5D": "5d",
    "1M": "1mo",
    "3M": "3mo",
    "6M": "6mo",
    "YTD": "ytd",
    "1Y": "1y",
}


def calculate_variation(prices: pd.Series) -> Optional[float]:
    """
    Calculate percentage variation from the first to the last price in a series.

    Args:
        prices: Ordered price series (oldest first).

    Returns:
        Percentage variation rounded to 2 decimal places, or None if
        the series is too short or the start price is zero.
    """
    if prices is None or len(prices) < 2:
        return None
    start = float(prices.iloc[0])
    end = float(prices.iloc[-1])
    if start == 0:
        return None
    return round(((end - start) / start) * 100, 2)


def _fetch_variation_for_period(ticker: yf.Ticker, period_label: str, yf_period: str) -> Optional[float]:
    """
    Fetch historical closing prices for a period and return the variation.

    For the 1D label, only the last two available trading-day closes are used
    so that the result reflects a single-day change regardless of the wider
    fetch window.

    Args:
        ticker: An initialised yfinance Ticker object.
        period_label: Human-readable label (e.g. "1D").
        yf_period: Period string accepted by yfinance (e.g. "5d").

    Returns:
        Percentage variation or None on error / insufficient data.
    """
    try:
        hist = ticker.history(period=yf_period)
        if hist.empty or len(hist) < 2:
            return None
        closes = hist["Close"]
        if period_label == "1D":
            # Use only the last two closing prices for a one-day change
            closes = closes.iloc[-2:]
        return calculate_variation(closes)
    except Exception:
        return None


def get_stock_variations(tickers: List[str]) -> pd.DataFrame:
    """
    Fetch historical prices and calculate percentage variations for a list of tickers.

    Handles errors gracefully: if a ticker is invalid or data is unavailable,
    the corresponding cells are filled with None and a warning is printed.

    Args:
        tickers: List of stock ticker symbols (e.g. ["ABBV", "CRSP"]).

    Returns:
        DataFrame with columns: Ticker, Name, 1D, 5D, 1M, 3M, 6M, YTD, 1Y.
    """
    rows: List[Dict] = []

    for symbol in tickers:
        row: Dict = {"Ticker": symbol}
        try:
            stock = yf.Ticker(symbol)

            # Attempt to resolve the company name
            try:
                info = stock.info
                row["Name"] = info.get("longName") or info.get("shortName") or symbol
            except Exception:
                row["Name"] = symbol

            # Calculate variation for each period
            for period_label, yf_period in VARIATION_PERIODS.items():
                row[period_label] = _fetch_variation_for_period(stock, period_label, yf_period)

        except Exception as exc:
            print(f"Warning: Could not fetch data for {symbol}: {exc}")
            row["Name"] = symbol
            for period_label in VARIATION_PERIODS:
                row[period_label] = None

        rows.append(row)

    df = pd.DataFrame(rows)
    # Ensure consistent column order
    cols = ["Ticker", "Name"] + list(VARIATION_PERIODS.keys())
    df = df.reindex(columns=cols)
    return df


def format_variation_table(df: pd.DataFrame, sort_by: str = "1M") -> str:
    """
    Format a variation DataFrame as a human-readable table.

    Args:
        df: DataFrame produced by :func:`get_stock_variations`.
        sort_by: Column name to sort by in descending order (default "1M").
                 If the column does not exist, the original order is preserved.

    Returns:
        A string representation of the table ready to print.
    """
    if df.empty:
        return "No data available."

    period_cols = list(VARIATION_PERIODS.keys())

    display = df.copy()
    if sort_by in display.columns:
        display = display.sort_values(by=sort_by, ascending=False, na_position="last")

    # Format numeric percentage columns
    for col in period_cols:
        if col in display.columns:
            display[col] = display[col].apply(
                lambda x: f"{x:+.2f}%" if not pd.isna(x) else "N/A"
            )

    return display.to_string(index=False)
