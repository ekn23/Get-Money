"""Momentum indicators like RSI and MACD."""

import pandas as pd
import numpy as np
from typing import Tuple


def calculate_rsi(data: pd.Series, period: int = 14) -> pd.Series:
    """
    Calculate Relative Strength Index.

    Args:
        data: Price data series
        period: Period for RSI calculation (default: 14)

    Returns:
        RSI values as pandas Series (0-100)
    """
    # Calculate price changes
    delta = data.diff()

    # Separate gains and losses
    gains = delta.where(delta > 0, 0)
    losses = -delta.where(delta < 0, 0)

    # Calculate average gains and losses
    avg_gains = gains.rolling(window=period).mean()
    avg_losses = losses.rolling(window=period).mean()

    # Calculate RS and RSI
    rs = avg_gains / avg_losses
    rsi = 100 - (100 / (1 + rs))

    return rsi


def calculate_macd(
    data: pd.Series,
    fast_period: int = 12,
    slow_period: int = 26,
    signal_period: int = 9
) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Calculate MACD (Moving Average Convergence Divergence).

    Args:
        data: Price data series
        fast_period: Fast EMA period (default: 12)
        slow_period: Slow EMA period (default: 26)
        signal_period: Signal line EMA period (default: 9)

    Returns:
        Tuple of (MACD line, Signal line, Histogram)
    """
    # Calculate EMAs
    fast_ema = data.ewm(span=fast_period, adjust=False).mean()
    slow_ema = data.ewm(span=slow_period, adjust=False).mean()

    # MACD line
    macd_line = fast_ema - slow_ema

    # Signal line
    signal_line = macd_line.ewm(span=signal_period, adjust=False).mean()

    # Histogram
    histogram = macd_line - signal_line

    return macd_line, signal_line, histogram


class RSI:
    """Relative Strength Index indicator."""

    def __init__(self, period: int = 14):
        """
        Initialize RSI indicator.

        Args:
            period: Period for RSI calculation
        """
        self.period = period
        self.name = f"RSI_{period}"
        self.overbought_level = 70
        self.oversold_level = 30

    def calculate(self, data: pd.Series) -> pd.Series:
        """Calculate RSI on given data."""
        return calculate_rsi(data, self.period)

    def is_overbought(self, rsi_value: float) -> bool:
        """Check if RSI indicates overbought conditions."""
        return rsi_value > self.overbought_level

    def is_oversold(self, rsi_value: float) -> bool:
        """Check if RSI indicates oversold conditions."""
        return rsi_value < self.oversold_level


class MACD:
    """MACD indicator."""

    def __init__(
        self,
        fast_period: int = 12,
        slow_period: int = 26,
        signal_period: int = 9
    ):
        """
        Initialize MACD indicator.

        Args:
            fast_period: Fast EMA period
            slow_period: Slow EMA period
            signal_period: Signal line EMA period
        """
        self.fast_period = fast_period
        self.slow_period = slow_period
        self.signal_period = signal_period
        self.name = f"MACD_{fast_period}_{slow_period}_{signal_period}"

    def calculate(self, data: pd.Series) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """Calculate MACD on given data."""
        return calculate_macd(
            data,
            self.fast_period,
            self.slow_period,
            self.signal_period
        )

    def get_signal(self, macd_line: float, signal_line: float, histogram: float) -> str:
        """
        Get trading signal from MACD values.

        Returns:
            'BUY' if bullish crossover, 'SELL' if bearish crossover, 'HOLD' otherwise
        """
        if histogram > 0 and macd_line > signal_line:
            return "BUY"
        elif histogram < 0 and macd_line < signal_line:
            return "SELL"
        return "HOLD"
