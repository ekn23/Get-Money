"""Performance analysis for backtesting results."""

from typing import Dict, List
import pandas as pd
import numpy as np


class PerformanceAnalyzer:
    """Analyze backtest performance metrics."""

    def __init__(
        self,
        trades: List[Dict],
        equity_curve: List[Dict],
        initial_capital: float
    ):
        """
        Initialize performance analyzer.

        Args:
            trades: List of completed trades
            equity_curve: List of portfolio values over time
            initial_capital: Starting capital
        """
        self.trades = trades
        self.equity_curve = equity_curve
        self.initial_capital = initial_capital

    def get_metrics(self) -> Dict:
        """
        Calculate comprehensive performance metrics.

        Returns:
            Dictionary of performance metrics
        """
        if not self.equity_curve:
            return self._empty_metrics()

        # Convert to DataFrame
        equity_df = pd.DataFrame(self.equity_curve)
        trades_df = pd.DataFrame(self.trades) if self.trades else pd.DataFrame()

        # Basic metrics
        final_value = equity_df["portfolio_value"].iloc[-1]
        total_return = (final_value - self.initial_capital) / self.initial_capital

        # Trade metrics
        total_trades = len(self.trades)
        if total_trades > 0:
            winning_trades = sum(1 for t in self.trades if t["profit_loss"] > 0)
            losing_trades = total_trades - winning_trades
            win_rate = winning_trades / total_trades

            avg_win = trades_df[trades_df["profit_loss"] > 0]["profit_loss"].mean() if winning_trades > 0 else 0
            avg_loss = trades_df[trades_df["profit_loss"] < 0]["profit_loss"].mean() if losing_trades > 0 else 0

            profit_factor = (
                abs(trades_df[trades_df["profit_loss"] > 0]["profit_loss"].sum() /
                    trades_df[trades_df["profit_loss"] < 0]["profit_loss"].sum())
                if losing_trades > 0 else 0
            )
        else:
            winning_trades = 0
            losing_trades = 0
            win_rate = 0
            avg_win = 0
            avg_loss = 0
            profit_factor = 0

        # Calculate returns
        equity_df["returns"] = equity_df["portfolio_value"].pct_change()

        # Sharpe ratio (assuming 252 trading days)
        returns_mean = equity_df["returns"].mean()
        returns_std = equity_df["returns"].std()
        sharpe_ratio = (returns_mean / returns_std) * np.sqrt(252) if returns_std > 0 else 0

        # Maximum drawdown
        equity_df["cummax"] = equity_df["portfolio_value"].cummax()
        equity_df["drawdown"] = (equity_df["portfolio_value"] - equity_df["cummax"]) / equity_df["cummax"]
        max_drawdown = equity_df["drawdown"].min()

        # Sortino ratio (downside deviation)
        downside_returns = equity_df["returns"][equity_df["returns"] < 0]
        downside_std = downside_returns.std()
        sortino_ratio = (returns_mean / downside_std) * np.sqrt(252) if downside_std > 0 else 0

        return {
            "initial_capital": self.initial_capital,
            "final_value": final_value,
            "total_return": total_return,
            "total_trades": total_trades,
            "winning_trades": winning_trades,
            "losing_trades": losing_trades,
            "win_rate": win_rate,
            "avg_win": avg_win,
            "avg_loss": avg_loss,
            "profit_factor": profit_factor,
            "sharpe_ratio": sharpe_ratio,
            "sortino_ratio": sortino_ratio,
            "max_drawdown": max_drawdown,
            "trades": self.trades,
            "equity_curve": equity_df.to_dict("records")
        }

    def _empty_metrics(self) -> Dict:
        """Return empty metrics when no data available."""
        return {
            "initial_capital": self.initial_capital,
            "final_value": self.initial_capital,
            "total_return": 0,
            "total_trades": 0,
            "winning_trades": 0,
            "losing_trades": 0,
            "win_rate": 0,
            "avg_win": 0,
            "avg_loss": 0,
            "profit_factor": 0,
            "sharpe_ratio": 0,
            "sortino_ratio": 0,
            "max_drawdown": 0,
            "trades": [],
            "equity_curve": []
        }

    def plot_equity_curve(self, save_path: str = None):
        """
        Plot equity curve.

        Args:
            save_path: Path to save plot (if None, display instead)
        """
        try:
            import matplotlib.pyplot as plt

            df = pd.DataFrame(self.equity_curve)

            fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))

            # Equity curve
            ax1.plot(df["timestamp"], df["portfolio_value"], label="Portfolio Value")
            ax1.axhline(y=self.initial_capital, color="r", linestyle="--", label="Initial Capital")
            ax1.set_title("Equity Curve")
            ax1.set_ylabel("Portfolio Value ($)")
            ax1.legend()
            ax1.grid(True)

            # Drawdown
            df["cummax"] = df["portfolio_value"].cummax()
            df["drawdown"] = (df["portfolio_value"] - df["cummax"]) / df["cummax"]
            ax2.fill_between(df["timestamp"], df["drawdown"], 0, alpha=0.3, color="red")
            ax2.set_title("Drawdown")
            ax2.set_ylabel("Drawdown (%)")
            ax2.set_xlabel("Date")
            ax2.grid(True)

            plt.tight_layout()

            if save_path:
                plt.savefig(save_path)
                print(f"Plot saved to {save_path}")
            else:
                plt.show()

        except ImportError:
            print("matplotlib not available for plotting")
