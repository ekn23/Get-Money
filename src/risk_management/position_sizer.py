"""Position sizing utilities."""

from typing import Dict
from ..utils.config import config


class PositionSizer:
    """Calculate position sizes based on risk parameters."""

    def __init__(
        self,
        max_position_size: float = None,
        max_risk_per_trade: float = 0.02
    ):
        """
        Initialize position sizer.

        Args:
            max_position_size: Maximum position size as % of portfolio (default from config)
            max_risk_per_trade: Maximum risk per trade as % of portfolio (default: 2%)
        """
        self.max_position_size = max_position_size or config.MAX_POSITION_SIZE
        self.max_risk_per_trade = max_risk_per_trade

    def calculate_shares(
        self,
        portfolio_value: float,
        price: float,
        stop_loss_price: float = None
    ) -> int:
        """
        Calculate number of shares to buy.

        Args:
            portfolio_value: Current portfolio value
            price: Current stock price
            stop_loss_price: Stop loss price (optional)

        Returns:
            Number of shares to buy
        """
        # Calculate max position value
        max_position_value = portfolio_value * self.max_position_size

        # Calculate shares based on position size
        shares_by_position = int(max_position_value / price)

        # If stop loss is provided, calculate shares based on risk
        if stop_loss_price:
            risk_per_share = abs(price - stop_loss_price)
            max_risk_amount = portfolio_value * self.max_risk_per_trade
            shares_by_risk = int(max_risk_amount / risk_per_share)

            # Use the minimum of the two
            shares = min(shares_by_position, shares_by_risk)
        else:
            shares = shares_by_position

        return max(1, shares)  # At least 1 share

    def calculate_stop_loss(
        self,
        entry_price: float,
        side: str = "long",
        percentage: float = None
    ) -> float:
        """
        Calculate stop loss price.

        Args:
            entry_price: Entry price
            side: 'long' or 'short'
            percentage: Stop loss percentage (default from config)

        Returns:
            Stop loss price
        """
        percentage = percentage or config.STOP_LOSS_PERCENTAGE

        if side.lower() == "long":
            return entry_price * (1 - percentage)
        else:  # short
            return entry_price * (1 + percentage)

    def calculate_take_profit(
        self,
        entry_price: float,
        side: str = "long",
        percentage: float = None
    ) -> float:
        """
        Calculate take profit price.

        Args:
            entry_price: Entry price
            side: 'long' or 'short'
            percentage: Take profit percentage (default from config)

        Returns:
            Take profit price
        """
        percentage = percentage or config.TAKE_PROFIT_PERCENTAGE

        if side.lower() == "long":
            return entry_price * (1 + percentage)
        else:  # short
            return entry_price * (1 - percentage)

    def calculate_risk_reward_ratio(
        self,
        entry_price: float,
        stop_loss: float,
        take_profit: float
    ) -> float:
        """
        Calculate risk-reward ratio.

        Args:
            entry_price: Entry price
            stop_loss: Stop loss price
            take_profit: Take profit price

        Returns:
            Risk-reward ratio
        """
        risk = abs(entry_price - stop_loss)
        reward = abs(take_profit - entry_price)

        if risk == 0:
            return 0

        return reward / risk
