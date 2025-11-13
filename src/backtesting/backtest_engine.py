"""Backtesting engine for testing strategies on historical data."""

from typing import Dict, List, Optional
from datetime import datetime
import pandas as pd
import numpy as np

from ..utils.logger import logger
from .performance import PerformanceAnalyzer


class BacktestEngine:
    """Engine for backtesting trading strategies."""

    def __init__(
        self,
        initial_capital: float = 100000,
        commission: float = 0.001,  # 0.1% commission
        slippage: float = 0.0005    # 0.05% slippage
    ):
        """
        Initialize backtest engine.

        Args:
            initial_capital: Starting capital
            commission: Commission per trade (as percentage)
            slippage: Slippage per trade (as percentage)
        """
        self.initial_capital = initial_capital
        self.commission = commission
        self.slippage = slippage

        # State
        self.cash = initial_capital
        self.positions: Dict[str, Dict] = {}
        self.trades: List[Dict] = []
        self.equity_curve: List[Dict] = []

    def reset(self):
        """Reset backtest state."""
        self.cash = self.initial_capital
        self.positions = {}
        self.trades = []
        self.equity_curve = []

    def get_portfolio_value(self, current_prices: Dict[str, float]) -> float:
        """
        Calculate current portfolio value.

        Args:
            current_prices: Dictionary of symbol -> current price

        Returns:
            Total portfolio value
        """
        position_value = sum(
            pos["quantity"] * current_prices.get(symbol, pos["entry_price"])
            for symbol, pos in self.positions.items()
        )
        return self.cash + position_value

    def execute_trade(
        self,
        symbol: str,
        quantity: int,
        price: float,
        side: str,
        timestamp: datetime
    ) -> bool:
        """
        Execute a trade in the backtest.

        Args:
            symbol: Trading symbol
            quantity: Number of shares
            price: Execution price
            side: 'buy' or 'sell'
            timestamp: Trade timestamp

        Returns:
            True if trade executed successfully
        """
        # Apply slippage
        if side == "buy":
            execution_price = price * (1 + self.slippage)
        else:
            execution_price = price * (1 - self.slippage)

        # Calculate costs
        trade_value = quantity * execution_price
        commission_cost = trade_value * self.commission

        if side == "buy":
            total_cost = trade_value + commission_cost

            # Check if we have enough cash
            if total_cost > self.cash:
                logger.warning(f"Insufficient cash for {symbol}: Need ${total_cost:.2f}, have ${self.cash:.2f}")
                return False

            # Execute buy
            self.cash -= total_cost

            # Update position
            if symbol in self.positions:
                # Average down
                existing = self.positions[symbol]
                total_qty = existing["quantity"] + quantity
                avg_price = (
                    (existing["quantity"] * existing["entry_price"]) +
                    (quantity * execution_price)
                ) / total_qty

                self.positions[symbol] = {
                    "quantity": total_qty,
                    "entry_price": avg_price,
                    "entry_date": existing["entry_date"]
                }
            else:
                self.positions[symbol] = {
                    "quantity": quantity,
                    "entry_price": execution_price,
                    "entry_date": timestamp
                }

            logger.info(f"BUY {quantity} {symbol} @ ${execution_price:.2f}")

        else:  # sell
            # Check if we have the position
            if symbol not in self.positions:
                logger.warning(f"Cannot sell {symbol}: No position")
                return False

            position = self.positions[symbol]

            if quantity > position["quantity"]:
                logger.warning(f"Cannot sell {quantity} {symbol}: Only have {position['quantity']}")
                return False

            # Execute sell
            proceeds = trade_value - commission_cost
            self.cash += proceeds

            # Calculate profit/loss
            entry_value = quantity * position["entry_price"]
            profit_loss = (trade_value - entry_value) - commission_cost
            profit_loss_pct = profit_loss / entry_value

            # Update position
            if quantity == position["quantity"]:
                del self.positions[symbol]
            else:
                self.positions[symbol]["quantity"] -= quantity

            logger.info(
                f"SELL {quantity} {symbol} @ ${execution_price:.2f} "
                f"(P/L: ${profit_loss:.2f} / {profit_loss_pct:.2%})"
            )

            # Record trade
            self.trades.append({
                "symbol": symbol,
                "entry_date": position["entry_date"],
                "exit_date": timestamp,
                "entry_price": position["entry_price"],
                "exit_price": execution_price,
                "quantity": quantity,
                "profit_loss": profit_loss,
                "profit_loss_pct": profit_loss_pct,
                "holding_period": (timestamp - position["entry_date"]).days
            })

        return True

    def run(
        self,
        data: pd.DataFrame,
        strategy,
        symbol: str = "STOCK"
    ) -> Dict:
        """
        Run backtest on historical data with a strategy.

        Args:
            data: DataFrame with OHLCV data
            strategy: Strategy instance with generate_signals method
            symbol: Trading symbol

        Returns:
            Backtest results dictionary
        """
        self.reset()
        logger.info(f"Starting backtest for {symbol}")
        logger.info(f"Initial Capital: ${self.initial_capital:,.2f}")
        logger.info(f"Period: {data.index[0]} to {data.index[-1]}")

        # Generate signals from strategy
        signals = strategy.generate_signals(data)

        # Iterate through data
        for i in range(len(data)):
            row = data.iloc[i]
            timestamp = data.index[i] if isinstance(data.index, pd.DatetimeIndex) else datetime.now()
            price = row["close"]

            # Check for buy signal
            if signals.iloc[i] == 1:  # Buy signal
                # Calculate position size (use 90% of available cash)
                available_cash = self.cash * 0.9
                quantity = int(available_cash / (price * (1 + self.slippage + self.commission)))

                if quantity > 0:
                    self.execute_trade(symbol, quantity, price, "buy", timestamp)

            # Check for sell signal
            elif signals.iloc[i] == -1:  # Sell signal
                if symbol in self.positions:
                    quantity = self.positions[symbol]["quantity"]
                    self.execute_trade(symbol, quantity, price, "sell", timestamp)

            # Record equity
            portfolio_value = self.get_portfolio_value({symbol: price})
            self.equity_curve.append({
                "timestamp": timestamp,
                "portfolio_value": portfolio_value,
                "cash": self.cash,
                "positions_value": portfolio_value - self.cash
            })

        # Close any remaining positions at final price
        final_price = data.iloc[-1]["close"]
        final_timestamp = data.index[-1] if isinstance(data.index, pd.DatetimeIndex) else datetime.now()

        for symbol in list(self.positions.keys()):
            quantity = self.positions[symbol]["quantity"]
            self.execute_trade(symbol, quantity, final_price, "sell", final_timestamp)

        # Analyze performance
        analyzer = PerformanceAnalyzer(
            self.trades,
            self.equity_curve,
            self.initial_capital
        )

        results = analyzer.get_metrics()

        logger.info("\n=== Backtest Results ===")
        logger.info(f"Final Portfolio Value: ${results['final_value']:,.2f}")
        logger.info(f"Total Return: {results['total_return']:.2%}")
        logger.info(f"Total Trades: {results['total_trades']}")
        logger.info(f"Win Rate: {results['win_rate']:.2%}")
        logger.info(f"Sharpe Ratio: {results['sharpe_ratio']:.2f}")
        logger.info(f"Max Drawdown: {results['max_drawdown']:.2%}")

        return results
