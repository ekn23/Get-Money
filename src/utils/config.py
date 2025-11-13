"""Configuration management for the trading bot."""

import os
from dotenv import load_dotenv
from typing import Optional

# Load environment variables
load_dotenv()


class Config:
    """Central configuration class for trading bot settings."""

    # Alpaca API Settings
    ALPACA_API_KEY: str = os.getenv("ALPACA_API_KEY", "")
    ALPACA_SECRET_KEY: str = os.getenv("ALPACA_SECRET_KEY", "")
    ALPACA_BASE_URL: str = os.getenv("ALPACA_BASE_URL", "https://paper-api.alpaca.markets")

    # Trading Settings
    TRADING_MODE: str = os.getenv("TRADING_MODE", "paper")
    INITIAL_CAPITAL: float = float(os.getenv("INITIAL_CAPITAL", "100000"))
    MAX_POSITION_SIZE: float = float(os.getenv("MAX_POSITION_SIZE", "0.1"))
    STOP_LOSS_PERCENTAGE: float = float(os.getenv("STOP_LOSS_PERCENTAGE", "0.02"))
    TAKE_PROFIT_PERCENTAGE: float = float(os.getenv("TAKE_PROFIT_PERCENTAGE", "0.05"))

    # Risk Management
    MAX_DAILY_LOSS: float = float(os.getenv("MAX_DAILY_LOSS", "0.05"))
    MAX_POSITIONS: int = int(os.getenv("MAX_POSITIONS", "5"))

    # Notifications
    ENABLE_NOTIFICATIONS: bool = os.getenv("ENABLE_NOTIFICATIONS", "false").lower() == "true"
    TELEGRAM_BOT_TOKEN: Optional[str] = os.getenv("TELEGRAM_BOT_TOKEN")
    TELEGRAM_CHAT_ID: Optional[str] = os.getenv("TELEGRAM_CHAT_ID")

    @classmethod
    def validate(cls) -> bool:
        """Validate required configuration values."""
        if not cls.ALPACA_API_KEY or not cls.ALPACA_SECRET_KEY:
            print("Warning: Alpaca API credentials not set")
            return False
        return True

    @classmethod
    def is_paper_trading(cls) -> bool:
        """Check if we're in paper trading mode."""
        return cls.TRADING_MODE.lower() == "paper"


config = Config()
