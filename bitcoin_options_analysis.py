#!/usr/bin/env python3
"""
Bitcoin Options Strategy Analysis

This script runs the options-enhanced parallel channel strategy on Bitcoin for the last 2 years.
"""

import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

# Import the options strategy
from options_enhanced_strategy import OptionsEnhancedStrategy

def run_bitcoin_options_analysis():
    """
    Run options strategy on Bitcoin for the last 2 years
    """
    ticker = 'BTC-USD'
    asset_name = 'Bitcoin'
    
    print(f"\n{'='*80}")
    print(f"BITCOIN OPTIONS STRATEGY ANALYSIS - LAST 2 YEARS")
    print(f"{'='*80}")
    
    try:
        # Initialize strategy with parameters optimized for Bitcoin
        strategy = OptionsEnhancedStrategy(
            ticker=ticker,
            threshold=0.03,  # 3% channel proximity threshold (higher for crypto volatility)
            take_profit=0.20,  # 20% take profit (higher for crypto volatility)
            stop_loss=0.10,    # 10% stop loss (higher for crypto volatility)
            confirmations=2,   # Require 2 timeframe confirmations
            options_strategy='balanced',
            max_options_risk=0.04  # 4% max risk per trade (higher for crypto)
        )
        
        # Load data for all timeframes
        print(f"Loading multi-timeframe data for {asset_name} (last 2 years)...")
        strategy.load_multi_timeframe_data(ticker)
        
        # Check if data was loaded successfully
        if not strategy.timeframe_data:
            print("No data loaded. Exiting.")
            return None, None
        
        print(f"Data loaded successfully:")
        for tf_name, data in strategy.timeframe_data.items():
            print(f"  {tf_name}: {len(data)} data points")
            if len(data) > 0:
                start_date = data.index[0]
                end_date = data.index[-1]
                print(f"    Date Range: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
        
        # Run backtest
        print(f"\nRunning options backtest for {asset_name}...")
        results = strategy.backtest(ticker)
        
        # Print detailed results
        print(f"\n{'='*60}")
        print(f"DETAILED RESULTS FOR {asset_name}")
        print(f"{'='*60}")
        
        strategy.print_options_results()
        
        # Show trade breakdown
        show_bitcoin_trade_breakdown(strategy)
        
        # Show timeframe analysis
        show_bitcoin_timeframe_analysis(strategy)
        
        # Show profit/loss distribution
        show_bitcoin_pnl_distribution(strategy)
        
        # Show Bitcoin-specific metrics
        show_bitcoin_specific_metrics(strategy)
        
        # Plot results
        try:
            print("\nGenerating portfolio performance charts...")
            strategy.plot_options_results()
        except Exception as e:
            print(f"Error plotting portfolio results: {e}")
        
        # Plot trade analysis
        try:
            print("\nGenerating trade analysis charts...")
            strategy.plot_trade_analysis(results)
        except Exception as e:
            print(f"Error plotting trade analysis: {e}")
        
        # Save trades
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"BTC_USD_options_enhanced_{timestamp}_trades.csv"
        strategy.save_options_trades_to_csv(filename)
        
        return results, strategy
        
    except Exception as e:
        print(f"Error analyzing {asset_name}: {e}")
        import traceback
        traceback.print_exc()
        return None, None

def show_bitcoin_trade_breakdown(strategy):
    """
    Show detailed trade breakdown for Bitcoin
    """
    if not strategy.trades:
        print("No trades to analyze")
        return
    
    print(f"\n{'='*60}")
    print("BITCOIN TRADE BREAKDOWN ANALYSIS")
    print(f"{'='*60}")
    
    # Basic statistics
    total_trades = len(strategy.trades)
    winning_trades = len([t for t in strategy.trades if t['pnl'] > 0])
    losing_trades = len([t for t in strategy.trades if t['pnl'] < 0])
    
    print(f"Total Trades: {total_trades}")
    print(f"Winning Trades: {winning_trades}")
    print(f"Losing Trades: {losing_trades}")
    print(f"Win Rate: {(winning_trades/total_trades)*100:.2f}%")
    
    # P&L analysis
    total_pnl = sum(t['pnl'] for t in strategy.trades)
    winning_pnl = sum(t['pnl'] for t in strategy.trades if t['pnl'] > 0)
    losing_pnl = sum(t['pnl'] for t in strategy.trades if t['pnl'] < 0)
    
    print(f"\nP&L Analysis:")
    print(f"Total P&L: ${total_pnl:,.2f}")
    print(f"Winning Trades P&L: ${winning_pnl:,.2f}")
    print(f"Losing Trades P&L: ${losing_pnl:,.2f}")
    print(f"Net P&L: ${winning_pnl + losing_pnl:,.2f}")
    
    # Average analysis
    if winning_trades > 0:
        avg_win = winning_pnl / winning_trades
        print(f"Average Win: ${avg_win:,.2f}")
    
    if losing_trades > 0:
        avg_loss = losing_pnl / losing_trades
        print(f"Average Loss: ${avg_loss:,.2f}")
    
    # Strategy breakdown
    print(f"\nStrategy Breakdown:")
    strategies = {}
    for trade in strategy.trades:
        strat = trade['options_strategy']
        if strat not in strategies:
            strategies[strat] = {'count': 0, 'pnl': 0}
        strategies[strat]['count'] += 1
        strategies[strat]['pnl'] += trade['pnl']
    
    for strat, data in strategies.items():
        avg_pnl = data['pnl'] / data['count']
        print(f"  {strat}: {data['count']} trades, ${data['pnl']:,.2f} total P&L, ${avg_pnl:,.2f} avg")
    
    # Timeframe breakdown
    print(f"\nTimeframe Breakdown:")
    timeframes = {}
    for trade in strategy.trades:
        tf = trade['timeframe']
        if tf not in timeframes:
            timeframes[tf] = {'count': 0, 'pnl': 0}
        timeframes[tf]['count'] += 1
        timeframes[tf]['pnl'] += trade['pnl']
    
    for tf, data in timeframes.items():
        avg_pnl = data['pnl'] / data['count']
        print(f"  {tf}: {data['count']} trades, ${data['pnl']:,.2f} total P&L, ${avg_pnl:,.2f} avg")
    
    # Exit reason breakdown
    print(f"\nExit Reason Breakdown:")
    exit_reasons = {}
    for trade in strategy.trades:
        reason = trade['exit_reason']
        if reason not in exit_reasons:
            exit_reasons[reason] = {'count': 0, 'pnl': 0}
        exit_reasons[reason]['count'] += 1
        exit_reasons[reason]['pnl'] += trade['pnl']
    
    for reason, data in exit_reasons.items():
        avg_pnl = data['pnl'] / data['count']
        print(f"  {reason}: {data['count']} trades, ${data['pnl']:,.2f} total P&L, ${avg_pnl:,.2f} avg")

def show_bitcoin_timeframe_analysis(strategy):
    """
    Show detailed timeframe analysis for Bitcoin
    """
    if not strategy.trades:
        return
    
    print(f"\n{'='*60}")
    print("BITCOIN TIMEFRAME PERFORMANCE ANALYSIS")
    print(f"{'='*60}")
    
    # Group trades by timeframe
    tf_performance = {}
    for trade in strategy.trades:
        tf = trade['timeframe']
        if tf not in tf_performance:
            tf_performance[tf] = {
                'trades': [],
                'total_pnl': 0,
                'winning_trades': 0,
                'total_trades': 0
            }
        
        tf_performance[tf]['trades'].append(trade)
        tf_performance[tf]['total_pnl'] += trade['pnl']
        tf_performance[tf]['total_trades'] += 1
        
        if trade['pnl'] > 0:
            tf_performance[tf]['winning_trades'] += 1
    
    # Calculate metrics for each timeframe
    for tf, data in tf_performance.items():
        win_rate = (data['winning_trades'] / data['total_trades']) * 100
        avg_pnl = data['total_pnl'] / data['total_trades']
        
        print(f"\n{tf} Timeframe:")
        print(f"  Total Trades: {data['total_trades']}")
        print(f"  Win Rate: {win_rate:.2f}%")
        print(f"  Total P&L: ${data['total_pnl']:,.2f}")
        print(f"  Average P&L per Trade: ${avg_pnl:,.2f}")
        
        # Show best and worst trades
        trades = data['trades']
        if trades:
            best_trade = max(trades, key=lambda x: x['pnl'])
            worst_trade = min(trades, key=lambda x: x['pnl'])
            
            print(f"  Best Trade: ${best_trade['pnl']:,.2f} ({best_trade['pnl_pct']:.2%})")
            print(f"  Worst Trade: ${worst_trade['pnl']:,.2f} ({worst_trade['pnl_pct']:.2%})")

def show_bitcoin_pnl_distribution(strategy):
    """
    Show P&L distribution analysis for Bitcoin
    """
    if not strategy.trades:
        return
    
    print(f"\n{'='*60}")
    print("BITCOIN P&L DISTRIBUTION ANALYSIS")
    print(f"{'='*60}")
    
    pnl_values = [trade['pnl'] for trade in strategy.trades]
    pnl_pcts = [trade['pnl_pct'] for trade in strategy.trades]
    
    # Basic statistics
    print(f"P&L Statistics:")
    print(f"  Mean P&L: ${np.mean(pnl_values):,.2f}")
    print(f"  Median P&L: ${np.median(pnl_values):,.2f}")
    print(f"  Standard Deviation: ${np.std(pnl_values):,.2f}")
    print(f"  Min P&L: ${min(pnl_values):,.2f}")
    print(f"  Max P&L: ${max(pnl_values):,.2f}")
    
    # P&L ranges (adjusted for crypto volatility)
    print(f"\nP&L Ranges:")
    ranges = [
        (-float('inf'), -2000, "Large Losses (<-$2000)"),
        (-2000, -500, "Medium Losses (-$2000 to -$500)"),
        (-500, 0, "Small Losses (-$500 to $0)"),
        (0, 500, "Small Gains ($0 to $500)"),
        (500, 2000, "Medium Gains ($500 to $2000)"),
        (2000, float('inf'), "Large Gains (>$2000)")
    ]
    
    for min_val, max_val, label in ranges:
        if max_val == float('inf'):
            count = sum(1 for pnl in pnl_values if pnl >= min_val)
        else:
            count = sum(1 for pnl in pnl_values if min_val <= pnl < max_val)
        
        percentage = (count / len(pnl_values)) * 100
        print(f"  {label}: {count} trades ({percentage:.1f}%)")
    
    # Profit factor
    winning_pnl = sum(pnl for pnl in pnl_values if pnl > 0)
    losing_pnl = abs(sum(pnl for pnl in pnl_values if pnl < 0))
    
    if losing_pnl > 0:
        profit_factor = winning_pnl / losing_pnl
        print(f"\nProfit Factor: {profit_factor:.2f}")
        print(f"  Total Winning P&L: ${winning_pnl:,.2f}")
        print(f"  Total Losing P&L: ${losing_pnl:,.2f}")

def show_bitcoin_specific_metrics(strategy):
    """
    Show Bitcoin-specific metrics and insights
    """
    if not strategy.trades:
        return
    
    print(f"\n{'='*60}")
    print("BITCOIN-SPECIFIC METRICS")
    print(f"{'='*60}")
    
    # Analyze trade frequency over time
    print("Trade Frequency Analysis:")
    trade_dates = [trade['entry_date'] for trade in strategy.trades]
    trade_dates.sort()
    
    if len(trade_dates) > 1:
        first_trade = trade_dates[0]
        last_trade = trade_dates[-1]
        total_days = (last_trade - first_trade).days
        
        print(f"  First Trade: {first_trade.strftime('%Y-%m-%d')}")
        print(f"  Last Trade: {last_trade.strftime('%Y-%m-%d')}")
        print(f"  Total Trading Period: {total_days} days")
        print(f"  Average Trades per Day: {len(strategy.trades) / total_days:.2f}")
    
    # Analyze volatility periods
    print(f"\nVolatility Analysis:")
    pnl_values = [trade['pnl'] for trade in strategy.trades]
    volatility = np.std(pnl_values)
    print(f"  P&L Volatility: ${volatility:,.2f}")
    
    # Find most profitable periods
    print(f"\nPerformance Periods:")
    monthly_performance = {}
    for trade in strategy.trades:
        month_key = trade['entry_date'].strftime('%Y-%m')
        if month_key not in monthly_performance:
            monthly_performance[month_key] = 0
        monthly_performance[month_key] += trade['pnl']
    
    # Show top 5 months
    top_months = sorted(monthly_performance.items(), key=lambda x: x[1], reverse=True)[:5]
    print(f"  Top 5 Most Profitable Months:")
    for month, pnl in top_months:
        print(f"    {month}: ${pnl:,.2f}")
    
    # Show bottom 5 months
    bottom_months = sorted(monthly_performance.items(), key=lambda x: x[1])[:5]
    print(f"  Bottom 5 Least Profitable Months:")
    for month, pnl in bottom_months:
        print(f"    {month}: ${pnl:,.2f}")

if __name__ == "__main__":
    print("Running Bitcoin options strategy analysis for the last 2 years...")
    results, strategy = run_bitcoin_options_analysis()
    
    if results:
        print(f"\n{'='*80}")
        print("BITCOIN ANALYSIS COMPLETED SUCCESSFULLY!")
        print(f"{'='*80}")
        print(f"Bitcoin generated {results.get('total_options_trades', 0)} trades")
        print(f"with a win rate of {results.get('options_win_rate', 0):.2%}")
        print(f"and total P&L of ${results.get('total_options_pnl', 0):,.2f}")
        print(f"over the last 2 years")
    else:
        print("Bitcoin analysis failed. Please check the error messages above.")


