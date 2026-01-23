#!/usr/bin/env python3
"""
Multi-Timeframe Parallel Channel Strategy Launcher

Usage:
    python run_multi_timeframe.py --ticker AAPL
    python run_multi_timeframe.py --ticker BTC-USD --confirmations 3
    python run_multi_timeframe.py --ticker AAPL --threshold 0.015 --take-profit 0.12 --stop-loss 0.06
"""

import argparse
import sys
from datetime import datetime
from multi_timeframe_strategy import MultiTimeframeStrategy

def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description='Multi-Timeframe Parallel Channel Trading Strategy Launcher',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Test AAPL with default parameters (10% TP, 8% SL, 2 confirmations)
  python run_multi_timeframe.py --ticker AAPL
  
  # Test Bitcoin with higher confirmation requirement
  python run_multi_timeframe.py --ticker BTC-USD --confirmations 3
  
  # Test with custom risk parameters
  python run_multi_timeframe.py --ticker AAPL --threshold 0.015 --take-profit 0.12 --stop-loss 0.06
  
  # Test with higher profit target and stop loss
  python run_multi_timeframe.py --ticker AAPL --take-profit 0.15 --stop-loss 0.10
        """
    )
    
    # Required arguments
    parser.add_argument('--ticker', '-t', required=True,
                       help='Ticker symbol (e.g., AAPL, BTC-USD)')
    
    # Optional arguments
    parser.add_argument('--threshold', type=float, default=0.02,
                       help='Threshold distance from channel boundary (default: 0.02 = 2%)')
    parser.add_argument('--take-profit', type=float, default=0.10,
                       help='Take profit percentage (default: 0.10 = 10%)')
    parser.add_argument('--stop-loss', type=float, default=0.08,
                       help='Stop loss percentage (default: 0.08 = 8%)')
    parser.add_argument('--confirmations', type=int, default=2,
                       help='Minimum timeframe confirmations required (default: 2)')
    parser.add_argument('--capital', type=float, default=10000.0,
                       help='Starting capital for the backtest (default: 10,000)')
    parser.add_argument('--output', '-o', default=None,
                       help='Output filename for trades CSV')
    parser.add_argument('--no-plot', action='store_true',
                       help='Disable plotting')
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='Verbose output')
    
    return parser.parse_args()

def main():
    """Main launcher function"""
    args = parse_arguments()
    
    print("Multi-Timeframe Parallel Channel Trading Strategy Launcher")
    print("=" * 70)
    
    print(f"Asset: {args.ticker}")
    print(f"Timeframes: 1D, 4H, 1H, 15M")
    print(f"Threshold Distance: {args.threshold:.1%}")
    print(f"Take Profit: {args.take_profit:.1%}")
    print(f"Stop Loss: {args.stop_loss:.1%}")
    print(f"Minimum Confirmations: {args.confirmations}")
    print("-" * 70)
    
    try:
        # Initialize multi-timeframe strategy
        strategy = MultiTimeframeStrategy(
            threshold_distance=args.threshold,
            take_profit=args.take_profit,
            stop_loss=args.stop_loss,
            min_timeframe_confirmations=args.confirmations,
            initial_capital=args.capital
        )
        
        # Run multi-timeframe backtest
        print(f"Starting multi-timeframe backtest for {args.ticker}...")
        results = strategy.backtest(args.ticker)
        
        if results is None:
            print(f"Backtest failed for {args.ticker}")
            sys.exit(1)
        
        # Display results
        strategy.print_multi_timeframe_results(results)
        
        # Generate output filename if not specified
        if args.output is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            args.output = f"{args.ticker}_multi_timeframe_{timestamp}_trades.csv"
        
        # Save trades with timeframe information
        strategy.save_trades_to_csv(args.output)
        
        # Create comprehensive visualization
        if not args.no_plot:
            print("Creating multi-timeframe visualization...")
            strategy.plot_multi_timeframe_results(results)
        else:
            print("Plotting disabled")
        
        print(f"\nMulti-timeframe strategy execution completed successfully!")
        print(f"Trade log saved to: {args.output}")
        
        # Summary of key improvements
        print(f"\nStrategy Enhancements:")
        print(f"✓ Multi-timeframe analysis (1D, 4H, 2H, 15M)")
        print(f"✓ Higher profit targets ({args.take_profit:.1%})")
        print(f"✓ Risk management ({args.stop_loss:.1%} stop loss)")
        print(f"✓ Signal confirmation ({args.confirmations}+ timeframes)")
        print(f"✓ Extended data analysis (2 years daily, 6 months 4H, 3 months 1H, 1 month 15M)")
        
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
