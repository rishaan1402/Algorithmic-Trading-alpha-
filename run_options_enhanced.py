#!/usr/bin/env python3
"""
Options-Enhanced Multi-Timeframe Strategy Launcher

This script provides a command-line interface to run the Options-Enhanced
Multi-Timeframe Parallel Channel Trading Strategy with customizable parameters.
"""

import argparse
import sys
from options_enhanced_strategy import OptionsEnhancedStrategy
from datetime import datetime

def main():
    """Main launcher function"""
    
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Options-Enhanced Multi-Timeframe Strategy')
    parser.add_argument('--ticker', type=str, default='MSFT', help='Stock ticker symbol')
    parser.add_argument('--threshold', type=float, default=0.008, help='Channel proximity threshold (default: 0.8%)')
    parser.add_argument('--take-profit', type=float, default=0.12, help='Take profit percentage (default: 12%)')
    parser.add_argument('--stop-loss', type=float, default=0.06, help='Stop loss percentage (default: 6%)')
    parser.add_argument('--confirmations', type=int, default=2, help='Minimum timeframe confirmations (default: 2)')
    parser.add_argument('--options-strategy', type=str, default='aggressive', help='Options strategy type (default: aggressive)')
    parser.add_argument('--max-risk', type=float, default=0.15, help='Maximum risk per trade (default: 15%)')
    parser.add_argument('--output', type=str, help='Output filename for trades CSV')
    parser.add_argument('--no-plot', action='store_true', help='Disable plotting')
    parser.add_argument('--verbose', action='store_true', help='Enable verbose output')
    
    # Parse arguments
    args = parser.parse_args()
    
    # Validate arguments
    if args.threshold <= 0 or args.threshold > 0.1:
        print("Error: Threshold must be between 0 and 10%")
        sys.exit(1)
    
    if args.take_profit <= 0 or args.take_profit > 0.5:
        print("Error: Take profit must be between 0 and 50%")
        sys.exit(1)
    
    if args.stop_loss <= 0 or args.stop_loss > 0.2:
        print("Error: Stop loss must be between 0 and 20%")
        sys.exit(1)
    
    if args.confirmations < 1 or args.confirmations > 4:
        print("Error: Confirmations must be between 1 and 4")
        sys.exit(1)
    
    if args.max_risk <= 0 or args.max_risk > 0.2:
        print("Error: Max risk must be between 0 and 20%")
        sys.exit(1)
    
    # Display strategy configuration
    print("🚀 Options-Enhanced Multi-Timeframe Strategy Launcher")
    print("=" * 80)
    print(f"Asset: {args.ticker}")
    print(f"Timeframes: 1D, 4H, 1H, 15M")
    print(f"Channel Proximity Threshold: {args.threshold:.1%}")
    print(f"Take Profit: {args.take_profit:.1%}")
    print(f"Stop Loss: {args.stop_loss:.1%}")
    print(f"Minimum Confirmations: {args.confirmations}")
    print(f"Options Strategy: {args.options_strategy}")
    print(f"Maximum Risk per Trade: {args.max_risk:.1%}")
    print("-" * 80)
    
    try:
        # Initialize strategy
        print("Starting options-enhanced multi-timeframe backtest...")
        strategy = OptionsEnhancedStrategy(
            ticker=args.ticker,
            threshold=args.threshold,  # Channel proximity threshold
            take_profit=args.take_profit,         # Take profit percentage
            stop_loss=args.stop_loss,           # Stop loss percentage
            confirmations=args.confirmations,  # Minimum timeframe confirmations
            options_strategy=args.options_strategy,  # Options strategy type
            max_options_risk=args.max_risk     # Maximum risk per trade
        )
        
        # Load data
        strategy.load_multi_timeframe_data(args.ticker)
        
        # Run backtest
        results = strategy.backtest(args.ticker)
        
        # Print results
        strategy.print_options_results()
        
        # Save trades
        if args.output:
            filename = args.output
        else:
            if strategy.options_positions and len(strategy.options_positions) > 0:
                timestamp = strategy.options_positions[0]['entry_date'].strftime("%Y%m%d_%H%M%S")
            else:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{args.ticker}_options_enhanced_{timestamp}_trades.csv"
        
        strategy.save_options_trades_to_csv(filename)
        
        # Plot results (unless disabled)
        if not args.no_plot:
            print("\nGenerating performance charts...")
            strategy.plot_options_results()
            
            print("\nGenerating comprehensive trade analysis...")
            strategy.plot_trade_analysis(results)
        
        # Display summary
        print("\n" + "="*80)
        print("OPTIONS-ENHANCED STRATEGY EXECUTION COMPLETED SUCCESSFULLY!")
        print("="*80)
        print(f"Trade log saved to: {filename}")
        
        # Display key performance metrics
        print(f"\n🎯 Key Performance Metrics:")
        print(f"  Options Win Rate: {results['options_win_rate']:.2%}")
        print(f"  Total Options P&L: ${results['total_options_pnl']:,.2f}")
        print(f"  Portfolio Return: {results['portfolio_return']:.2%}")
        print(f"  Capital Efficiency: {results['capital_efficiency_ratio']:.2f}x")
        print(f"  Maximum Drawdown: {results['max_options_drawdown']:.2%}")
        
        # Strategy enhancements summary
        print(f"\n🚀 Strategy Enhancements:")
        print(f"✓ Multi-timeframe analysis (1D, 4H, 1H, 15M)")
        print(f"✓ Options-based trading (10-50x capital efficiency)")
        print(f"✓ Enhanced profit targets ({args.take_profit:.1%})")
        print(f"✓ Advanced risk management ({args.stop_loss:.1%} stop loss)")
        print(f"✓ Signal confirmation ({args.confirmations}+ timeframes)")
        print(f"✓ Extended data analysis (2 years daily, 6 months 4H, 3 months 1H, 1 month 15M)")
        
        print("\n✅ Options-enhanced strategy execution completed successfully!")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Strategy execution interrupted by user")
        sys.exit(1)
        
    except Exception as e:
        print(f"\n❌ Error during strategy execution: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
