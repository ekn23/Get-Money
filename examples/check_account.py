#!/usr/bin/env python3
"""
Example: Check Alpaca Account

This script connects to Alpaca and displays account information.
Useful for verifying your API credentials and account status.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.brokers.alpaca_broker import AlpacaBroker
from src.utils.config import config


def main():
    """Check Alpaca account status."""
    print("=" * 60)
    print("Alpaca Account Information")
    print("=" * 60)

    # Validate configuration
    if not config.validate():
        print("\nERROR: Missing Alpaca API credentials")
        print("Please create a .env file with your Alpaca keys:")
        print("  cp .env.example .env")
        print("  # Edit .env with your credentials")
        return

    # Create broker
    broker = AlpacaBroker()

    # Connect
    print("\nConnecting to Alpaca...")
    if not broker.connect():
        print("Failed to connect")
        return

    # Get account info
    account = broker.get_account_info()

    print("\n" + "=" * 60)
    print("ACCOUNT DETAILS")
    print("=" * 60)
    print(f"Status:           {account['status']}")
    print(f"Equity:           ${account['equity']:,.2f}")
    print(f"Cash:             ${account['cash']:,.2f}")
    print(f"Buying Power:     ${account['buying_power']:,.2f}")
    print(f"Portfolio Value:  ${account['portfolio_value']:,.2f}")
    print(f"Pattern Day Trader: {account['pattern_day_trader']}")

    # Get positions
    positions = broker.get_positions()

    print("\n" + "=" * 60)
    print(f"CURRENT POSITIONS ({len(positions)})")
    print("=" * 60)

    if positions:
        for pos in positions:
            print(f"\n{pos['symbol']}:")
            print(f"  Quantity:       {pos['quantity']}")
            print(f"  Entry Price:    ${pos['avg_entry_price']:.2f}")
            print(f"  Current Price:  ${pos['current_price']:.2f}")
            print(f"  Market Value:   ${pos['market_value']:.2f}")
            print(f"  Unrealized P/L: ${pos['unrealized_pl']:.2f} ({pos['unrealized_plpc']:.2%})")
    else:
        print("No open positions")

    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()
