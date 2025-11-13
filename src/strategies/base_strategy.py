"""Base strategy class."""

from abc import ABC, abstractmethod
import pandas as pd


class BaseStrategy(ABC):
    """Abstract base class for trading strategies."""

    def __init__(self, name: str = "Strategy"):
        """
        Initialize strategy.

        Args:
            name: Strategy name
        """
        self.name = name

    @abstractmethod
    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        """
        Generate trading signals from data.

        Args:
            data: DataFrame with OHLCV data

        Returns:
            Series with signals: 1 for buy, -1 for sell, 0 for hold
        """
        pass

    def __str__(self) -> str:
        """String representation."""
        return self.name
