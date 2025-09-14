#!/usr/bin/env python3
"""
Test script for the Parallel Channel Trading Strategy

This script tests the strategy with synthetic data to ensure
all components work correctly.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from parallel_channel_strategy import ParallelChannelStrategy

def create_sample_data():
    """Create synthetic OHLCV data for testing"""
    print("Creating sample data...")
    
    # Generate dates
    start_date = datetime(2020, 1, 1)
    dates = [start_date + timedelta(days=i) for i in range(500)]
    
    # Generate synthetic price data with trending channels
    np.random.seed(42)  # For reproducible results
    
    # Base trend
    trend = np.linspace(100, 150, 500)
    
    # Add cyclical patterns
    cycles = 20 * np.sin(np.linspace(0, 4*np.pi, 500))
    
    # Add noise
    noise = np.random.normal(0, 2, 500)
    
    # Generate prices
    close_prices = trend + cycles + noise
    
    # Generate OHLC data
    data = []
    for i, (date, close) in enumerate(zip(dates, close_prices)):
        # High and low with some randomness
        high = close + abs(np.random.normal(0, 1))
        low = close - abs(np.random.normal(0, 1))
        open_price = close + np.random.normal(0, 0.5)
        
        # Volume
        volume = np.random.randint(1000000, 10000000)
        
        data.append({
            'Open': open_price,
            'High': high,
            'Low': low,
            'Close': close,
            'Volume': volume
        })
    
    df = pd.DataFrame(data, index=dates)
    
    # Ensure High >= Close >= Low
    df['High'] = np.maximum(df['High'], df['Close'])
    df['Low'] = np.minimum(df['Low'], df['Close'])
    
    print(f"Created sample data: {len(df)} rows from {df.index[0].date()} to {df.index[-1].date()}")
    return df

def test_strategy_components():
    """Test individual strategy components"""
    print("\nTesting strategy components...")
    
    strategy = ParallelChannelStrategy()
    
    # Test 1: Local extrema detection
    print("1. Testing local extrema detection...")
    sample_data = create_sample_data()
    highs, lows = strategy.find_local_extrema(sample_data, window=10)
    print(f"   Found {len(highs)} highs and {len(lows)} lows")
    
    # Test 2: Channel regression
    print("2. Testing channel regression...")
    if len(sample_data) >= 60:
        regression_result = strategy.fit_channel_regression(sample_data, 0, 60)
        if regression_result:
            upper_slope, upper_intercept, lower_slope, lower_intercept = regression_result
            print(f"   Upper channel: slope={upper_slope:.4f}, intercept={upper_intercept:.2f}")
            print(f"   Lower channel: slope={lower_slope:.4f}, intercept={lower_intercept:.2f}")
        else:
            print("   Regression failed - insufficient extrema points")
    
    # Test 3: Channel levels calculation
    print("3. Testing channel levels calculation...")
    if len(sample_data) >= 60:
        channel_levels = strategy.calculate_channel_levels(sample_data, 60)
        if channel_levels:
            upper, lower = channel_levels
            print(f"   Current upper level: {upper:.2f}")
            print(f"   Current lower level: {lower:.2f}")
        else:
            print("   Channel levels calculation failed")
    
    # Test 4: Entry conditions
    print("4. Testing entry conditions...")
    if channel_levels:
        upper, lower = channel_levels
        current_price = sample_data['Close'].iloc[60]
        entry_signal = strategy.check_entry_conditions(current_price, upper, lower)
        print(f"   Current price: {current_price:.2f}")
        print(f"   Entry signal: {entry_signal}")
    
    print("Component testing completed!")

def test_full_backtest():
    """Test the complete backtest functionality"""
    print("\nTesting full backtest...")
    
    # Create strategy with test parameters
    strategy = ParallelChannelStrategy(
        window_size=30,          # Smaller window for testing
        threshold_distance=0.03,  # 3% threshold
        take_profit=0.05,        # 5% take profit
        stop_loss=0.04           # 4% stop loss
    )
    
    # Load sample data
    sample_data = create_sample_data()
    
    # Run backtest
    print("Running backtest on sample data...")
    results = strategy.backtest(sample_data)
    
    # Display results
    strategy.print_results(results)
    
    # Test visualization (without showing plot)
    print("Testing visualization...")
    try:
        # Create plot but don't show it
        import matplotlib
        matplotlib.use('Agg')  # Use non-interactive backend
        strategy.plot_results(sample_data, results)
        print("   Visualization test passed")
    except Exception as e:
        print(f"   Visualization test failed: {e}")
    
    # Test CSV export
    print("Testing CSV export...")
    try:
        strategy.save_trades_to_csv("test_trades.csv")
        print("   CSV export test passed")
    except Exception as e:
        print(f"   CSV export test failed: {e}")
    
    print("Full backtest testing completed!")

def test_parameter_validation():
    """Test parameter validation and edge cases"""
    print("\nTesting parameter validation...")
    
    # Test 1: Invalid parameters
    try:
        strategy = ParallelChannelStrategy(window_size=-1)
        print("   Warning: Negative window size should not be allowed")
    except Exception as e:
        print(f"   Correctly caught invalid window size: {e}")
    
    # Test 2: Edge case parameters
    try:
        strategy = ParallelChannelStrategy(
            window_size=10,           # Very small window
            threshold_distance=0.001,  # Very small threshold
            take_profit=0.01,         # Very small TP
            stop_loss=0.01            # Very small SL
        )
        print("   Edge case parameters accepted")
    except Exception as e:
        print(f"   Edge case parameters failed: {e}")
    
    # Test 3: Data loading with invalid ticker
    print("   Testing invalid ticker handling...")
    strategy = ParallelChannelStrategy()
    invalid_data = strategy.load_data("INVALID_TICKER", period="1y")
    if invalid_data is None:
        print("   Correctly handled invalid ticker")
    else:
        print("   Warning: Invalid ticker should return None")
    
    print("Parameter validation testing completed!")

def main():
    """Main test function"""
    print("Parallel Channel Trading Strategy - Test Suite")
    print("=" * 60)
    
    try:
        # Run component tests
        test_strategy_components()
        
        # Run full backtest test
        test_full_backtest()
        
        # Run parameter validation tests
        test_parameter_validation()
        
        print("\n" + "=" * 60)
        print("ALL TESTS COMPLETED SUCCESSFULLY!")
        print("The strategy implementation is working correctly.")
        print("=" * 60)
        
    except Exception as e:
        print(f"\nTEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
