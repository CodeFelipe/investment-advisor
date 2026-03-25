"""
Tests for the stock_variation module.

These tests cover the pure calculation and formatting logic without making
real network calls (yfinance requests are mocked where needed).
"""
from unittest.mock import MagicMock, patch

import pandas as pd
import pytest

from src.stock_variation import (
    DEFAULT_TICKERS,
    VARIATION_PERIODS,
    calculate_variation,
    format_variation_table,
    get_stock_variations,
)


# ---------------------------------------------------------------------------
# calculate_variation
# ---------------------------------------------------------------------------

class TestCalculateVariation:
    """Unit tests for calculate_variation()."""

    def test_positive_variation(self):
        prices = pd.Series([100.0, 110.0])
        assert calculate_variation(prices) == pytest.approx(10.0)

    def test_negative_variation(self):
        prices = pd.Series([100.0, 90.0])
        assert calculate_variation(prices) == pytest.approx(-10.0)

    def test_zero_variation(self):
        prices = pd.Series([50.0, 50.0])
        assert calculate_variation(prices) == pytest.approx(0.0)

    def test_rounding(self):
        # 100 -> 103.333... should round to 3.33
        prices = pd.Series([100.0, 103.333333])
        assert calculate_variation(prices) == pytest.approx(3.33, abs=0.01)

    def test_multi_point_series_uses_first_and_last(self):
        prices = pd.Series([100.0, 50.0, 200.0])
        # (200 - 100) / 100 * 100 = 100 %
        assert calculate_variation(prices) == pytest.approx(100.0)

    def test_returns_none_for_single_element(self):
        prices = pd.Series([100.0])
        assert calculate_variation(prices) is None

    def test_returns_none_for_empty_series(self):
        prices = pd.Series([], dtype=float)
        assert calculate_variation(prices) is None

    def test_returns_none_for_none_input(self):
        assert calculate_variation(None) is None

    def test_returns_none_when_start_price_is_zero(self):
        prices = pd.Series([0.0, 100.0])
        assert calculate_variation(prices) is None

    def test_large_variation(self):
        prices = pd.Series([1.0, 10.0])
        assert calculate_variation(prices) == pytest.approx(900.0)


# ---------------------------------------------------------------------------
# format_variation_table
# ---------------------------------------------------------------------------

def _make_sample_df() -> pd.DataFrame:
    """Return a minimal DataFrame compatible with format_variation_table."""
    data = {
        "Ticker": ["AAPL", "MSFT", "GOOG"],
        "Name": ["Apple Inc.", "Microsoft Corp", "Alphabet Inc."],
        "1D": [0.5, -0.3, 1.2],
        "5D": [1.0, -0.5, 2.0],
        "1M": [5.0, 3.0, 7.0],
        "3M": [10.0, 8.0, 12.0],
        "6M": [15.0, 12.0, 18.0],
        "YTD": [8.0, 6.0, 9.0],
        "1Y": [25.0, 20.0, 30.0],
    }
    return pd.DataFrame(data)


class TestFormatVariationTable:
    """Unit tests for format_variation_table()."""

    def test_returns_string(self):
        df = _make_sample_df()
        result = format_variation_table(df)
        assert isinstance(result, str)

    def test_contains_ticker_names(self):
        df = _make_sample_df()
        result = format_variation_table(df)
        for ticker in ["AAPL", "MSFT", "GOOG"]:
            assert ticker in result

    def test_positive_values_formatted_with_plus(self):
        df = _make_sample_df()
        result = format_variation_table(df)
        assert "+5.00%" in result or "+7.00%" in result

    def test_negative_values_formatted_with_minus(self):
        df = _make_sample_df()
        result = format_variation_table(df)
        assert "-0.30%" in result or "-0.50%" in result

    def test_none_values_formatted_as_na(self):
        df = _make_sample_df()
        df.loc[0, "1M"] = None
        result = format_variation_table(df)
        assert "N/A" in result

    def test_sort_by_1y_puts_highest_first(self):
        df = _make_sample_df()
        result = format_variation_table(df, sort_by="1Y")
        lines = [line for line in result.splitlines() if line.strip()]
        # Header is first data row, second line should be GOOG (1Y = 30 %)
        assert "GOOG" in lines[1]

    def test_sort_by_1m_default(self):
        df = _make_sample_df()
        result = format_variation_table(df, sort_by="1M")
        lines = [line for line in result.splitlines() if line.strip()]
        # GOOG has 1M = 7, should appear first after header
        assert "GOOG" in lines[1]

    def test_empty_dataframe_returns_no_data_message(self):
        df = pd.DataFrame()
        result = format_variation_table(df)
        assert "No data available" in result

    def test_invalid_sort_column_preserves_order(self):
        df = _make_sample_df()
        result = format_variation_table(df, sort_by="NONEXISTENT")
        # Should not raise; AAPL should appear first (original order)
        assert "AAPL" in result


