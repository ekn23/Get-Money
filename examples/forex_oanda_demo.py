#!/usr/bin/env python3
"""
Oanda Forex Trading Demo

This script demonstrates forex trading with Oanda using the trading agents.
It shows how to connect to Oanda, fetch forex data, and run trading strategies.

IMPORTANT: Set up your .env file with Oanda credentials first!
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from datetime import datetime, timedelta
import pandas as pd

from src.brokers.oanda_broker import OandaBroker
from src.strategies.sma_crossover import SMACrossoverStrategy
from src.strategies.rsi_strategy import RSIStrategy
from src.backtesting.backtest_engine import BacktestEngine


def demonstrate_oanda_connection(api_key: str, account_id: str):
    """Demonstrate basic Oanda connection and data retrieval."""
    print("=" * 60)
    print("OANDA FOREX BROKER - CONNECTION TEST")
    print("=" * 60)

    # Create broker instance (practice account)
    broker = OandaBroker(api_key=api_key, account_id=account_id, practice=True)

    # Connect to Oanda
    print("\nConnecting to Oanda...")
    if not broker.connect():
        print("ERROR: Failed to connect to Oanda")
        print("Please check your API key and account ID")
        return None

    # Get account info
    print("\n" + "-" * 60)
    print("Account Information:")
    print("-" * 60)
    account_info = broker.get_account_info()
    print(f"Balance:           {account_info['currency']} {account_info['balance']:,.2f}")
    print(f"NAV:               {account_info['currency']} {account_info['nav']:,.2f}")
    print(f"Unrealized P/L:    {account_info['currency']} {account_info['unrealized_pl']:,.2f}")
    print(f"Margin Used:       {account_info['currency']} {account_info['margin_used']:,.2f}")
    print(f"Margin Available:  {account_info['currency']} {account_info['margin_available']:,.2f}")
    print(f"Open Positions:    {account_info['open_position_count']}")
    print(f"Open Trades:       {account_info['open_trade_count']}")

    # Get current positions
    print("\n" + "-" * 60)
    print("Current Positions:")
    print("-" * 60)
    positions = broker.get_positions()
    if positions:
        for pos in positions:
            print(f"{pos['instrument']}: {pos['units']:+.0f} units ({pos['side']})")
            print(f"  Unrealized P/L: {pos['unrealized_pl']:+.2f}")
    else:
        print("No open positions")

    return broker


def demonstrate_forex_data(broker: OandaBroker):
    """Demonstrate fetching forex historical data."""
    print("\n" + "=" * 60)
    print("FOREX HISTORICAL DATA")
    print("=" * 60)

    # Popular forex pairs
    instruments = ["EUR_USD", "GBP_USD", "USD_JPY", "AUD_USD"]

    print("\nFetching current prices...")
    print("-" * 60)
    for instrument in instruments:
        try:
            price = broker.get_current_price(instrument)
            print(f"{instrument}: Bid={price['bid']:.5f}, Ask={price['ask']:.5f}, Spread={price['spread']:.5f}")
        except Exception as e:
            print(f"{instrument}: Error - {e}")

    # Fetch historical data for EUR/USD
    print("\n" + "-" * 60)
    print("Historical Data Example (EUR/USD):")
    print("-" * 60)

    end_time = datetime.utcnow()
    start_time = end_time - timedelta(days=30)  # Last 30 days

    print(f"Fetching data from {start_time.date()} to {end_time.date()}...")

    try:
        df = broker.get_historical_data(
            instrument="EUR_USD",
            start_time=start_time,
            end_time=end_time,
            granularity="D"  # Daily candles
        )

        print(f"\nReceived {len(df)} daily candles")
        print(f"\nLast 5 candles:")
        print(df.tail())

        print(f"\nPrice Statistics:")
        print(f"Highest: {df['high'].max():.5f}")
        print(f"Lowest:  {df['low'].min():.5f}")
        print(f"Average: {df['close'].mean():.5f}")

        return df

    except Exception as e:
        print(f"Error fetching data: {e}")
        return None


def run_forex_backtest(data: pd.DataFrame, instrument: str):
    """Run backtest on forex data."""
    print("\n" + "=" * 60)
    print(f"FOREX TRADING BACKTEST - {instrument}")
    print("=" * 60)

    # Strategy 1: SMA Crossover
    print("\n" + "-" * 60)
    print("Strategy: SMA Crossover (Fast=10, Slow=20)")
    print("-" * 60)

    sma_strategy = SMACrossoverStrategy(fast_period=10, slow_period=20)
    engine = BacktestEngine(
        initial_capital=10000,  # $10,000 starting capital
        commission=0.0001,  # 1 pip spread
        slippage=0.00005   # 0.5 pip slippage
    )

    results = engine.run(data, sma_strategy, instrument)

    print(f"\nInitial Capital:    ${results['initial_capital']:,.2f}")
    print(f"Final Value:        ${results['final_value']:,.2f}")
    print(f"Total Return:       {results['total_return']:.2%}")
    print(f"Total Trades:       {results['total_trades']}")
    print(f"Win Rate:           {results['win_rate']:.2%}")
    print(f"Sharpe Ratio:       {results['sharpe_ratio']:.2f}")
    print(f"Max Drawdown:       {results['max_drawdown']:.2%}")

    # Strategy 2: RSI
    print("\n" + "-" * 60)
    print("Strategy: RSI Mean Reversion")
    print("-" * 60)

    rsi_strategy = RSIStrategy(period=14, oversold=30, overbought=70)
    results2 = engine.run(data, rsi_strategy, instrument)

    print(f"\nInitial Capital:    ${results2['initial_capital']:,.2f}")
    print(f"Final Value:        ${results2['final_value']:,.2f}")
    print(f"Total Return:       {results2['total_return']:.2%}")
    print(f"Total Trades:       {results2['total_trades']}")
    print(f"Win Rate:           {results2['win_rate']:.2%}")
    print(f"Sharpe Ratio:       {results2['sharpe_ratio']:.2f}")
    print(f"Max Drawdown:       {results2['max_drawdown']:.2%}")

    # Compare
    print("\n" + "=" * 60)
    print("STRATEGY COMPARISON")
    print("=" * 60)
    print(f"SMA Crossover: {results['total_return']:>10.2%} return")
    print(f"RSI Strategy:  {results2['total_return']:>10.2%} return")


def main():
    """Main forex trading demo."""
    print("=" * 60)
    print("OANDA FOREX TRADING DEMONSTRATION")
    print("=" * 60)

    # Check for environment variables
    api_key = os.getenv("OANDA_API_KEY")
    account_id = os.getenv("OANDA_ACCOUNT_ID")

    if not api_key or not account_id:
        print("\n" + "!" * 60)
        print("CONFIGURATION REQUIRED")
        print("!" * 60)
        print("\nTo use this demo, you need Oanda API credentials:")
        print("\n1. Sign up for a free Oanda practice account:")
        print("   https://www.oanda.com/us-en/trading/demo-account/")
        print("\n2. Get your API token and account ID")
        print("\n3. Create a .env file with:")
        print("   OANDA_API_KEY=your_api_token_here")
        print("   OANDA_ACCOUNT_ID=your_account_id_here")
        print("\n" + "!" * 60)
        return

    # Connect and get account info
    broker = demonstrate_oanda_connection(api_key, account_id)
    if not broker:
        return

    # Demonstrate data fetching
    forex_data = demonstrate_forex_data(broker)

    # Run backtests if we got data
    if forex_data is not None and len(forex_data) > 0:
        run_forex_backtest(forex_data, "EUR_USD")

    print("\n" + "=" * 60)
    print("FOREX TRADING DEMO COMPLETE")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Modify strategies for forex-specific patterns")
    print("2. Test on different currency pairs")
    print("3. Adjust timeframes (H1, M15, M5 for intraday)")
    print("4. Implement proper risk management")
    print("5. When ready, switch to live account (practice=False)")
    print("\nHappy Forex Trading!")


if __name__ == "__main__":
    main()
