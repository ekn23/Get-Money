#!/usr/bin/env python3
"""
Demo: Trading Agents with Mock Data

This script demonstrates the trading agents using generated mock data.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

from src.strategies.sma_crossover import SMACrossoverStrategy
from src.strategies.rsi_strategy import RSIStrategy
from src.backtesting.backtest_engine import BacktestEngine


def generate_mock_data(days=365):
    """Generate mock stock price data for demonstration."""
    print("Generating mock stock data...")

    # Create date range
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    dates = pd.date_range(start=start_date, end=end_date, freq='D')

    # Generate price data with some trend and volatility
    np.random.seed(42)
    returns = np.random.normal(0.0005, 0.02, len(dates))  # Daily returns
    prices = 100 * np.exp(np.cumsum(returns))  # Price series

    # Create OHLC data
    df = pd.DataFrame({
        'open': prices * (1 + np.random.normal(0, 0.005, len(dates))),
        'high': prices * (1 + np.abs(np.random.normal(0.01, 0.005, len(dates)))),
        'low': prices * (1 - np.abs(np.random.normal(0.01, 0.005, len(dates)))),
        'close': prices,
        'volume': np.random.randint(1000000, 10000000, len(dates))
    }, index=dates)

    return df


def run_strategy(strategy, data, symbol):
    """Run a strategy backtest."""
    print(f"\n{'=' * 60}")
    print(f"Strategy: {strategy.name}")
    print(f"{'=' * 60}")

    # Create backtest engine
    engine = BacktestEngine(
        initial_capital=100000,
        commission=0.001,  # 0.1%
        slippage=0.0005    # 0.05%
    )

    # Run backtest
    print(f"\nRunning backtest on {len(data)} days of data...")
    results = engine.run(data, strategy, symbol)

    # Display results
    print(f"\n{'-' * 60}")
    print("BACKTEST RESULTS")
    print(f"{'-' * 60}")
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
    print(f"{'=' * 60}\n")

    return results


def main():
    """Run trading agents demo."""
    print("=" * 60)
    print("TRADING AGENTS DEMONSTRATION")
    print("=" * 60)
    print("\nThis demo shows how the trading agents work using mock data.")

    # Generate mock data
    data = generate_mock_data(days=730)  # 2 years of data
    symbol = "MOCK"

    print(f"Generated {len(data)} days of mock stock data")
    print(f"Date range: {data.index[0].date()} to {data.index[-1].date()}")
    print(f"Starting price: ${data['close'].iloc[0]:.2f}")
    print(f"Ending price: ${data['close'].iloc[-1]:.2f}")

    # Strategy 1: SMA Crossover
    sma_strategy = SMACrossoverStrategy(fast_period=20, slow_period=50)
    sma_results = run_strategy(sma_strategy, data, symbol)

    # Strategy 2: RSI Mean Reversion
    rsi_strategy = RSIStrategy(period=14, oversold=30, overbought=70)
    rsi_results = run_strategy(rsi_strategy, data, symbol)

    # Compare strategies
    print("\n" + "=" * 60)
    print("STRATEGY COMPARISON")
    print("=" * 60)
    print(f"{'Strategy':<30} {'Return':>15} {'Trades':>14}")
    print("-" * 60)
    print(f"{sma_strategy.name:<30} {sma_results['total_return']:>14.2%} {sma_results['total_trades']:>14}")
    print(f"{rsi_strategy.name:<30} {rsi_results['total_return']:>14.2%} {rsi_results['total_trades']:>14}")
    print("=" * 60)

    # Determine best strategy
    if sma_results['total_return'] > rsi_results['total_return']:
        best = sma_strategy.name
        best_return = sma_results['total_return']
    else:
        best = rsi_strategy.name
        best_return = rsi_results['total_return']

    print(f"\nBest Strategy: {best} with {best_return:.2%} return")
    print("\nTrading Agents Demo Complete!")


if __name__ == "__main__":
    main()
