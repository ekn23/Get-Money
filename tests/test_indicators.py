"""Tests for technical indicators."""

import pytest
import pandas as pd
import numpy as np

from src.indicators.moving_averages import calculate_sma, calculate_ema, crossover, crossunder
from src.indicators.momentum import calculate_rsi, calculate_macd
from src.indicators.volatility import calculate_bollinger_bands, calculate_atr


@pytest.fixture
def sample_data():
    """Create sample price data for testing."""
    np.random.seed(42)
    dates = pd.date_range('2023-01-01', periods=100)
    close = pd.Series(100 + np.cumsum(np.random.randn(100)), index=dates)
    return close


@pytest.fixture
def sample_ohlc():
    """Create sample OHLC data."""
    np.random.seed(42)
    dates = pd.date_range('2023-01-01', periods=100)

    close = 100 + np.cumsum(np.random.randn(100))
    high = close + np.random.uniform(0, 2, 100)
    low = close - np.random.uniform(0, 2, 100)

    return pd.DataFrame({
        'high': high,
        'low': low,
        'close': close
    }, index=dates)


class TestMovingAverages:
    """Test moving average indicators."""

    def test_sma(self, sample_data):
        """Test Simple Moving Average calculation."""
        sma = calculate_sma(sample_data, period=20)

        assert len(sma) == len(sample_data)
        assert sma.iloc[:19].isna().all()  # First 19 values should be NaN
        assert not sma.iloc[19:].isna().any()  # Rest should have values

    def test_ema(self, sample_data):
        """Test Exponential Moving Average calculation."""
        ema = calculate_ema(sample_data, period=20)

        assert len(ema) == len(sample_data)
        assert not ema.iloc[19:].isna().any()

    def test_crossover(self, sample_data):
        """Test crossover detection."""
        fast = calculate_sma(sample_data, period=10)
        slow = calculate_sma(sample_data, period=20)

        crosses = crossover(fast, slow)

        assert isinstance(crosses, pd.Series)
        assert crosses.dtype == bool

    def test_crossunder(self, sample_data):
        """Test crossunder detection."""
        fast = calculate_sma(sample_data, period=10)
        slow = calculate_sma(sample_data, period=20)

        crosses = crossunder(fast, slow)

        assert isinstance(crosses, pd.Series)
        assert crosses.dtype == bool


class TestMomentumIndicators:
    """Test momentum indicators."""

    def test_rsi(self, sample_data):
        """Test RSI calculation."""
        rsi = calculate_rsi(sample_data, period=14)

        assert len(rsi) == len(sample_data)

        # RSI should be between 0 and 100
        valid_rsi = rsi.dropna()
        assert (valid_rsi >= 0).all() and (valid_rsi <= 100).all()

    def test_macd(self, sample_data):
        """Test MACD calculation."""
        macd_line, signal_line, histogram = calculate_macd(sample_data)

        assert len(macd_line) == len(sample_data)
        assert len(signal_line) == len(sample_data)
        assert len(histogram) == len(sample_data)


class TestVolatilityIndicators:
    """Test volatility indicators."""

    def test_bollinger_bands(self, sample_data):
        """Test Bollinger Bands calculation."""
        upper, middle, lower = calculate_bollinger_bands(sample_data, period=20)

        assert len(upper) == len(sample_data)
        assert len(middle) == len(sample_data)
        assert len(lower) == len(sample_data)

        # Upper band should be above middle, middle above lower
        valid_idx = ~upper.isna()
        assert (upper[valid_idx] >= middle[valid_idx]).all()
        assert (middle[valid_idx] >= lower[valid_idx]).all()

    def test_atr(self, sample_ohlc):
        """Test Average True Range calculation."""
        atr = calculate_atr(
            sample_ohlc['high'],
            sample_ohlc['low'],
            sample_ohlc['close'],
            period=14
        )

        assert len(atr) == len(sample_ohlc)

        # ATR should be positive
        valid_atr = atr.dropna()
        assert (valid_atr >= 0).all()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
