"""Alpaca broker integration."""

from typing import Dict, List, Optional
from datetime import datetime, timedelta
import pandas as pd

try:
    from alpaca.trading.client import TradingClient
    from alpaca.trading.requests import MarketOrderRequest, LimitOrderRequest
    from alpaca.trading.enums import OrderSide, TimeInForce, OrderType
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame
    ALPACA_AVAILABLE = True
except ImportError:
    ALPACA_AVAILABLE = False

from .base_broker import BaseBroker
from ..utils.config import config
from ..utils.logger import logger


class AlpacaBroker(BaseBroker):
    """Alpaca broker implementation."""

    def __init__(self, api_key: Optional[str] = None, secret_key: Optional[str] = None):
        """
        Initialize Alpaca broker.

        Args:
            api_key: Alpaca API key (uses config if not provided)
            secret_key: Alpaca secret key (uses config if not provided)
        """
        if not ALPACA_AVAILABLE:
            raise ImportError(
                "alpaca-trade-api not installed. "
                "Install with: pip install alpaca-trade-api"
            )

        self.api_key = api_key or config.ALPACA_API_KEY
        self.secret_key = secret_key or config.ALPACA_SECRET_KEY
        self.paper = config.is_paper_trading()

        self.trading_client: Optional[TradingClient] = None
        self.data_client: Optional[StockHistoricalDataClient] = None

    def connect(self) -> bool:
        """Establish connection to Alpaca."""
        try:
            self.trading_client = TradingClient(
                self.api_key,
                self.secret_key,
                paper=self.paper
            )

            self.data_client = StockHistoricalDataClient(
                self.api_key,
                self.secret_key
            )

            # Test connection
            account = self.trading_client.get_account()
            logger.info(f"Connected to Alpaca (Paper: {self.paper})")
            logger.info(f"Account Status: {account.status}")
            return True

        except Exception as e:
            logger.error(f"Failed to connect to Alpaca: {e}")
            return False

    def get_account_info(self) -> Dict:
        """Get account information."""
        if not self.trading_client:
            raise ConnectionError("Not connected to broker")

        account = self.trading_client.get_account()

        return {
            "equity": float(account.equity),
            "cash": float(account.cash),
            "buying_power": float(account.buying_power),
            "portfolio_value": float(account.portfolio_value),
            "status": account.status,
            "pattern_day_trader": account.pattern_day_trader
        }

    def get_positions(self) -> List[Dict]:
        """Get current positions."""
        if not self.trading_client:
            raise ConnectionError("Not connected to broker")

        positions = self.trading_client.get_all_positions()

        return [
            {
                "symbol": pos.symbol,
                "quantity": int(pos.qty),
                "side": pos.side,
                "avg_entry_price": float(pos.avg_entry_price),
                "current_price": float(pos.current_price),
                "market_value": float(pos.market_value),
                "unrealized_pl": float(pos.unrealized_pl),
                "unrealized_plpc": float(pos.unrealized_plpc)
            }
            for pos in positions
        ]

    def get_historical_data(
        self,
        symbol: str,
        start_date: datetime,
        end_date: datetime,
        timeframe: str = "1D"
    ) -> pd.DataFrame:
        """Get historical price data."""
        if not self.data_client:
            raise ConnectionError("Not connected to broker")

        # Map timeframe string to Alpaca TimeFrame
        timeframe_map = {
            "1Min": TimeFrame.Minute,
            "5Min": TimeFrame(5, "Min"),
            "15Min": TimeFrame(15, "Min"),
            "1H": TimeFrame.Hour,
            "1D": TimeFrame.Day
        }

        tf = timeframe_map.get(timeframe, TimeFrame.Day)

        request_params = StockBarsRequest(
            symbol_or_symbols=symbol,
            timeframe=tf,
            start=start_date,
            end=end_date
        )

        bars = self.data_client.get_stock_bars(request_params)
        df = bars.df

        # Reset index to have timestamp as column
        df = df.reset_index()

        # Rename columns to standard format
        df = df.rename(columns={
            "symbol": "symbol",
            "timestamp": "timestamp",
            "open": "open",
            "high": "high",
            "low": "low",
            "close": "close",
            "volume": "volume"
        })

        return df

    def place_order(
        self,
        symbol: str,
        quantity: int,
        side: str,
        order_type: str = "market",
        limit_price: Optional[float] = None,
        stop_price: Optional[float] = None
    ) -> Dict:
        """Place a trading order."""
        if not self.trading_client:
            raise ConnectionError("Not connected to broker")

        # Convert side to Alpaca enum
        order_side = OrderSide.BUY if side.lower() == "buy" else OrderSide.SELL

        try:
            if order_type.lower() == "market":
                order_data = MarketOrderRequest(
                    symbol=symbol,
                    qty=quantity,
                    side=order_side,
                    time_in_force=TimeInForce.DAY
                )
            elif order_type.lower() == "limit":
                order_data = LimitOrderRequest(
                    symbol=symbol,
                    qty=quantity,
                    side=order_side,
                    time_in_force=TimeInForce.DAY,
                    limit_price=limit_price
                )
            else:
                raise ValueError(f"Unsupported order type: {order_type}")

            order = self.trading_client.submit_order(order_data)

            logger.info(f"Order placed: {side.upper()} {quantity} {symbol}")

            return {
                "order_id": order.id,
                "symbol": order.symbol,
                "quantity": int(order.qty),
                "side": order.side.value,
                "type": order.type.value,
                "status": order.status.value,
                "submitted_at": order.submitted_at
            }

        except Exception as e:
            logger.error(f"Failed to place order: {e}")
            raise

    def cancel_order(self, order_id: str) -> bool:
        """Cancel an open order."""
        if not self.trading_client:
            raise ConnectionError("Not connected to broker")

        try:
            self.trading_client.cancel_order_by_id(order_id)
            logger.info(f"Order cancelled: {order_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to cancel order {order_id}: {e}")
            return False

    def get_order_status(self, order_id: str) -> Dict:
        """Get status of an order."""
        if not self.trading_client:
            raise ConnectionError("Not connected to broker")

        order = self.trading_client.get_order_by_id(order_id)

        return {
            "order_id": order.id,
            "status": order.status.value,
            "filled_qty": int(order.filled_qty or 0),
            "filled_avg_price": float(order.filled_avg_price or 0)
        }

    def close_position(self, symbol: str) -> bool:
        """Close an open position."""
        if not self.trading_client:
            raise ConnectionError("Not connected to broker")

        try:
            self.trading_client.close_position(symbol)
            logger.info(f"Position closed: {symbol}")
            return True
        except Exception as e:
            logger.error(f"Failed to close position {symbol}: {e}")
            return False