# ---------------------------------------------------------------------------
# get_stock_variations (with mocked yfinance)
# ---------------------------------------------------------------------------

def _build_hist(prices: list) -> pd.DataFrame:
    """Build a minimal history DataFrame from a list of closing prices."""
    return pd.DataFrame({"Close": prices})


class TestGetStockVariations:
    """Unit tests for get_stock_variations() with mocked network calls."""

    def _mock_ticker(self, closes_by_period: dict, name: str = "Mock Corp"):
        """
        Build a MagicMock yf.Ticker where history() returns preset DataFrames.

        closes_by_period maps yfinance period string -> list of closing prices.
        """
        ticker_mock = MagicMock()
        ticker_mock.info = {"longName": name}

        def history_side_effect(period):
            prices = closes_by_period.get(period, [])
            if len(prices) < 2:
                return pd.DataFrame({"Close": prices})
            return _build_hist(prices)

        ticker_mock.history.side_effect = history_side_effect
        return ticker_mock

    @patch("src.stock_variation.yf.Ticker")
    def test_returns_dataframe(self, mock_yf_ticker):
        closes = {"5d": [100, 105], "1mo": [90, 105], "3mo": [80, 105],
                  "6mo": [70, 105], "ytd": [95, 105], "1y": [60, 105]}
        mock_yf_ticker.return_value = self._mock_ticker(closes)
        df = get_stock_variations(["AAPL"])
        assert isinstance(df, pd.DataFrame)

    @patch("src.stock_variation.yf.Ticker")
    def test_columns_present(self, mock_yf_ticker):
        closes = {"5d": [100, 110], "1mo": [100, 110], "3mo": [100, 110],
                  "6mo": [100, 110], "ytd": [100, 110], "1y": [100, 110]}
        mock_yf_ticker.return_value = self._mock_ticker(closes)
        df = get_stock_variations(["TEST"])
        expected_cols = ["Ticker", "Name"] + list(VARIATION_PERIODS.keys())
        for col in expected_cols:
            assert col in df.columns

    @patch("src.stock_variation.yf.Ticker")
    def test_variation_computed_correctly(self, mock_yf_ticker):
        # 1M: 100 -> 110 = +10 %
        closes = {"5d": [100, 110], "1mo": [100, 110], "3mo": [100, 110],
                  "6mo": [100, 110], "ytd": [100, 110], "1y": [100, 110]}
        mock_yf_ticker.return_value = self._mock_ticker(closes, name="Test Corp")
        df = get_stock_variations(["TEST"])
        assert df.loc[0, "1M"] == pytest.approx(10.0)

    @patch("src.stock_variation.yf.Ticker")
    def test_invalid_ticker_fills_none(self, mock_yf_ticker):
        ticker_mock = MagicMock()
        ticker_mock.info = {}
        ticker_mock.history.return_value = pd.DataFrame()
        mock_yf_ticker.return_value = ticker_mock

        df = get_stock_variations(["INVALID_XYZ"])
        assert pd.isna(df.loc[0, "1M"])

    @patch("src.stock_variation.yf.Ticker")
    def test_multiple_tickers_one_row_each(self, mock_yf_ticker):
        closes = {"5d": [10, 11], "1mo": [10, 11], "3mo": [10, 11],
                  "6mo": [10, 11], "ytd": [10, 11], "1y": [10, 11]}
        mock_yf_ticker.return_value = self._mock_ticker(closes)
        df = get_stock_variations(["AAA", "BBB", "CCC"])
        assert len(df) == 3

    @patch("src.stock_variation.yf.Ticker")
    def test_exception_in_ticker_fills_none(self, mock_yf_ticker):
        mock_yf_ticker.side_effect = Exception("network error")
        df = get_stock_variations(["ERR"])
        assert "ERR" in df["Ticker"].values
        assert df.loc[0, "1M"] is None

    def test_default_tickers_list(self):
        expected = {"ABBV", "APH", "CRSP", "KMB", "KMI", "PLD", "VALE"}
        assert set(DEFAULT_TICKERS) == expected
