#!/usr/bin/env python3
"""
Example: Backtest SMA Crossover Strategy

This script demonstrates how to backtest a Simple Moving Average
crossover strategy on historical data.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from datetime import datetime, timedelta
import yfinance as yf

from src.strategies.sma_crossover import SMACrossoverStrategy
from src.backtesting.backtest_engine import BacktestEngine


def main():
    """Run SMA crossover backtest."""
    print("=" * 60)
    print("SMA Crossover Strategy Backtest")
    print("=" * 60)

    # Download historical data
    symbol = "AAPL"
    print(f"\nDownloading data for {symbol}...")

    # Get 2 years of data
    end_date = datetime.now()
    start_date = end_date - timedelta(days=730)

    # Download from Yahoo Finance
    df = yf.download(symbol, start=start_date, end=end_date, progress=False)

    if df.empty:
        print("Failed to download data")
        return

    # Rename columns to lowercase
    df.columns = [col.lower() for col in df.columns]

    print(f"Downloaded {len(df)} days of data")
    print(f"Date range: {df.index[0]} to {df.index[-1]}")

    # Create strategy
    strategy = SMACrossoverStrategy(fast_period=20, slow_period=50)
    print(f"\nStrategy: {strategy.name}")

    # Create backtest engine
    engine = BacktestEngine(
        initial_capital=100000,
        commission=0.001,  # 0.1%
        slippage=0.0005    # 0.05%
    )

    # Run backtest
    print("\nRunning backtest...\n")
    results = engine.run(df, strategy, symbol)

    # Display results
    print("\n" + "=" * 60)
    print("BACKTEST RESULTS")
    print("=" * 60)
    print(f"Initial Capital:    ${results['initial_capital']:,.2f}")
    print(f"Final Value:        ${results['final_value']:,.2f}")
    print(f"Total Return:       {results['total_return']:.2%}")
    print(f"\nTotal Trades:       {results['total_trades']}")
    print(f"Winning Trades:     {results['winning_trades']}")
    print(f"Losing Trades:      {results['losing_trades']}")
    print(f"Win Rate:           {results['win_rate']:.2%}")
    print(f"\nAverage Win:        ${results['avg_win']:.2f}")
    print(f"Average Loss:       ${results['avg_loss']:.2f}")
    print(f"Profit Factor:      {results['profit_factor']:.2f}")
    print(f"\nSharpe Ratio:       {results['sharpe_ratio']:.2f}")
    print(f"Sortino Ratio:      {results['sortino_ratio']:.2f}")
    print(f"Max Drawdown:       {results['max_drawdown']:.2%}")
    print("=" * 60)

    # Plot equity curve
    print("\nGenerating equity curve plot...")
    from src.backtesting.performance import PerformanceAnalyzer

    analyzer = PerformanceAnalyzer(
        results["trades"],
        results["equity_curve"],
        results["initial_capital"]
    )

    try:
        analyzer.plot_equity_curve("backtest_results.png")
    except Exception as e:
        print(f"Could not generate plot: {e}")


if __name__ == "__main__":
    main()
