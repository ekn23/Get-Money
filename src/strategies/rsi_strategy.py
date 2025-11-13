"""RSI-based Mean Reversion Strategy."""

import pandas as pd
from .base_strategy import BaseStrategy
from ..indicators.momentum import calculate_rsi


class RSIStrategy(BaseStrategy):
    """
    RSI Mean Reversion Strategy.

    Generates buy signal when RSI is oversold (< 30).
    Generates sell signal when RSI is overbought (> 70).
    """

    def __init__(
        self,
        period: int = 14,
        oversold: int = 30,
        overbought: int = 70
    ):
        """
        Initialize RSI strategy.

        Args:
            period: RSI period
            oversold: Oversold threshold
            overbought: Overbought threshold
        """
        super().__init__(f"RSI_Strategy_{period}")
        self.period = period
        self.oversold = oversold
        self.overbought = overbought

    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        """
        Generate trading signals.

        Args:
            data: DataFrame with OHLCV data (must have 'close' column)

        Returns:
            Series with signals: 1 for buy, -1 for sell, 0 for hold
        """
        # Calculate RSI
        rsi = calculate_rsi(data["close"], self.period)

        # Initialize signals
        signals = pd.Series(0, index=data.index)

        # Buy signal: RSI crosses below oversold level
        signals[(rsi < self.oversold) & (rsi.shift(1) >= self.oversold)] = 1

        # Sell signal: RSI crosses above overbought level
        signals[(rsi > self.overbought) & (rsi.shift(1) <= self.overbought)] = -1

        return signals
