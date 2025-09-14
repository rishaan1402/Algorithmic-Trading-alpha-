#!/usr/bin/env python3
"""
Example usage of the Parallel Channel Trading Strategy

This script demonstrates how to use the strategy with different assets,
parameters, and timeframes.
"""

from parallel_channel_strategy import ParallelChannelStrategy
import pandas as pd

def main():
    """Main example function"""
    print("Parallel Channel Trading Strategy - Example Usage")
    print("=" * 60)
    
    # Example 1: Default parameters on Apple stock
    print("\n1. Testing AAPL with default parameters (5 years daily)")
    strategy1 = ParallelChannelStrategy()
    aapl_data = strategy1.load_data("AAPL", period="5y", interval="1d")
    
    if aapl_data is not None:
        results1 = strategy1.backtest(aapl_data)
        strategy1.print_results(results1)
        strategy1.plot_results(aapl_data, results1)
        strategy1.save_trades_to_csv("aapl_default_trades.csv")
    
    # Example 2: Custom parameters on Bitcoin
    print("\n2. Testing BTC-USD with custom parameters (3 years daily)")
    strategy2 = ParallelChannelStrategy(
        window_size=45,           # Smaller window for more responsive channels
        threshold_distance=0.015, # 1.5% threshold for tighter entries
        take_profit=0.08,         # 8% take profit
        stop_loss=0.06            # 6% stop loss
    )
    
    btc_data = strategy2.load_data("BTC-USD", period="3y", interval="1d")
    
    if btc_data is not None:
        results2 = strategy2.backtest(btc_data)
        strategy2.print_results(results2)
        strategy2.plot_results(btc_data, results2)
        strategy2.save_trades_to_csv("btc_custom_trades.csv")
    
    # Example 3: Parameter optimization example
    print("\n3. Parameter optimization example (AAPL, 2 years)")
    if aapl_data is not None:
        # Use last 2 years of data for faster testing
        test_data = aapl_data.tail(500)  # Approximately 2 years
        
        best_return = -float('inf')
        best_params = {}
        
        # Test different parameter combinations
        for window in [30, 45, 60]:
            for threshold in [0.01, 0.02, 0.03]:
                for tp in [0.08, 0.10, 0.12]:
                    for sl in [0.06, 0.08, 0.10]:
                        print(f"Testing: Window={window}, Threshold={threshold}, TP={tp}, SL={sl}")
                        
                        strategy = ParallelChannelStrategy(
                            window_size=window,
                            threshold_distance=threshold,
                            take_profit=tp,
                            stop_loss=sl
                        )
                        
                        try:
                            results = strategy.backtest(test_data)
                            if results['total_return'] > best_return:
                                best_return = results['total_return']
                                best_params = {
                                    'window': window,
                                    'threshold': threshold,
                                    'take_profit': tp,
                                    'stop_loss': sl,
                                    'return': results['total_return'],
                                    'win_rate': results['win_rate']
                                }
                        except Exception as e:
                            print(f"Error with params {window}, {threshold}, {tp}, {sl}: {e}")
                            continue
        
        print(f"\nBest parameters found:")
        print(f"Window: {best_params['window']}")
        print(f"Threshold: {best_params['threshold']:.3f}")
        print(f"Take Profit: {best_params['take_profit']:.1%}")
        print(f"Stop Loss: {best_params['stop_loss']:.1%}")
        print(f"Return: {best_params['return']:.2%}")
        print(f"Win Rate: {best_params['win_rate']:.1%}")
    
    # Example 4: Multi-timeframe comparison
    print("\n4. Multi-timeframe comparison (AAPL, 1 year)")
    if aapl_data is not None:
        # Use last year of data
        yearly_data = aapl_data.tail(250)
        
        timeframes = ["1d", "1h", "15m"]
        timeframe_results = {}
        
        for tf in timeframes:
            print(f"\nTesting {tf} timeframe...")
            try:
                # For intraday timeframes, we need to load fresh data
                if tf != "1d":
                    tf_data = strategy1.load_data("AAPL", period="1y", interval=tf)
                    if tf_data is not None:
                        results = strategy1.backtest(tf_data)
                        timeframe_results[tf] = results
                        print(f"{tf}: Return = {results['total_return']:.2%}, Trades = {results['total_trades']}")
                else:
                    # Use daily data we already have
                    results = strategy1.backtest(yearly_data)
                    timeframe_results[tf] = results
                    print(f"{tf}: Return = {results['total_return']:.2%}, Trades = {results['total_trades']}")
            except Exception as e:
                print(f"Error with {tf} timeframe: {e}")
                continue
        
        # Compare results
        if timeframe_results:
            print(f"\nTimeframe Comparison Summary:")
            for tf, results in timeframe_results.items():
                print(f"{tf:>4}: Return = {results['total_return']:>7.2%}, "
                      f"Win Rate = {results['win_rate']:>6.1%}, "
                      f"Trades = {results['total_trades']:>3}")
    
    print("\n" + "=" * 60)
    print("Example usage completed!")
    print("Check the generated CSV files for detailed trade logs.")
    print("=" * 60)

if __name__ == "__main__":
    main()
