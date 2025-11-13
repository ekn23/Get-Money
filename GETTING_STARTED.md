# Getting Started with the Trading Bot

This guide will walk you through setting up and running your first trading bot.

## Prerequisites

- Python 3.8 or higher
- An Alpaca account (free paper trading account available at [alpaca.markets](https://alpaca.markets))

## Step 1: Installation

### Create a Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it
# On Linux/Mac:
source venv/bin/activate
# On Windows:
venv\Scripts\activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

**Note**: If you encounter issues installing `ta-lib`, you may need to install the C library first:

- **Mac**: `brew install ta-lib`
- **Linux**: `sudo apt-get install libta-lib-dev`
- **Windows**: Download from [here](https://www.lfd.uci.edu/~gohlke/pythonlibs/#ta-lib)

For now, you can skip `ta-lib` - the bot works without it for basic strategies.

## Step 2: Configuration

### Get Alpaca API Keys

1. Sign up for a free account at [alpaca.markets](https://alpaca.markets)
2. Navigate to your dashboard
3. Generate API keys (Paper Trading)
4. Copy your API Key and Secret Key

### Set Up Environment Variables

```bash
# Copy the example .env file
cp .env.example .env

# Edit .env with your credentials
# Add your Alpaca API keys:
ALPACA_API_KEY=your_api_key_here
ALPACA_SECRET_KEY=your_secret_key_here
```

### Verify Your Setup

```bash
python examples/check_account.py
```

This should connect to Alpaca and display your account information.

## Step 3: Run Your First Backtest

Let's test a Simple Moving Average (SMA) crossover strategy on historical data:

```bash
python examples/backtest_sma_strategy.py
```

This will:
1. Download 2 years of Apple (AAPL) stock data
2. Run the SMA crossover strategy
3. Show performance metrics
4. Generate an equity curve plot

**Expected Output:**
```
Initial Capital:    $100,000.00
Final Value:        $XXX,XXX.XX
Total Return:       XX.XX%
Total Trades:       XX
Win Rate:           XX.XX%
Sharpe Ratio:       X.XX
Max Drawdown:       -X.XX%
```

## Step 4: Try Different Strategies

### RSI Mean Reversion Strategy

```bash
python examples/backtest_rsi_strategy.py
```

This strategy:
- Buys when RSI < 30 (oversold)
- Sells when RSI > 70 (overbought)
- Works well in ranging markets

## Step 5: Run a Live Paper Trading Bot

**IMPORTANT**: This will run with PAPER TRADING (simulated money) by default.

```bash
python examples/live_trading_bot.py
```

The bot will:
1. Connect to Alpaca
2. Monitor specified stocks (AAPL, MSFT, GOOGL, TSLA)
3. Check for signals every 5 minutes
4. Execute trades automatically
5. Apply risk management rules

Press `Ctrl+C` to stop the bot.

## Understanding the Results

### Backtest Metrics

- **Total Return**: Overall profit/loss percentage
- **Win Rate**: Percentage of profitable trades
- **Sharpe Ratio**: Risk-adjusted returns (higher is better, >1 is good)
- **Max Drawdown**: Largest peak-to-trough decline (lower is better)
- **Profit Factor**: Gross profit / Gross loss (>1 means profitable)

### Risk Management

The bot automatically applies:
- **Position Sizing**: Max 10% of portfolio per trade (configurable in .env)
- **Stop Loss**: 2% stop loss on each trade (configurable)
- **Take Profit**: 5% take profit target (configurable)
- **Max Positions**: Maximum 5 concurrent positions (configurable)
- **Daily Loss Limit**: Stops trading if you lose 5% in one day (configurable)

## Next Steps

### Create Your Own Strategy

1. Create a new file in `src/strategies/`
2. Inherit from `BaseStrategy`
3. Implement the `generate_signals()` method

Example:

```python
from src.strategies.base_strategy import BaseStrategy
import pandas as pd

class MyStrategy(BaseStrategy):
    def __init__(self):
        super().__init__("My Custom Strategy")

    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        signals = pd.Series(0, index=data.index)

        # Your logic here
        # signals[condition] = 1   # Buy signal
        # signals[condition] = -1  # Sell signal

        return signals
```

### Backtest Your Strategy

```python
from src.backtesting.backtest_engine import BacktestEngine
from src.strategies.my_strategy import MyStrategy

strategy = MyStrategy()
engine = BacktestEngine(initial_capital=100000)
results = engine.run(data, strategy)
```

### Customize Risk Parameters

Edit `.env` file:

```bash
# Increase position size to 20%
MAX_POSITION_SIZE=0.2

# Tighter stop loss at 1%
STOP_LOSS_PERCENTAGE=0.01

# Higher take profit at 10%
TAKE_PROFIT_PERCENTAGE=0.10
```

## Safety Tips

1. **Always start with paper trading**
2. **Backtest thoroughly** before going live
3. **Start small** when you switch to live trading
4. **Monitor your bot** regularly
5. **Use stop losses** to limit downside
6. **Never risk more than you can afford to lose**

## Troubleshooting

### "Module not found" errors

Make sure you're in the project directory and the virtual environment is activated:
```bash
source venv/bin/activate  # or venv\Scripts\activate on Windows
```

### Connection errors

- Check your internet connection
- Verify your Alpaca API keys in `.env`
- Ensure you're using the correct base URL (paper vs. live)

### No trading signals

- Some strategies need more data (at least 50-100 days)
- Market conditions may not meet strategy criteria
- Try adjusting strategy parameters

## Resources

- [Alpaca API Documentation](https://alpaca.markets/docs/)
- [Technical Analysis Library](https://technical-analysis-library-in-python.readthedocs.io/)
- [Pandas Documentation](https://pandas.pydata.org/docs/)

## Need Help?

Check the `/examples` directory for more examples and usage patterns.

Happy Trading! 🚀
