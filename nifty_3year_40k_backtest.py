#!/usr/bin/env python3
"""
NIFTY 50 3-Year Backtest with ₹40,000 Capital

Uses the existing NiftyOptionsBacktest to simulate 3 years on ^NSEI
with Sharekhan credentials and prints comprehensive results.
"""

from datetime import datetime, timedelta
from nifty_1year_backtest import NiftyOptionsBacktest
from types import MethodType
import pandas as pd


def main():
    print("📈 NIFTY 50 OPTIONS - 3 YEAR BACKTEST")
    print("=" * 60)
    print("Capital: ₹40,000 | Asset: NIFTY 50 Options | Duration: 3 Years")

    # Sharekhan API credentials (as provided earlier)
    api_credentials = {
        'client_id': '05373274',
        'api_key': 'LtiPbocpMs07047wV9T5Dm84lHYE4CpK',
        'api_secret': '0S3MtbUK98QhoYZknTHaUYrHdtQvMRJf'
    }

    # Initialize backtest with ₹40,000
    backtest = NiftyOptionsBacktest(
        initial_capital=40000,
        api_credentials=api_credentials
    )

    # Make signals more permissive and focus on daily timeframe for 3-year span
    backtest.strategy_params['signal_threshold'] = 0.015
    backtest.strategy_params['confirmations_needed'] = 1
    backtest.strategy_params['max_positions'] = 1
    backtest.timeframe_weights = {'1D': 1.0}

    # Patch data loader to synthesize minimal 15M data from daily closes for exit logic
    original_get_nifty_data = backtest.get_nifty_data

    def make_patched(original_bound_method):
        def _patched(self, start_date, end_date):
            data = original_bound_method(start_date, end_date)
            if data and '1D' in data and (('15M' not in data) or len(data['15M']) == 0):
                daily = data['1D'].copy()
                # Create one synthetic intraday point per day at 00:00 with the daily close
                synthetic_index = pd.to_datetime(daily.index.date)
                synth = pd.DataFrame(index=synthetic_index, data={'Close': daily['Close'].values})
                data['15M'] = synth
            return data
        return _patched

    backtest.get_nifty_data = MethodType(make_patched(original_get_nifty_data), backtest)

    # 3-year period
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365 * 3)

    results = backtest.run_backtest(start_date, end_date)

    if not results or results.get('status') != 'SUCCESS':
        print(f"\n❌ Backtest failed: {results.get('message', 'Unknown error') if results else 'Unknown error'}")
        return results

    # Display results (reusing the formatting from 1-year script)
    print(f"\n📊 3-YEAR NIFTY 50 OPTIONS BACKTEST RESULTS")
    print("=" * 60)

    print(f"💰 FINANCIAL PERFORMANCE:")
    print(f"   Initial Capital: ₹{results['initial_capital']:,}")
    print(f"   Final Capital: ₹{results['final_capital']:,.0f}")
    print(f"   Total Return: {results['total_return']:.1%}")
    print(f"   Total Profit: ₹{results['final_capital'] - results['initial_capital']:,.0f}")

    print(f"\n📈 TRADING STATISTICS:")
    print(f"   Total Trades: {results['total_trades']}")
    print(f"   Winning Trades: {results['winning_trades']}")
    print(f"   Losing Trades: {results['losing_trades']}")
    print(f"   Win Rate: {results['win_rate']:.1%}")
    print(f"   Average Win: ₹{results['avg_win']:,.0f}")
    print(f"   Average Loss: ₹{results['avg_loss']:,.0f}")
    print(f"   Profit Factor: {abs(results['avg_win'] / results['avg_loss']) if results['avg_loss'] != 0 else 0:.2f}")

    print(f"\n📊 RISK METRICS:")
    print(f"   Maximum Drawdown: {results['max_drawdown']:.1%}")
    print(f"   Avg Monthly Return: {results['avg_monthly_return']:.1%}")
    print(f"   Monthly Volatility: {results['monthly_volatility']:.1%}")
    print(f"   Sharpe Ratio: {results['sharpe_ratio']:.2f}")

    return results


if __name__ == "__main__":
    res = main()
    print("\n✅ NIFTY 50 3-year backtest complete! 🎯")


