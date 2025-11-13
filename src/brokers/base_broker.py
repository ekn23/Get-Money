"""Base broker interface."""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional
from datetime import datetime
import pandas as pd


class BaseBroker(ABC):
    """Abstract base class for broker implementations."""

    @abstractmethod
    def connect(self) -> bool:
        """Establish connection to broker."""
        pass

    @abstractmethod
    def get_account_info(self) -> Dict:
        """Get account information including balance, buying power, etc."""
        pass

    @abstractmethod
    def get_positions(self) -> List[Dict]:
        """Get current open positions."""
        pass

    @abstractmethod
    def get_historical_data(
        self,
        symbol: str,
        start_date: datetime,
        end_date: datetime,
        timeframe: str = "1D"
    ) -> pd.DataFrame:
        """
        Get historical price data.

        Args:
            symbol: Trading symbol
            start_date: Start date for data
            end_date: End date for data
            timeframe: Timeframe (1D, 1H, 15Min, etc.)

        Returns:
            DataFrame with OHLCV data
        """
        pass

    @abstractmethod
    def place_order(
        self,
        symbol: str,
        quantity: int,
        side: str,
        order_type: str = "market",
        limit_price: Optional[float] = None,
        stop_price: Optional[float] = None
    ) -> Dict:
        """
        Place a trading order.

        Args:
            symbol: Trading symbol
            quantity: Number of shares
            side: 'buy' or 'sell'
            order_type: 'market', 'limit', 'stop', 'stop_limit'
            limit_price: Limit price for limit orders
            stop_price: Stop price for stop orders

        Returns:
            Order details dictionary
        """
        pass

    @abstractmethod
    def cancel_order(self, order_id: str) -> bool:
        """Cancel an open order."""
        pass

    @abstractmethod
    def get_order_status(self, order_id: str) -> Dict:
        """Get status of an order."""
        pass

    @abstractmethod
    def close_position(self, symbol: str) -> bool:
        """Close an open position."""
        pass
