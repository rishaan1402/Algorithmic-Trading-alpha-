#!/usr/bin/env python3
"""
Indian Blue-Chip Stocks Options Strategy Runner

This script runs the options-enhanced parallel channel strategy on 5 major Indian blue-chip stocks.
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

def run_indian_stocks_options():
    """
    Run options strategy on 5 Indian blue-chip stocks
    """
    
    # Indian blue-chip stocks with their NSE symbols
    indian_stocks = {
        'RELIANCE.NS': 'Reliance Industries',
        'TCS.NS': 'Tata Consultancy Services', 
        'HDFCBANK.NS': 'HDFC Bank',
        'INFY.NS': 'Infosys',
        'ICICIBANK.NS': 'ICICI Bank'
    }
    
    print("="*80)
    print("INDIAN BLUE-CHIP STOCKS OPTIONS STRATEGY")
    print("="*80)
    print(f"Running options strategy on {len(indian_stocks)} Indian stocks...")
    print()
    
    # Store results for all stocks
    all_results = {}
    
    for ticker, company_name in indian_stocks.items():
        print(f"\n{'='*60}")
        print(f"ANALYZING: {company_name} ({ticker})")
        print(f"{'='*60}")
        
        try:
            # Initialize strategy for Indian stock
            strategy = OptionsEnhancedStrategy(
                ticker=ticker,
                threshold=0.02,  # 2% channel proximity threshold
                take_profit=0.12,  # 12% take profit (higher for Indian market volatility)
                stop_loss=0.06,    # 6% stop loss
                confirmations=2,   # Require 2 timeframe confirmations
                options_strategy='balanced',
                max_options_risk=0.03  # 3% max risk per trade
            )
            
            # Load data for all timeframes
            print(f"Loading data for {company_name}...")
            strategy.load_multi_timeframe_data(ticker)
            
            # Run backtest
            print(f"Running options backtest for {company_name}...")
            results = strategy.backtest(ticker)
            
            # Store results
            all_results[ticker] = {
                'company_name': company_name,
                'results': results,
                'strategy': strategy
            }
            
            # Print results
            print(f"\nResults for {company_name}:")
            print(f"  Total Options Trades: {results.get('total_options_trades', 0)}")
            print(f"  Win Rate: {results.get('options_win_rate', 0):.2%}")
            print(f"  Total P&L: ${results.get('total_options_pnl', 0):,.2f}")
            print(f"  ROI: {results.get('options_roi', 0):.2%}")
            print(f"  Final Portfolio Value: ${results.get('final_portfolio_value', 10000):,.2f}")
            
            # Save trades to CSV
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{ticker.replace('.NS', '')}_options_enhanced_{timestamp}_trades.csv"
            strategy.save_options_trades_to_csv(filename)
            
        except Exception as e:
            print(f"Error analyzing {company_name}: {e}")
            import traceback
            traceback.print_exc()
            continue
    
    # Print summary of all results
    print("\n" + "="*80)
    print("SUMMARY OF ALL INDIAN STOCKS ANALYSIS")
    print("="*80)
    
    summary_data = []
    for ticker, data in all_results.items():
        results = data['results']
        summary_data.append({
            'Stock': data['company_name'],
            'Ticker': ticker,
            'Total Trades': results.get('total_options_trades', 0),
            'Win Rate': f"{results.get('options_win_rate', 0):.2%}",
            'Total P&L': f"${results.get('total_options_pnl', 0):,.2f}",
            'ROI': f"{results.get('options_roi', 0):.2%}",
            'Final Value': f"${results.get('final_portfolio_value', 10000):,.2f}"
        })
    
    # Create summary DataFrame
    summary_df = pd.DataFrame(summary_data)
    print(summary_df.to_string(index=False))
    
    # Calculate overall performance
    total_trades = sum(data['results'].get('total_options_trades', 0) for data in all_results.values())
    total_pnl = sum(data['results'].get('total_options_pnl', 0) for data in all_results.values())
    avg_roi = np.mean([data['results'].get('options_roi', 0) for data in all_results.values()])
    
    print(f"\nOVERALL PERFORMANCE:")
    print(f"  Total Trades Across All Stocks: {total_trades}")
    print(f"  Total P&L Across All Stocks: ${total_pnl:,.2f}")
    print(f"  Average ROI: {avg_roi:.2%}")
    
    # Plot comparison of all stocks
    plot_indian_stocks_comparison(all_results)
    
    return all_results

def plot_indian_stocks_comparison(all_results):
    """
    Create comparison plots for all Indian stocks
    """
    if not all_results:
        print("No results to plot")
        return
    
    # Prepare data for plotting
    stock_names = []
    total_pnls = []
    win_rates = []
    rois = []
    
    for ticker, data in all_results.items():
        results = data['results']
        stock_names.append(data['company_name'])
        total_pnls.append(results.get('total_options_pnl', 0))
        win_rates.append(results.get('options_win_rate', 0) * 100)
        rois.append(results.get('options_roi', 0) * 100)
    
    # Create comparison plots
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
    
    # 1. Total P&L Comparison
    colors = ['green' if pnl > 0 else 'red' for pnl in total_pnls]
    ax1.bar(stock_names, total_pnls, color=colors, alpha=0.7)
    ax1.set_title('Total P&L by Stock')
    ax1.set_ylabel('P&L ($)')
    ax1.axhline(y=0, color='black', linestyle='-', alpha=0.5)
    ax1.tick_params(axis='x', rotation=45)
    ax1.grid(True, alpha=0.3)
    
    # 2. Win Rate Comparison
    ax2.bar(stock_names, win_rates, color='skyblue', alpha=0.7)
    ax2.set_title('Win Rate by Stock')
    ax2.set_ylabel('Win Rate (%)')
    ax2.axhline(y=50, color='red', linestyle='--', alpha=0.7, label='50% Win Rate')
    ax2.tick_params(axis='x', rotation=45)
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    # 3. ROI Comparison
    colors = ['green' if roi > 0 else 'red' for roi in rois]
    ax3.bar(stock_names, rois, color=colors, alpha=0.7)
    ax3.set_title('ROI by Stock')
    ax3.set_ylabel('ROI (%)')
    ax3.axhline(y=0, color='black', linestyle='-', alpha=0.5)
    ax3.tick_params(axis='x', rotation=45)
    ax3.grid(True, alpha=0.3)
    
    # 4. Trade Count Comparison
    trade_counts = [data['results'].get('total_options_trades', 0) for data in all_results.values()]
    ax4.bar(stock_names, trade_counts, color='orange', alpha=0.7)
    ax4.set_title('Number of Trades by Stock')
    ax4.set_ylabel('Number of Trades')
    ax4.tick_params(axis='x', rotation=45)
    ax4.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.suptitle('Indian Blue-Chip Stocks Options Strategy Comparison', fontsize=16, fontweight='bold', y=0.98)
    plt.show()

def run_single_indian_stock(ticker, company_name):
    """
    Run options strategy on a single Indian stock with detailed analysis
    """
    print(f"\n{'='*60}")
    print(f"DETAILED ANALYSIS: {company_name} ({ticker})")
    print(f"{'='*60}")
    
    try:
        # Initialize strategy
        strategy = OptionsEnhancedStrategy(
            ticker=ticker,
            threshold=0.02,
            take_profit=0.12,
            stop_loss=0.06,
            confirmations=2,
            options_strategy='balanced',
            max_options_risk=0.03
        )
        
        # Load data
        print(f"Loading data for {company_name}...")
        strategy.load_multi_timeframe_data(ticker)
        
        # Run backtest
        print(f"Running options backtest for {company_name}...")
        results = strategy.backtest(ticker)
        
        # Print detailed results
        strategy.print_options_results()
        
        # Plot results
        strategy.plot_options_results()
        
        # Plot trade analysis
        strategy.plot_trade_analysis(results)
        
        # Save trades
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{ticker.replace('.NS', '')}_options_enhanced_{timestamp}_trades.csv"
        strategy.save_options_trades_to_csv(filename)
        
        return results, strategy
        
    except Exception as e:
        print(f"Error analyzing {company_name}: {e}")
        import traceback
        traceback.print_exc()
        return None, None

if __name__ == "__main__":
    # Run analysis on all Indian stocks
    results = run_indian_stocks_options()
    
    # Optionally run detailed analysis on a specific stock
    # Uncomment the line below to run detailed analysis on Reliance Industries
    # run_single_indian_stock('RELIANCE.NS', 'Reliance Industries')

