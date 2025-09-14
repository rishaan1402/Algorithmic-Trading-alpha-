#!/usr/bin/env python3
"""
Launcher script for the Parallel Channel Trading Strategy

Usage:
    python run_strategy.py --ticker AAPL --period 5y --interval 1d
    python run_strategy.py --ticker BTC-USD --period 3y --interval 1d --window 45
    python run_strategy.py --help
"""

import argparse
import sys
from datetime import datetime
from parallel_channel_strategy import ParallelChannelStrategy
from config import get_strategy_config, get_asset_config

def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description='Parallel Channel Trading Strategy Launcher',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Test AAPL with default parameters
  python run_strategy.py --ticker AAPL
  
  # Test Bitcoin with custom parameters
  python run_strategy.py --ticker BTC-USD --window 45 --threshold 0.015
  
  # Test with different timeframes
  python run_strategy.py --ticker AAPL --interval 1h --period 1y
        """
    )
    
    # Required arguments
    parser.add_argument('--ticker', '-t', required=True,
                       help='Ticker symbol (e.g., AAPL, BTC-USD)')
    
    # Optional arguments
    parser.add_argument('--period', '-p', default='5y',
                       help='Data period (default: 5y)')
    parser.add_argument('--interval', '-i', default='15m',
                       help='Data interval (default: 15m)')
    parser.add_argument('--window', '-w', type=int, default=None,
                       help='Window size (default: from config)')
    parser.add_argument('--threshold', type=float, default=None,
                       help='Threshold distance (default: from config)')
    parser.add_argument('--take-profit', type=float, default=None,
                       help='Take profit percentage (default: from config)')
    parser.add_argument('--stop-loss', type=float, default=None,
                       help='Stop loss percentage (default: from config)')
    parser.add_argument('--output', '-o', default=None,
                       help='Output filename for trades CSV')
    parser.add_argument('--no-plot', action='store_true',
                       help='Disable plotting')
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='Verbose output')
    
    return parser.parse_args()

def determine_asset_type(ticker):
    """Determine if ticker is crypto or stock"""
    crypto_suffixes = ['-USD', '-USDT', '-BTC', '-ETH']
    return 'crypto' if any(ticker.endswith(suffix) for suffix in crypto_suffixes) else 'stock'

def get_default_parameters(asset_type):
    """Get default parameters based on asset type"""
    config = get_strategy_config()
    asset_config = get_asset_config(asset_type)
    
    # Use asset-specific defaults if available
    if asset_type == 'crypto':
        config['window_size'] = min(config['window_size'], asset_config['max_window_size'])
        config['threshold_distance'] *= asset_config['volatility_adjustment']
    
    return config

def main():
    """Main launcher function"""
    args = parse_arguments()
    
    print("Parallel Channel Trading Strategy Launcher")
    print("=" * 50)
    
    # Determine asset type and get default parameters
    asset_type = determine_asset_type(args.ticker)
    default_params = get_default_parameters(asset_type)
    
    print(f"Asset: {args.ticker} ({asset_type})")
    print(f"Period: {args.period}")
    print(f"Interval: {args.interval}")
    
    # Override defaults with command line arguments
    strategy_params = default_params.copy()
    if args.window is not None:
        strategy_params['window_size'] = args.window
    if args.threshold is not None:
        strategy_params['threshold_distance'] = args.threshold
    if args.take_profit is not None:
        strategy_params['take_profit'] = args.take_profit
    if args.stop_loss is not None:
        strategy_params['stop_loss'] = args.stop_loss
    
    print(f"Window Size: {strategy_params['window_size']}")
    print(f"Threshold: {strategy_params['threshold_distance']:.3f}")
    print(f"Take Profit: {strategy_params['take_profit']:.1%}")
    print(f"Stop Loss: {strategy_params['stop_loss']:.1%}")
    print("-" * 50)
    
    try:
        # Initialize strategy
        strategy = ParallelChannelStrategy(**strategy_params)
        
        # Load data
        print(f"Loading data for {args.ticker}...")
        data = strategy.load_data(args.ticker, period=args.period, interval=args.interval)
        
        if data is None:
            print(f"Failed to load data for {args.ticker}")
            sys.exit(1)
        
        # Run backtest
        print("Running backtest...")
        results = strategy.backtest(data)
        
        # Display results
        strategy.print_results(results)
        
        # Generate output filename if not specified
        if args.output is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            args.output = f"{args.ticker}_{timestamp}_trades.csv"
        
        # Save trades
        strategy.save_trades_to_csv(args.output)
        
        # Create visualization
        if not args.no_plot:
            print("Creating visualization...")
            strategy.plot_results(data, results)
        else:
            print("Plotting disabled")
        
        print(f"\nStrategy execution completed successfully!")
        print(f"Trade log saved to: {args.output}")
        
    except KeyboardInterrupt:
        print("\nStrategy execution interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\nError during strategy execution: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
