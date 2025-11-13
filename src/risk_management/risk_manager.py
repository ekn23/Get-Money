"""Overall risk management for the trading bot."""

from typing import Dict, List
from datetime import datetime, timedelta
from ..utils.config import config
from ..utils.logger import logger


class RiskManager:
    """Manage overall trading risk and enforce limits."""

    def __init__(
        self,
        max_positions: int = None,
        max_daily_loss: float = None
    ):
        """
        Initialize risk manager.

        Args:
            max_positions: Maximum concurrent positions (default from config)
            max_daily_loss: Maximum daily loss as % (default from config)
        """
        self.max_positions = max_positions or config.MAX_POSITIONS
        self.max_daily_loss = max_daily_loss or config.MAX_DAILY_LOSS

        self.daily_trades: List[Dict] = []
        self.starting_balance: float = 0
        self.current_date: datetime = datetime.now().date()

    def can_open_position(self, current_positions: int) -> bool:
        """
        Check if we can open a new position.

        Args:
            current_positions: Number of current open positions

        Returns:
            True if we can open a new position
        """
        if current_positions >= self.max_positions:
            logger.warning(f"Maximum positions reached: {current_positions}/{self.max_positions}")
            return False
        return True

    def check_daily_loss_limit(self, current_balance: float) -> bool:
        """
        Check if we've hit the daily loss limit.

        Args:
            current_balance: Current account balance

        Returns:
            True if we can continue trading
        """
        # Reset daily tracking if it's a new day
        today = datetime.now().date()
        if today != self.current_date:
            self.current_date = today
            self.daily_trades = []
            self.starting_balance = current_balance
            return True

        # Set starting balance if not set
        if self.starting_balance == 0:
            self.starting_balance = current_balance
            return True

        # Calculate daily loss
        daily_loss = (self.starting_balance - current_balance) / self.starting_balance

        if daily_loss >= self.max_daily_loss:
            logger.error(
                f"Daily loss limit reached: {daily_loss:.2%} "
                f"(limit: {self.max_daily_loss:.2%})"
            )
            return False

        return True

    def record_trade(self, trade: Dict):
        """
        Record a trade for tracking.

        Args:
            trade: Trade details dictionary
        """
        trade["timestamp"] = datetime.now()
        self.daily_trades.append(trade)

    def get_daily_stats(self) -> Dict:
        """
        Get daily trading statistics.

        Returns:
            Dictionary with daily stats
        """
        if not self.daily_trades:
            return {
                "trades": 0,
                "profit_loss": 0,
                "win_rate": 0
            }

        total_trades = len(self.daily_trades)
        winning_trades = sum(1 for t in self.daily_trades if t.get("profit", 0) > 0)

        total_pl = sum(t.get("profit", 0) for t in self.daily_trades)

        return {
            "trades": total_trades,
            "profit_loss": total_pl,
            "win_rate": winning_trades / total_trades if total_trades > 0 else 0,
            "winning_trades": winning_trades,
            "losing_trades": total_trades - winning_trades
        }

    def validate_trade(
        self,
        symbol: str,
        quantity: int,
        price: float,
        current_positions: int,
        current_balance: float
    ) -> tuple[bool, str]:
        """
        Validate if a trade should be executed.

        Args:
            symbol: Trading symbol
            quantity: Number of shares
            price: Price per share
            current_positions: Current open positions
            current_balance: Current account balance

        Returns:
            Tuple of (can_trade: bool, reason: str)
        """
        # Check position limit
        if not self.can_open_position(current_positions):
            return False, "Maximum positions reached"

        # Check daily loss limit
        if not self.check_daily_loss_limit(current_balance):
            return False, "Daily loss limit reached"

        # Check if we have enough capital
        trade_value = quantity * price
        if trade_value > current_balance:
            return False, "Insufficient capital"

        return True, "Trade validated"
