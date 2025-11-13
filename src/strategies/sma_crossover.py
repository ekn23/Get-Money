"""Simple Moving Average Crossover Strategy."""

import pandas as pd
from .base_strategy import BaseStrategy
from ..indicators.moving_averages import calculate_sma, crossover, crossunder


class SMACrossoverStrategy(BaseStrategy):
    """
    Simple Moving Average Crossover Strategy.

    Generates buy signal when fast SMA crosses above slow SMA.
    Generates sell signal when fast SMA crosses below slow SMA.
    """

    def __init__(self, fast_period: int = 20, slow_period: int = 50):
        """
        Initialize SMA Crossover strategy.

        Args:
            fast_period: Period for fast SMA
            slow_period: Period for slow SMA
        """
        super().__init__(f"SMA_Crossover_{fast_period}_{slow_period}")
        self.fast_period = fast_period
        self.slow_period = slow_period

    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        """
        Generate trading signals.

        Args:
            data: DataFrame with OHLCV data (must have 'close' column)

        Returns:
            Series with signals: 1 for buy, -1 for sell, 0 for hold
        """
        # Calculate moving averages
        fast_sma = calculate_sma(data["close"], self.fast_period)
        slow_sma = calculate_sma(data["close"], self.slow_period)

        # Initialize signals
        signals = pd.Series(0, index=data.index)

        # Buy signal: fast crosses above slow
        signals[crossover(fast_sma, slow_sma)] = 1

        # Sell signal: fast crosses below slow
        signals[crossunder(fast_sma, slow_sma)] = -1

        return signals
