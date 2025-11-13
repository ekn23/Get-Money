"""Oanda broker integration for Forex trading."""

from typing import Dict, List, Optional
from datetime import datetime, timedelta
import pandas as pd
import requests
import json

from .base_broker import BaseBroker
from ..utils.logger import logger


class OandaBroker(BaseBroker):
    """Oanda broker implementation for Forex trading via REST API."""

    # Oanda API endpoints
    PRACTICE_URL = "https://api-fxpractice.oanda.com"
    LIVE_URL = "https://api-fxtrade.oanda.com"

    def __init__(self, api_key: str, account_id: str, practice: bool = True):
        """
        Initialize Oanda broker.

        Args:
            api_key: Oanda API key/token
            account_id: Oanda account ID
            practice: Use practice account (default: True)
        """
        self.api_key = api_key
        self.account_id = account_id
        self.practice = practice
        self.base_url = self.PRACTICE_URL if practice else self.LIVE_URL

        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

        self.connected = False

    def connect(self) -> bool:
        """Establish connection to Oanda."""
        try:
            # Test connection by getting account info
            response = requests.get(
                f"{self.base_url}/v3/accounts/{self.account_id}",
                headers=self.headers
            )

            if response.status_code == 200:
                self.connected = True
                mode = "Practice" if self.practice else "Live"
                logger.info(f"Connected to Oanda ({mode} account)")
                return True
            else:
                logger.error(f"Failed to connect: {response.text}")
                return False

        except Exception as e:
            logger.error(f"Failed to connect to Oanda: {e}")
            return False

    def get_account_info(self) -> Dict:
        """Get account information."""
        if not self.connected:
            raise ConnectionError("Not connected to broker")

        try:
            response = requests.get(
                f"{self.base_url}/v3/accounts/{self.account_id}/summary",
                headers=self.headers
            )

            if response.status_code == 200:
                data = response.json()["account"]
                return {
                    "balance": float(data.get("balance", 0)),
                    "currency": data.get("currency", "USD"),
                    "margin_used": float(data.get("marginUsed", 0)),
                    "margin_available": float(data.get("marginAvailable", 0)),
                    "unrealized_pl": float(data.get("unrealizedPL", 0)),
                    "nav": float(data.get("NAV", 0)),  # Net Asset Value
                    "open_trade_count": int(data.get("openTradeCount", 0)),
                    "open_position_count": int(data.get("openPositionCount", 0))
                }
            else:
                raise Exception(f"API Error: {response.text}")

        except Exception as e:
            logger.error(f"Failed to get account info: {e}")
            raise

    def get_positions(self) -> List[Dict]:
        """Get current positions."""
        if not self.connected:
            raise ConnectionError("Not connected to broker")

        try:
            response = requests.get(
                f"{self.base_url}/v3/accounts/{self.account_id}/openPositions",
                headers=self.headers
            )

            if response.status_code == 200:
                positions = response.json().get("positions", [])

                result = []
                for pos in positions:
                    instrument = pos["instrument"]
                    long_units = float(pos["long"]["units"])
                    short_units = float(pos["short"]["units"])

                    # Net position
                    net_units = long_units + short_units

                    if net_units != 0:
                        result.append({
                            "instrument": instrument,
                            "units": net_units,
                            "side": "long" if net_units > 0 else "short",
                            "unrealized_pl": float(pos.get("unrealizedPL", 0)),
                            "margin_used": float(pos.get("marginUsed", 0))
                        })

                return result
            else:
                raise Exception(f"API Error: {response.text}")

        except Exception as e:
            logger.error(f"Failed to get positions: {e}")
            raise

    def get_historical_data(
        self,
        instrument: str,
        start_time: datetime,
        end_time: datetime,
        granularity: str = "D"
    ) -> pd.DataFrame:
        """
        Get historical candle data.

        Args:
            instrument: Instrument name (e.g., "EUR_USD")
            start_time: Start datetime
            end_time: End datetime
            granularity: Candle granularity (S5, S10, S15, S30, M1, M2, M4, M5, M10, M15, M30, H1, H2, H3, H4, H6, H8, H12, D, W, M)

        Returns:
            DataFrame with OHLC data
        """
        if not self.connected:
            raise ConnectionError("Not connected to broker")

        try:
            params = {
                "from": start_time.isoformat() + "Z",
                "to": end_time.isoformat() + "Z",
                "granularity": granularity,
                "price": "M"  # Mid prices
            }

            response = requests.get(
                f"{self.base_url}/v3/instruments/{instrument}/candles",
                headers=self.headers,
                params=params
            )

            if response.status_code == 200:
                candles = response.json().get("candles", [])

                data = []
                for candle in candles:
                    if candle["complete"]:  # Only use completed candles
                        mid = candle["mid"]
                        data.append({
                            "time": pd.to_datetime(candle["time"]),
                            "open": float(mid["o"]),
                            "high": float(mid["h"]),
                            "low": float(mid["l"]),
                            "close": float(mid["c"]),
                            "volume": int(candle["volume"])
                        })

                df = pd.DataFrame(data)
                df.set_index("time", inplace=True)
                return df
            else:
                raise Exception(f"API Error: {response.text}")

        except Exception as e:
            logger.error(f"Failed to get historical data: {e}")
            raise

    def place_order(
        self,
        instrument: str,
        units: int,
        order_type: str = "MARKET",
        price: Optional[float] = None,
        stop_loss: Optional[float] = None,
        take_profit: Optional[float] = None
    ) -> Dict:
        """
        Place a trading order.

        Args:
            instrument: Instrument name (e.g., "EUR_USD")
            units: Number of units (positive for buy, negative for sell)
            order_type: Order type (MARKET, LIMIT, STOP, etc.)
            price: Limit/stop price (for non-market orders)
            stop_loss: Stop loss price
            take_profit: Take profit price

        Returns:
            Order response dict
        """
        if not self.connected:
            raise ConnectionError("Not connected to broker")

        try:
            order_spec = {
                "type": order_type,
                "instrument": instrument,
                "units": str(units),
                "timeInForce": "FOK" if order_type == "MARKET" else "GTC",
                "positionFill": "DEFAULT"
            }

            # Add price for limit/stop orders
            if price and order_type != "MARKET":
                order_spec["price"] = str(price)

            # Add stop loss
            if stop_loss:
                order_spec["stopLossOnFill"] = {"price": str(stop_loss)}

            # Add take profit
            if take_profit:
                order_spec["takeProfitOnFill"] = {"price": str(take_profit)}

            data = {"order": order_spec}

            response = requests.post(
                f"{self.base_url}/v3/accounts/{self.account_id}/orders",
                headers=self.headers,
                json=data
            )

            if response.status_code in [200, 201]:
                result = response.json()

                side = "BUY" if units > 0 else "SELL"
                logger.info(f"Order placed: {side} {abs(units)} {instrument}")

                return {
                    "order_id": result.get("orderFillTransaction", {}).get("id"),
                    "instrument": instrument,
                    "units": units,
                    "type": order_type,
                    "status": "FILLED" if "orderFillTransaction" in result else "PENDING"
                }
            else:
                raise Exception(f"API Error: {response.text}")

        except Exception as e:
            logger.error(f"Failed to place order: {e}")
            raise

    def close_position(self, instrument: str, long_units: str = "ALL", short_units: str = "ALL") -> bool:
        """
        Close an open position.

        Args:
            instrument: Instrument name (e.g., "EUR_USD")
            long_units: Number of long units to close (or "ALL")
            short_units: Number of short units to close (or "ALL")

        Returns:
            Success status
        """
        if not self.connected:
            raise ConnectionError("Not connected to broker")

        try:
            data = {
                "longUnits": long_units,
                "shortUnits": short_units
            }

            response = requests.put(
                f"{self.base_url}/v3/accounts/{self.account_id}/positions/{instrument}/close",
                headers=self.headers,
                json=data
            )

            if response.status_code == 200:
                logger.info(f"Position closed: {instrument}")
                return True
            else:
                logger.error(f"Failed to close position: {response.text}")
                return False

        except Exception as e:
            logger.error(f"Failed to close position {instrument}: {e}")
            return False

    def get_current_price(self, instrument: str) -> Dict[str, float]:
        """
        Get current bid/ask prices for an instrument.

        Args:
            instrument: Instrument name (e.g., "EUR_USD")

        Returns:
            Dict with bid, ask, and spread
        """
        if not self.connected:
            raise ConnectionError("Not connected to broker")

        try:
            params = {"instruments": instrument}

            response = requests.get(
                f"{self.base_url}/v3/accounts/{self.account_id}/pricing",
                headers=self.headers,
                params=params
            )

            if response.status_code == 200:
                pricing = response.json().get("prices", [])[0]

                bid = float(pricing["bids"][0]["price"])
                ask = float(pricing["asks"][0]["price"])

                return {
                    "bid": bid,
                    "ask": ask,
                    "spread": ask - bid,
                    "time": pd.to_datetime(pricing["time"])
                }
            else:
                raise Exception(f"API Error: {response.text}")

        except Exception as e:
            logger.error(f"Failed to get current price: {e}")
            raise
