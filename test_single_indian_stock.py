#!/usr/bin/env python3
"""
Test Single Indian Stock Options Strategy

This script tests the options strategy on a single Indian stock for debugging and testing.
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

def test_single_indian_stock(ticker='RELIANCE.NS', company_name='Reliance Industries'):
    """
    Test options strategy on a single Indian stock
    """
    print(f"\n{'='*60}")
    print(f"TESTING OPTIONS STRATEGY ON: {company_name} ({ticker})")
    print(f"{'='*60}")
    
    try:
        # Initialize strategy with conservative parameters for Indian market
        strategy = OptionsEnhancedStrategy(
            ticker=ticker,
            threshold=0.025,  # 2.5% channel proximity threshold
            take_profit=0.15,  # 15% take profit (higher for Indian market volatility)
            stop_loss=0.08,    # 8% stop loss
            confirmations=2,   # Require 2 timeframe confirmations
            options_strategy='balanced',
            max_options_risk=0.025  # 2.5% max risk per trade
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
        
        # Print results
        print(f"\nBacktest completed!")
        print(f"Results for {company_name}:")
        print(f"  Total Options Trades: {results.get('total_options_trades', 0)}")
        print(f"  Win Rate: {results.get('options_win_rate', 0):.2%}")
        print(f"  Total P&L: ${results.get('total_options_pnl', 0):,.2f}")
        print(f"  ROI: {results.get('options_roi', 0):.2%}")
        print(f"  Final Portfolio Value: ${results.get('final_portfolio_value', 10000):,.2f}")
        
        # Print detailed results if trades exist
        if results.get('total_options_trades', 0) > 0:
            strategy.print_options_results()
            
            # Plot results
            try:
                strategy.plot_options_results()
            except Exception as e:
                print(f"Error plotting portfolio results: {e}")
            
            # Plot trade analysis
            try:
                strategy.plot_trade_analysis(results)
            except Exception as e:
                print(f"Error plotting trade analysis: {e}")
        
        # Save trades to CSV
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{ticker.replace('.NS', '')}_test_{timestamp}_trades.csv"
        strategy.save_options_trades_to_csv(filename)
        
        return results, strategy
        
    except Exception as e:
        print(f"Error testing {company_name}: {e}")
        import traceback
        traceback.print_exc()
        return None, None

def test_multiple_indian_stocks():
    """
    Test options strategy on multiple Indian stocks
    """
    
    # Indian blue-chip stocks for testing
    test_stocks = {
        'RELIANCE.NS': 'Reliance Industries',
        'TCS.NS': 'Tata Consultancy Services'
    }
    
    print("="*80)
    print("TESTING OPTIONS STRATEGY ON INDIAN STOCKS")
    print("="*80)
    
    results = {}
    
    for ticker, company_name in test_stocks.items():
        print(f"\nTesting {company_name}...")
        result, strategy = test_single_indian_stock(ticker, company_name)
        
        if result:
            results[ticker] = {
                'company_name': company_name,
                'results': result
            }
    
    # Print summary
    if results:
        print("\n" + "="*60)
        print("TESTING SUMMARY")
        print("="*60)
        
        for ticker, data in results.items():
            results_data = data['results']
            print(f"\n{data['company_name']} ({ticker}):")
            print(f"  Trades: {results_data.get('total_options_trades', 0)}")
            print(f"  Win Rate: {results_data.get('options_win_rate', 0):.2%}")
            print(f"  P&L: ${results_data.get('total_options_pnl', 0):,.2f}")
            print(f"  ROI: {results_data.get('options_roi', 0):.2%}")
    
    return results

if __name__ == "__main__":
    # Test single stock
    print("Testing single Indian stock...")
    results, strategy = test_single_indian_stock('RELIANCE.NS', 'Reliance Industries')
    
    # Uncomment to test multiple stocks
    # print("\nTesting multiple Indian stocks...")
    # all_results = test_multiple_indian_stocks()

