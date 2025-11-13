"""Volatility indicators like Bollinger Bands and ATR."""

import pandas as pd
import numpy as np
from typing import Tuple


def calculate_bollinger_bands(
    data: pd.Series,
    period: int = 20,
    num_std: float = 2.0
) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Calculate Bollinger Bands.

    Args:
        data: Price data series
        period: Period for moving average (default: 20)
        num_std: Number of standard deviations (default: 2.0)

    Returns:
        Tuple of (Upper band, Middle band, Lower band)
    """
    # Middle band (SMA)
    middle_band = data.rolling(window=period).mean()

    # Standard deviation
    std = data.rolling(window=period).std()

    # Upper and lower bands
    upper_band = middle_band + (std * num_std)
    lower_band = middle_band - (std * num_std)

    return upper_band, middle_band, lower_band


def calculate_atr(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    """
    Calculate Average True Range.

    Args:
        high: High price series
        low: Low price series
        close: Close price series
        period: Period for ATR calculation (default: 14)

    Returns:
        ATR values as pandas Series
    """
    # Calculate True Range components
    tr1 = high - low
    tr2 = abs(high - close.shift(1))
    tr3 = abs(low - close.shift(1))

    # True Range is the maximum of the three
    true_range = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)

    # ATR is the moving average of True Range
    atr = true_range.rolling(window=period).mean()

    return atr


class BollingerBands:
    """Bollinger Bands indicator."""

    def __init__(self, period: int = 20, num_std: float = 2.0):
        """
        Initialize Bollinger Bands indicator.

        Args:
            period: Period for moving average
            num_std: Number of standard deviations for bands
        """
        self.period = period
        self.num_std = num_std
        self.name = f"BB_{period}_{num_std}"

    def calculate(self, data: pd.Series) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """Calculate Bollinger Bands on given data."""
        return calculate_bollinger_bands(data, self.period, self.num_std)

    def get_position(self, price: float, upper: float, middle: float, lower: float) -> str:
        """
        Determine price position relative to bands.

        Returns:
            'ABOVE' if price is above upper band,
            'BELOW' if price is below lower band,
            'MIDDLE' if price is between bands
        """
        if price > upper:
            return "ABOVE"
        elif price < lower:
            return "BELOW"
        return "MIDDLE"


class ATR:
    """Average True Range indicator."""

    def __init__(self, period: int = 14):
        """
        Initialize ATR indicator.

        Args:
            period: Period for ATR calculation
        """
        self.period = period
        self.name = f"ATR_{period}"

    def calculate(self, high: pd.Series, low: pd.Series, close: pd.Series) -> pd.Series:
        """Calculate ATR on given data."""
        return calculate_atr(high, low, close, self.period)

    def calculate_position_size(
        self,
        capital: float,
        atr_value: float,
        risk_per_trade: float = 0.02,
        price: float = None
    ) -> int:
        """
        Calculate position size based on ATR.

        Args:
            capital: Available capital
            atr_value: Current ATR value
            risk_per_trade: Risk per trade as percentage (default: 2%)
            price: Current price (optional)

        Returns:
            Number of shares to trade
        """
        risk_amount = capital * risk_per_trade
        shares = int(risk_amount / atr_value)
        return shares
