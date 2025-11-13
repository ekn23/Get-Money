"""Moving Average indicators."""

import pandas as pd
import numpy as np
from typing import Union


def calculate_sma(data: pd.Series, period: int = 20) -> pd.Series:
    """
    Calculate Simple Moving Average.

    Args:
        data: Price data series
        period: Period for SMA calculation

    Returns:
        SMA values as pandas Series
    """
    return data.rolling(window=period).mean()


def calculate_ema(data: pd.Series, period: int = 20) -> pd.Series:
    """
    Calculate Exponential Moving Average.

    Args:
        data: Price data series
        period: Period for EMA calculation

    Returns:
        EMA values as pandas Series
    """
    return data.ewm(span=period, adjust=False).mean()


class SMA:
    """Simple Moving Average indicator."""

    def __init__(self, period: int = 20):
        """
        Initialize SMA indicator.

        Args:
            period: Period for SMA calculation
        """
        self.period = period
        self.name = f"SMA_{period}"

    def calculate(self, data: pd.Series) -> pd.Series:
        """Calculate SMA on given data."""
        return calculate_sma(data, self.period)


class EMA:
    """Exponential Moving Average indicator."""

    def __init__(self, period: int = 20):
        """
        Initialize EMA indicator.

        Args:
            period: Period for EMA calculation
        """
        self.period = period
        self.name = f"EMA_{period}"

    def calculate(self, data: pd.Series) -> pd.Series:
        """Calculate EMA on given data."""
        return calculate_ema(data, self.period)


def crossover(series1: pd.Series, series2: pd.Series) -> pd.Series:
    """
    Detect crossover points where series1 crosses above series2.

    Args:
        series1: First series (typically faster moving average)
        series2: Second series (typically slower moving average)

    Returns:
        Boolean series indicating crossover points
    """
    # Current: series1 > series2
    # Previous: series1 <= series2
    return (series1 > series2) & (series1.shift(1) <= series2.shift(1))


def crossunder(series1: pd.Series, series2: pd.Series) -> pd.Series:
    """
    Detect crossunder points where series1 crosses below series2.

    Args:
        series1: First series (typically faster moving average)
        series2: Second series (typically slower moving average)

    Returns:
        Boolean series indicating crossunder points
    """
    # Current: series1 < series2
    # Previous: series1 >= series2
    return (series1 < series2) & (series1.shift(1) >= series2.shift(1))
