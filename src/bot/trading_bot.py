"""Main trading bot engine."""

from typing import Optional, Dict
from datetime import datetime, timedelta
import time
import pandas as pd

from ..brokers.base_broker import BaseBroker
from ..strategies.base_strategy import BaseStrategy
from ..risk_management.position_sizer import PositionSizer
from ..risk_management.risk_manager import RiskManager
from ..utils.logger import logger, setup_logger
from ..utils.config import config


class TradingBot:
    """Main trading bot for live and paper trading."""

    def __init__(
        self,
        broker: BaseBroker,
        strategy: BaseStrategy,
        symbols: list[str],
        check_interval: int = 60  # seconds
    ):
        """
        Initialize trading bot.

        Args:
            broker: Broker instance for executing trades
            strategy: Trading strategy to use
            symbols: List of symbols to trade
            check_interval: How often to check for signals (seconds)
        """
        self.broker = broker
        self.strategy = strategy
        self.symbols = symbols
        self.check_interval = check_interval

        self.position_sizer = PositionSizer()
        self.risk_manager = RiskManager()

        self.logger = setup_logger("trading_bot")
        self.is_running = False

    def initialize(self) -> bool:
        """Initialize bot and connect to broker."""
        self.logger.info(f"Initializing Trading Bot with {self.strategy.name}")
        self.logger.info(f"Trading mode: {'PAPER' if config.is_paper_trading() else 'LIVE'}")
        self.logger.info(f"Symbols: {', '.join(self.symbols)}")

        # Connect to broker
        if not self.broker.connect():
            self.logger.error("Failed to connect to broker")
            return False

        # Get account info
        account = self.broker.get_account_info()
        self.logger.info(f"Account equity: ${account['equity']:,.2f}")
        self.logger.info(f"Buying power: ${account['buying_power']:,.2f}")

        return True

    def check_and_execute_signals(self):
        """Check for trading signals and execute trades."""
        try:
            # Get account info
            account = self.broker.get_account_info()
            current_balance = account["equity"]

            # Check daily loss limit
            if not self.risk_manager.check_daily_loss_limit(current_balance):
                self.logger.warning("Daily loss limit reached - stopping trading")
                self.stop()
                return

            # Get current positions
            positions = self.broker.get_positions()
            position_symbols = {pos["symbol"] for pos in positions}
            num_positions = len(positions)

            # Check each symbol
            for symbol in self.symbols:
                try:
                    # Get recent data
                    end_date = datetime.now()
                    start_date = end_date - timedelta(days=100)  # Get enough data for indicators

                    df = self.broker.get_historical_data(
                        symbol,
                        start_date,
                        end_date,
                        timeframe="1D"
                    )

                    if df.empty:
                        self.logger.warning(f"No data available for {symbol}")
                        continue

                    # Set timestamp as index
                    df = df.set_index("timestamp")

                    # Generate signals
                    signals = self.strategy.generate_signals(df)

                    # Get latest signal
                    latest_signal = signals.iloc[-1]
                    current_price = df["close"].iloc[-1]

                    # Execute based on signal
                    if latest_signal == 1:  # Buy signal
                        if symbol not in position_symbols:
                            self._execute_buy(symbol, current_price, current_balance, num_positions)

                    elif latest_signal == -1:  # Sell signal
                        if symbol in position_symbols:
                            self._execute_sell(symbol, current_price)

                except Exception as e:
                    self.logger.error(f"Error processing {symbol}: {e}")

        except Exception as e:
            self.logger.error(f"Error in check_and_execute_signals: {e}")

    def _execute_buy(
        self,
        symbol: str,
        price: float,
        current_balance: float,
        num_positions: int
    ):
        """Execute a buy order."""
        # Calculate stop loss
        stop_loss_price = self.position_sizer.calculate_stop_loss(price, "long")

        # Calculate position size
        quantity = self.position_sizer.calculate_shares(
            current_balance,
            price,
            stop_loss_price
        )

        # Validate trade
        can_trade, reason = self.risk_manager.validate_trade(
            symbol,
            quantity,
            price,
            num_positions,
            current_balance
        )

        if not can_trade:
            self.logger.warning(f"Trade validation failed for {symbol}: {reason}")
            return

        # Place order
        try:
            order = self.broker.place_order(
                symbol=symbol,
                quantity=quantity,
                side="buy",
                order_type="market"
            )

            self.logger.info(
                f"Buy order placed: {quantity} {symbol} @ ${price:.2f} "
                f"(Stop Loss: ${stop_loss_price:.2f})"
            )

            # Record trade
            self.risk_manager.record_trade({
                "symbol": symbol,
                "side": "buy",
                "quantity": quantity,
                "price": price,
                "order_id": order.get("order_id")
            })

        except Exception as e:
            self.logger.error(f"Failed to place buy order for {symbol}: {e}")

    def _execute_sell(self, symbol: str, price: float):
        """Execute a sell order."""
        try:
            # Close entire position
            result = self.broker.close_position(symbol)

            if result:
                self.logger.info(f"Sell order placed: Closed {symbol} @ ${price:.2f}")

                # Record trade
                self.risk_manager.record_trade({
                    "symbol": symbol,
                    "side": "sell",
                    "price": price
                })

        except Exception as e:
            self.logger.error(f"Failed to place sell order for {symbol}: {e}")

    def run(self):
        """Start the trading bot."""
        if not self.initialize():
            self.logger.error("Failed to initialize bot")
            return

        self.is_running = True
        self.logger.info("Trading bot started")

        try:
            while self.is_running:
                # Check for signals
                self.check_and_execute_signals()

                # Print daily stats
                stats = self.risk_manager.get_daily_stats()
                if stats["trades"] > 0:
                    self.logger.info(
                        f"Daily Stats - Trades: {stats['trades']}, "
                        f"P/L: ${stats['profit_loss']:.2f}, "
                        f"Win Rate: {stats['win_rate']:.1%}"
                    )

                # Wait before next check
                time.sleep(self.check_interval)

        except KeyboardInterrupt:
            self.logger.info("Received stop signal")
        except Exception as e:
            self.logger.error(f"Error in main loop: {e}")
        finally:
            self.stop()

    def stop(self):
        """Stop the trading bot."""
        self.is_running = False
        self.logger.info("Trading bot stopped")

        # Print final stats
        stats = self.risk_manager.get_daily_stats()
        self.logger.info("\n=== Final Statistics ===")
        self.logger.info(f"Total Trades: {stats['trades']}")
        self.logger.info(f"Total P/L: ${stats['profit_loss']:.2f}")
        self.logger.info(f"Win Rate: {stats['win_rate']:.1%}")
