# Oanda Forex Trading Setup Guide

This guide will help you set up Oanda for forex trading with the trading bot.

## What is Oanda?

Oanda is a leading forex and CFD broker that provides:
- Practice (demo) accounts with virtual money
- Live forex trading with real money
- REST API for algorithmic trading
- Access to major currency pairs and commodities

## Step 1: Create an Oanda Account

### Practice Account (Recommended for Testing)

1. Visit [Oanda Practice Account Sign Up](https://www.oanda.com/us-en/trading/demo-account/)
2. Fill in your details
3. You'll receive $100,000 virtual money to practice with
4. No credit card required!

### Live Account (For Real Trading)

1. Visit [Oanda Live Account](https://www.oanda.com/)
2. Complete the registration and verification process
3. Fund your account

## Step 2: Get API Credentials

### Generate API Token

1. Log in to your Oanda account
2. Go to "Manage API Access" (usually in Account Settings)
3. Click "Generate" to create a new personal access token
4. **IMPORTANT:** Copy and save your token immediately - you won't be able to see it again!

### Find Your Account ID

1. In your Oanda dashboard
2. Look for your Account ID (format: XXX-XXX-XXXXXXXX-XXX)
3. You can find it in the account summary or settings

## Step 3: Configure the Trading Bot

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and add your Oanda credentials:
   ```bash
   # Oanda API Configuration
   OANDA_API_KEY=your_api_token_here
   OANDA_ACCOUNT_ID=your_account_id_here
   OANDA_PRACTICE=true  # Use true for practice, false for live
   ```

## Step 4: Test the Connection

Run the forex demo script:

```bash
python examples/forex_oanda_demo.py
```

You should see:
- Connection confirmation
- Your account balance
- Current forex prices
- Historical data for EUR/USD
- Backtest results for forex strategies

## Step 5: Understanding Forex Instruments

Oanda uses instrument names with underscores:

### Major Currency Pairs
- `EUR_USD` - Euro / US Dollar
- `GBP_USD` - British Pound / US Dollar
- `USD_JPY` - US Dollar / Japanese Yen
- `USD_CHF` - US Dollar / Swiss Franc

### Cross Pairs
- `EUR_GBP` - Euro / British Pound
- `EUR_JPY` - Euro / Japanese Yen
- `GBP_JPY` - British Pound / Japanese Yen

### Exotic Pairs
- `USD_ZAR` - US Dollar / South African Rand
- `USD_MXN` - US Dollar / Mexican Peso

## Step 6: Run Your First Forex Strategy

### Example: EUR/USD Trading

```python
from src.brokers.oanda_broker import OandaBroker
from src.strategies.sma_crossover import SMACrossoverStrategy
import os

# Initialize broker
broker = OandaBroker(
    api_key=os.getenv("OANDA_API_KEY"),
    account_id=os.getenv("OANDA_ACCOUNT_ID"),
    practice=True  # Use practice account
)

# Connect
broker.connect()

# Get account info
account = broker.get_account_info()
print(f"Balance: {account['balance']}")

# Get current price
price = broker.get_current_price("EUR_USD")
print(f"EUR/USD: {price['bid']} / {price['ask']}")

# Place a market order (example - use with caution!)
# broker.place_order(
#     instrument="EUR_USD",
#     units=1000,  # Buy 1000 units (0.01 lot)
#     order_type="MARKET",
#     stop_loss=1.0800,  # Set stop loss
#     take_profit=1.0900  # Set take profit
# )
```

## Forex Trading Basics

### Position Sizing
- **Standard Lot:** 100,000 units
- **Mini Lot:** 10,000 units
- **Micro Lot:** 1,000 units

Example: `units=1000` means you're trading 1 micro lot (0.01 standard lots)

### Pips and Spreads
- **Pip:** Smallest price movement (0.0001 for most pairs)
- **Spread:** Difference between bid and ask price
- **Commission:** Usually built into the spread

### Leverage
- Forex typically offers high leverage (50:1, 100:1, etc.)
- **Be careful!** Higher leverage means higher risk
- Start small and use proper risk management

## Risk Management for Forex

1. **Never risk more than 1-2% per trade**
2. **Always use stop losses**
3. **Start with practice account**
4. **Test strategies thoroughly before going live**
5. **Keep leverage conservative**
6. **Monitor news and economic events**

## Common Granularities (Timeframes)

- `S5`, `S10`, `S15`, `S30` - Seconds (5s, 10s, 15s, 30s)
- `M1`, `M2`, `M5`, `M15`, `M30` - Minutes
- `H1`, `H2`, `H4`, `H8`, `H12` - Hours
- `D` - Daily
- `W` - Weekly
- `M` - Monthly

## Example Strategy Adaptations for Forex

### Day Trading (M15 - H1)
- Fast SMA: 20 periods
- Slow SMA: 50 periods
- Good for EUR/USD, GBP/USD during London/NY sessions

### Swing Trading (H4 - D)
- Fast SMA: 50 periods
- Slow SMA: 200 periods
- Works well for trending pairs

### Scalping (M1 - M5)
- Fast SMA: 5 periods
- Slow SMA: 15 periods
- High frequency, tight stops
- **Only for experienced traders!**

## Trading Sessions

Forex is open 24/5. Best liquidity during:

- **Sydney:** 5pm - 2am EST
- **Tokyo:** 7pm - 4am EST
- **London:** 3am - 12pm EST (highest volume)
- **New York:** 8am - 5pm EST

**Best time to trade:** London/NY overlap (8am - 12pm EST)

## Next Steps

1. Practice with demo account
2. Study price action and chart patterns
3. Backtest strategies on historical data
4. Keep a trading journal
5. Only trade live when consistently profitable in demo

## Resources

- [Oanda API Documentation](https://developer.oanda.com/)
- [Forex Trading Guide](https://www.oanda.com/forex-trading/learn/)
- [Economic Calendar](https://www.oanda.com/forex-trading/analysis/economic-calendar/)

## Safety Warnings

⚠️ **IMPORTANT:**
- Forex trading involves significant risk
- You can lose more than your initial investment (with leverage)
- Past performance does not guarantee future results
- Start with a practice account
- Never trade with money you can't afford to lose
- Seek professional financial advice if needed

## Support

For issues:
1. Check your API credentials in `.env`
2. Ensure you're using the correct account ID
3. Verify your API token hasn't expired
4. Check Oanda server status
5. Review API documentation for changes

Happy Forex Trading! 📈🌍
