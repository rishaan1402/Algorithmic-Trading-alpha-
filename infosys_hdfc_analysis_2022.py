#!/usr/bin/env python3
"""
Infosys and HDFC Bank Options Strategy Analysis (2022 to Date)

This script runs the options-enhanced parallel channel strategy on Infosys and HDFC Bank
from January 2022 to the current date.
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

def run_infosys_hdfc_analysis():
    """
    Run options strategy on Infosys and HDFC Bank from 2022 to date
    """
    stocks = {
        'INFY.NS': 'Infosys',
        'HDFCBANK.NS': 'HDFC Bank'
    }
    
    start_date = '2022-01-01'
    end_date = datetime.now().strftime('%Y-%m-%d')
    
    print(f"\n{'='*80}")
    print(f"INFOSYS & HDFC BANK OPTIONS STRATEGY ANALYSIS")
    print(f"PERIOD: {start_date} to {end_date}")
    print(f"{'='*80}")
    
    results_summary = {}
    
    for ticker, company_name in stocks.items():
        print(f"\n{'='*60}")
        print(f"ANALYZING: {company_name} ({ticker})")
        print(f"PERIOD: {start_date} to {end_date}")
        print(f"{'='*60}")
        
        try:
            # Initialize strategy with parameters optimized for Indian stocks
            strategy = OptionsEnhancedStrategy(
                ticker=ticker,
                threshold=0.025,  # 2.5% channel proximity threshold
                take_profit=0.15,  # 15% take profit
                stop_loss=0.08,    # 8% stop loss
                confirmations=2,   # Require 2 timeframe confirmations
                options_strategy='balanced',
                max_options_risk=0.03  # 3% max risk per trade
            )
            
            # Load data for all timeframes
            print(f"Loading multi-timeframe data for {company_name}...")
            strategy.load_multi_timeframe_data(ticker)
            
            # Filter data to the specified date range
            print(f"Filtering data from {start_date} to {end_date}...")
            filtered_data = {}
            for tf_name, data in strategy.timeframe_data.items():
                if len(data) > 0:
                    # Convert start_date and end_date to datetime objects
                    start_dt = pd.to_datetime(start_date)
                    end_dt = pd.to_datetime(end_date)
                    
                    # Check if data index is timezone-aware and handle accordingly
                    if data.index.tz is not None:
                        # Data is timezone-aware, make comparison dates timezone-aware
                        start_dt = start_dt.tz_localize(data.index.tz)
                        end_dt = end_dt.tz_localize(data.index.tz)
                    else:
                        # Data is timezone-naive, make comparison dates timezone-naive
                        if start_dt.tz is not None:
                            start_dt = start_dt.tz_localize(None)
                        if end_dt.tz is not None:
                            end_dt = end_dt.tz_localize(None)
                    
                    # Filter data to the specified range
                    filtered_data[tf_name] = data[(data.index >= start_dt) & (data.index <= end_dt)]
                    
                    if len(filtered_data[tf_name]) > 0:
                        print(f"  {tf_name}: {len(filtered_data[tf_name])} data points after filtering")
                    else:
                        print(f"  {tf_name}: No data in specified date range")
                else:
                    filtered_data[tf_name] = data
            
            # Replace the original data with filtered data
            strategy.timeframe_data = filtered_data
            
            # Check if data was loaded successfully
            if not strategy.timeframe_data:
                print(f"No data loaded for {company_name}. Skipping...")
                continue
            
            print(f"Data loaded successfully:")
            for tf_name, data in strategy.timeframe_data.items():
                print(f"  {tf_name}: {len(data)} data points")
                if len(data) > 0:
                    start_date_actual = data.index[0]
                    end_date_actual = data.index[-1]
                    print(f"    Date Range: {start_date_actual.strftime('%Y-%m-%d')} to {end_date_actual.strftime('%Y-%m-%d')}")
            
            # Run backtest
            print(f"\nRunning options backtest for {company_name}...")
            results = strategy.backtest(ticker)
            
            if not results:
                print(f"Backtest failed for {company_name}. Skipping...")
                continue
            
            # Store results for summary
            results_summary[company_name] = {
                'ticker': ticker,
                'results': results,
                'strategy': strategy
            }
            
            # Print detailed results
            print(f"\n{'='*60}")
            print(f"DETAILED RESULTS FOR {company_name}")
            print(f"{'='*60}")
            
            strategy.print_options_results()
            
            # Show detailed trade breakdown
            show_detailed_trade_breakdown(strategy, company_name)
            
            # Show timeframe analysis
            show_timeframe_analysis(strategy, company_name)
            
            # Show P&L distribution
            show_pnl_distribution(strategy, company_name)
            
            # Show performance metrics
            show_performance_metrics(strategy, company_name)
            
            # Plot results
            try:
                print(f"\nGenerating portfolio performance charts for {company_name}...")
                strategy.plot_options_results()
            except Exception as e:
                print(f"Error plotting portfolio results for {company_name}: {e}")
            
            # Plot trade analysis
            try:
                print(f"\nGenerating trade analysis charts for {company_name}...")
                strategy.plot_trade_analysis(results)
            except Exception as e:
                print(f"Error plotting trade analysis for {company_name}: {e}")
            
            # Save trades
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{ticker.replace('.NS', '')}_options_enhanced_{timestamp}_trades.csv"
            strategy.save_options_trades_to_csv(filename)
            
            print(f"\n✅ {company_name} analysis completed successfully!")
            
        except Exception as e:
            print(f"❌ Error analyzing {company_name}: {e}")
            import traceback
            traceback.print_exc()
            continue
    
    # Show comprehensive summary
    if results_summary:
        show_comprehensive_summary(results_summary)
    
    return results_summary

def show_detailed_trade_breakdown(strategy, company_name):
    """
    Show detailed trade breakdown for a specific company
    """
    if not strategy.trades:
        print(f"No trades to analyze for {company_name}")
        return
    
    print(f"\n{'='*60}")
    print(f"{company_name.upper()} - DETAILED TRADE BREAKDOWN")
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

def show_timeframe_analysis(strategy, company_name):
    """
    Show detailed timeframe analysis for a specific company
    """
    if not strategy.trades:
        return
    
    print(f"\n{'='*60}")
    print(f"{company_name.upper()} - TIMEFRAME PERFORMANCE ANALYSIS")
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

def show_pnl_distribution(strategy, company_name):
    """
    Show P&L distribution analysis for a specific company
    """
    if not strategy.trades:
        return
    
    print(f"\n{'='*60}")
    print(f"{company_name.upper()} - P&L DISTRIBUTION ANALYSIS")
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
        (-1000, -200, "Medium Losses (-$1000 to -$200)"),
        (-200, 0, "Small Losses (-$200 to $0)"),
        (0, 200, "Small Gains ($0 to $200)"),
        (200, 1000, "Medium Gains ($200 to $1000)"),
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

def show_performance_metrics(strategy, company_name):
    """
    Show performance metrics for a specific company
    """
    if not strategy.trades:
        return
    
    print(f"\n{'='*60}")
    print(f"{company_name.upper()} - PERFORMANCE METRICS")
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

def show_comprehensive_summary(results_summary):
    """
    Show comprehensive summary comparing both stocks
    """
    print(f"\n{'='*80}")
    print("COMPREHENSIVE SUMMARY - INFOSYS vs HDFC BANK")
    print(f"{'='*80}")
    
    print(f"\n{'Stock':<20} {'Trades':<10} {'Win Rate':<12} {'Total P&L':<15} {'ROI':<10}")
    print("-" * 70)
    
    for company_name, data in results_summary.items():
        results = data['results']
        strategy = data['strategy']
        
        total_trades = results.get('total_options_trades', 0)
        win_rate = results.get('options_win_rate', 0) * 100
        total_pnl = results.get('total_options_pnl', 0)
        roi = (total_pnl / 10000) * 100  # Assuming $10,000 starting capital
        
        print(f"{company_name:<20} {total_trades:<10} {win_rate:<12.2f}% ${total_pnl:<14,.2f} {roi:<10.2f}%")
    
    print(f"\n{'='*80}")
    print("KEY INSIGHTS:")
    print(f"{'='*80}")
    
    for company_name, data in results_summary.items():
        results = data['results']
        strategy = data['strategy']
        
        print(f"\n📊 {company_name.upper()}:")
        print(f"  • Total Trades: {results.get('total_options_trades', 0)}")
        print(f"  • Win Rate: {results.get('options_win_rate', 0):.2%}")
        print(f"  • Total P&L: ${results.get('total_options_pnl', 0):,.2f}")
        print(f"  • ROI: {(results.get('total_options_pnl', 0) / 10000) * 100:.2f}%")
        
        if strategy.trades:
            # Show best trade
            best_trade = max(strategy.trades, key=lambda x: x['pnl'])
            print(f"  • Best Trade: ${best_trade['pnl']:,.2f} on {best_trade['entry_date'].strftime('%Y-%m-%d')}")
            
            # Show worst trade
            worst_trade = min(strategy.trades, key=lambda x: x['pnl'])
            print(f"  • Worst Trade: ${worst_trade['pnl']:,.2f} on {worst_trade['entry_date'].strftime('%Y-%m-%d')}")

if __name__ == "__main__":
    print("Running Infosys and HDFC Bank options strategy analysis from 2022 to date...")
    results_summary = run_infosys_hdfc_analysis()
    
    if results_summary:
        print(f"\n{'='*80}")
        print("ANALYSIS COMPLETED SUCCESSFULLY!")
        print(f"{'='*80}")
        print(f"Successfully analyzed {len(results_summary)} stocks:")
        for company_name in results_summary.keys():
            print(f"  ✅ {company_name}")
    else:
        print("Analysis failed for all stocks. Please check the error messages above.")
