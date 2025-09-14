#!/usr/bin/env python3
"""
Debug script for the Parallel Channel Trading Strategy
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from parallel_channel_strategy import ParallelChannelStrategy

def debug_channel_calculation():
    """Debug the channel calculation process"""
    print("Debugging Channel Calculation Process")
    print("=" * 50)
    
    # Create strategy
    strategy = ParallelChannelStrategy(
        window_size=30,          # Smaller window for testing
        threshold_distance=0.02,  # 2% threshold
        take_profit=0.05,        # 5% take profit
        stop_loss=0.03           # 3% stop loss
    )
    
    # Load real data
    print("Loading AAPL data...")
    data = strategy.load_data("AAPL", period="1y", interval="1d")
    
    if data is None:
        print("Failed to load data")
        return
    
    print(f"Data loaded: {len(data)} points")
    print(f"Date range: {data.index[0].date()} to {data.index[-1].date()}")
    print(f"Price range: ${data['Close'].min():.2f} to ${data['Close'].max():.2f}")
    
    # Test extrema detection
    print("\n1. Testing Extrema Detection...")
    highs, lows = strategy.find_local_extrema(data, window=10)
    print(f"   Found {len(highs)} highs and {len(lows)} lows")
    
    if len(highs) > 0:
        print(f"   Sample highs: {highs.head(3)}")
    if len(lows) > 0:
        print(f"   Sample lows: {lows.head(3)}")
    
    # Test channel regression at different points
    print("\n2. Testing Channel Regression...")
    test_indices = [60, 120, 180, 240]  # Test at different points
    
    for idx in test_indices:
        if idx < len(data):
            print(f"\n   Testing at index {idx} (date: {data.index[idx].date()})")
            
            # Test regression
            regression_result = strategy.fit_channel_regression(data, max(0, idx-30), idx)
            
            if regression_result:
                upper_slope, upper_intercept, lower_slope, lower_intercept = regression_result
                print(f"   ✓ Regression successful:")
                print(f"     Upper: slope={upper_slope:.4f}, intercept={upper_intercept:.2f}")
                print(f"     Lower: slope={lower_slope:.4f}, intercept={lower_intercept:.2f}")
                
                # Test channel levels
                channel_levels = strategy.calculate_channel_levels(data, idx)
                if channel_levels:
                    upper, lower = channel_levels
                    current_price = data['Close'].iloc[idx]
                    print(f"   ✓ Channel levels calculated:")
                    print(f"     Upper: {upper:.2f}, Lower: {lower:.2f}")
                    print(f"     Current price: {current_price:.2f}")
                    
                    # Check entry conditions
                    entry_signal = strategy.check_entry_conditions(current_price, upper, lower)
                    print(f"   ✓ Entry signal: {entry_signal}")
                else:
                    print(f"   ✗ Channel levels calculation failed")
            else:
                print(f"   ✗ Regression failed - insufficient extrema points")
    
    # Test the backtest loop step by step
    print("\n3. Testing Backtest Loop Step by Step...")
    strategy.trades = []
    strategy.current_position = None
    
    # Test first 100 points
    test_data = data.head(100)
    print(f"   Testing on {len(test_data)} data points...")
    
    for i in range(len(test_data)):
        if i < 30:  # Skip first 30 points (need window)
            continue
            
        current_price = test_data['Close'].iloc[i]
        current_date = test_data.index[i]
        
        # Calculate channel levels
        channel_levels = strategy.calculate_channel_levels(test_data, i)
        
        if channel_levels:
            upper_level, lower_level = channel_levels
            
            # Check entry conditions
            if not strategy.current_position:
                entry_signal = strategy.check_entry_conditions(current_price, upper_level, lower_level)
                
                if entry_signal:
                    print(f"   ✓ Entry signal at {current_date.date()}: {entry_signal}")
                    print(f"     Price: ${current_price:.2f}, Upper: ${upper_level:.2f}, Lower: ${lower_level:.2f}")
                    strategy.execute_trade('entry', current_price, current_date, entry_signal)
                    break
        
        # Check exit conditions if we have a position
        if strategy.current_position:
            if strategy.check_exit_conditions(current_price, current_date):
                print(f"   ✓ Exit signal at {current_date.date()}")
                strategy.execute_trade('exit', current_price, current_date, None)
                break
    
    print(f"\n   Final state: Position={strategy.current_position}, Trades={len(strategy.trades)}")

def debug_parameter_sensitivity():
    """Test different parameter combinations to find working ones"""
    print("\n\nParameter Sensitivity Testing")
    print("=" * 50)
    
    # Load data
    strategy = ParallelChannelStrategy()
    data = strategy.load_data("AAPL", period="6mo", interval="1d")
    
    if data is None:
        return
    
    # Test different parameter combinations
    window_sizes = [20, 30, 40]
    thresholds = [0.01, 0.02, 0.03, 0.05]
    
    for window in window_sizes:
        for threshold in thresholds:
            print(f"\nTesting: Window={window}, Threshold={threshold}")
            
            test_strategy = ParallelChannelStrategy(
                window_size=window,
                threshold_distance=threshold,
                take_profit=0.05,
                stop_loss=0.03
            )
            
            # Run backtest
            results = test_strategy.backtest(data)
            
            if results['total_trades'] > 0:
                print(f"   ✓ SUCCESS: {results['total_trades']} trades, Return: {results['total_return']:.2%}")
            else:
                print(f"   ✗ No trades generated")

if __name__ == "__main__":
    debug_channel_calculation()
    debug_parameter_sensitivity()
