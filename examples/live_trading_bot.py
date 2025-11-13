#!/usr/bin/env python3
"""
Example: Live Trading Bot

This script demonstrates how to run a live trading bot with
Alpaca in paper trading mode.

IMPORTANT: Make sure to set up your .env file with Alpaca credentials first!
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.bot.trading_bot import TradingBot
from src.brokers.alpaca_broker import AlpacaBroker
from src.strategies.sma_crossover import SMACrossoverStrategy
from src.utils.config import config


def main():
    """Run live trading bot."""
    print("=" * 60)
    print("Live Trading Bot")
    print("=" * 60)

    # Validate configuration
    if not config.validate():
        print("\nERROR: Missing Alpaca API credentials")
        print("Please create a .env file with your Alpaca keys:")
        print("  cp .env.example .env")
        print("  # Edit .env with your credentials")
        return

    # Safety check
    if not config.is_paper_trading():
        response = input("\nWARNING: You are in LIVE trading mode. Continue? (yes/no): ")
        if response.lower() != "yes":
            print("Aborted")
            return

    print(f"\nTrading Mode: {'PAPER' if config.is_paper_trading() else 'LIVE'}")

    # Create broker
    broker = AlpacaBroker()

    # Create strategy
    strategy = SMACrossoverStrategy(fast_period=20, slow_period=50)

    # Define symbols to trade
    symbols = ["AAPL", "MSFT", "GOOGL", "TSLA"]

    print(f"Strategy: {strategy.name}")
    print(f"Symbols: {', '.join(symbols)}")

    # Create and run bot
    bot = TradingBot(
        broker=broker,
        strategy=strategy,
        symbols=symbols,
        check_interval=300  # Check every 5 minutes
    )

    print("\nStarting bot...")
    print("Press Ctrl+C to stop\n")

    bot.run()


if __name__ == "__main__":
    main()
