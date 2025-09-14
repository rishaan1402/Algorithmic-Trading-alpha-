#!/usr/bin/env python3
"""
Detailed ICICI Bank Analysis Script

This script runs detailed analysis on ICICI Bank including trade breakdown and visualizations.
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

def run_detailed_icici_analysis():
    """
    Run detailed analysis on ICICI Bank
    """
    ticker = 'ICICIBANK.NS'
    company_name = 'ICICI Bank'
    
    print(f"\n{'='*80}")
    print(f"DETAILED ANALYSIS: {company_name} ({ticker})")
    print(f"{'='*80}")
    
    try:
        # Initialize strategy with parameters optimized for ICICI Bank
        strategy = OptionsEnhancedStrategy(
            ticker=ticker,
            threshold=0.02,  # 2% channel proximity threshold
            take_profit=0.12,  # 12% take profit
            stop_loss=0.06,    # 6% stop loss
            confirmations=2,   # Require 2 timeframe confirmations
            options_strategy='balanced',
            max_options_risk=0.03  # 3% max risk per trade
        )
        
        # Load data for all timeframes
        print(f"Loading multi-timeframe data for {company_name}...")
        strategy.load_multi_timeframe_data(ticker)
        
        # Check if data was loaded successfully
        if not strategy.timeframe_data:
            print("No data loaded. Exiting.")
            return None, None
        
        print(f"Data loaded successfully:")
        for tf_name, data in strategy.timeframe_data.items():
            print(f"  {tf_name}: {len(data)} data points")
        
        # Run backtest
        print(f"\nRunning options backtest for {company_name}...")
        results = strategy.backtest(ticker)
        
        # Print detailed results
        print(f"\n{'='*60}")
        print(f"DETAILED RESULTS FOR {company_name}")
        print(f"{'='*60}")
        
        strategy.print_options_results()
        
        # Show trade breakdown
        show_trade_breakdown(strategy)
        
        # Show timeframe analysis
        show_timeframe_analysis(strategy)
        
        # Show profit/loss distribution
        show_pnl_distribution(strategy)
        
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
        filename = f"ICICIBANK_detailed_{timestamp}_trades.csv"
        strategy.save_options_trades_to_csv(filename)
        
        return results, strategy
        
    except Exception as e:
        print(f"Error analyzing {company_name}: {e}")
        import traceback
        traceback.print_exc()
        return None, None

def show_trade_breakdown(strategy):
    """
    Show detailed trade breakdown for ICICI Bank
    """
    if not strategy.trades:
        print("No trades to analyze")
        return
    
    print(f"\n{'='*60}")
    print("TRADE BREAKDOWN ANALYSIS")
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

def show_timeframe_analysis(strategy):
    """
    Show detailed timeframe analysis
    """
    if not strategy.trades:
        return
    
    print(f"\n{'='*60}")
    print("TIMEFRAME PERFORMANCE ANALYSIS")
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

def show_pnl_distribution(strategy):
    """
    Show P&L distribution analysis
    """
    if not strategy.trades:
        return
    
    print(f"\n{'='*60}")
    print("P&L DISTRIBUTION ANALYSIS")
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
    
    # P&L ranges
    print(f"\nP&L Ranges:")
    ranges = [
        (-float('inf'), -1000, "Large Losses (<-$1000)"),
        (-1000, -100, "Medium Losses (-$1000 to -$100)"),
        (-100, 0, "Small Losses (-$100 to $0)"),
        (0, 100, "Small Gains ($0 to $100)"),
        (100, 1000, "Medium Gains ($100 to $1000)"),
        (1000, float('inf'), "Large Gains (>$1000)")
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

if __name__ == "__main__":
    print("Running detailed ICICI Bank analysis...")
    results, strategy = run_detailed_icici_analysis()
    
    if results:
        print(f"\n{'='*80}")
        print("ANALYSIS COMPLETED SUCCESSFULLY!")
        print(f"{'='*80}")
        print(f"ICICI Bank generated {results.get('total_options_trades', 0)} trades")
        print(f"with a win rate of {results.get('options_win_rate', 0):.2%}")
        print(f"and total P&L of ${results.get('total_options_pnl', 0):,.2f}")
    else:
        print("Analysis failed. Please check the error messages above.")

