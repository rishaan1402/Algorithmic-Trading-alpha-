#!/usr/bin/env python3
"""
ULTRA-AGGRESSIVE Options Strategy Launcher

Launch the most aggressive version of the parallel channel strategy with:
- Maximum trading frequency
- Ultra-low signal thresholds
- High leverage and risk tolerance
- Micro-timeframe analysis
"""

import argparse
import sys
from aggressive_options_strategy import AggressiveOptionsStrategy
from datetime import datetime

def main():
    """Launch the ULTRA-AGGRESSIVE strategy"""
    
    print("🚀 ULTRA-AGGRESSIVE OPTIONS STRATEGY LAUNCHER")
    print("="*80)
    print("⚠️  WARNING: This strategy uses MAXIMUM AGGRESSION")
    print("   - Up to 15% risk per trade (vs 2% normal)")
    print("   - 0.5% signal threshold (vs 2% normal)")
    print("   - 8 concurrent positions (vs 3 normal)")
    print("   - Micro-timeframes (5M, 15M, 1H, 4H)")
    print("   - Quick profits (6% TP) and tight stops (4% SL)")
    print("="*80)
    
    # Parse command line arguments with aggressive defaults
    parser = argparse.ArgumentParser(description='ULTRA-AGGRESSIVE Options Strategy')
    parser.add_argument('--ticker', type=str, default='TSLA', 
                       help='Stock ticker (default: TSLA - high volatility)')
    parser.add_argument('--threshold', type=float, default=0.005, 
                       help='ULTRA-LOW channel threshold (default: 0.5%)')
    parser.add_argument('--take-profit', type=float, default=0.06, 
                       help='QUICK take profit (default: 6%)')
    parser.add_argument('--stop-loss', type=float, default=0.04, 
                       help='TIGHT stop loss (default: 4%)')
    parser.add_argument('--confirmations', type=int, default=1, 
                       help='SINGLE confirmation required (default: 1)')
    parser.add_argument('--max-risk', type=float, default=0.15, 
                       help='HIGH risk per trade (default: 15%)')
    parser.add_argument('--capital', type=float, default=10000.0,
                       help='Starting capital (default: 10,000)')
    parser.add_argument('--output', type=str, 
                       help='Output filename for trades CSV')
    parser.add_argument('--no-plot', action='store_true', 
                       help='Disable plotting')
    parser.add_argument('--verbose', action='store_true', 
                       help='Enable verbose output')
    
    # Parse arguments
    args = parser.parse_args()
    
    # Aggressive parameter validation (allow higher risk)
    if args.threshold <= 0 or args.threshold > 0.02:
        print("❌ Error: Aggressive threshold must be between 0 and 2%")
        sys.exit(1)
    
    if args.take_profit <= 0 or args.take_profit > 0.20:
        print("❌ Error: Take profit must be between 0 and 20%")
        sys.exit(1)
    
    if args.stop_loss <= 0 or args.stop_loss > 0.15:
        print("❌ Error: Stop loss must be between 0 and 15%")
        sys.exit(1)
    
    if args.confirmations < 1 or args.confirmations > 2:
        print("❌ Error: Confirmations must be 1 or 2 for aggressive trading")
        sys.exit(1)
    
    if args.max_risk <= 0 or args.max_risk > 0.20:
        print("❌ Error: Max risk must be between 0 and 20% for aggressive trading")
        sys.exit(1)
    
    # Display aggressive strategy configuration
    print(f"\n📊 ULTRA-AGGRESSIVE Strategy Configuration:")
    print(f"   Asset: {args.ticker} (High Volatility Recommended)")
    print(f"   Timeframes: 5M, 15M, 1H, 4H (Micro-scalping)")
    print(f"   Channel Threshold: {args.threshold:.2%} (ULTRA-SENSITIVE)")
    print(f"   Take Profit: {args.take_profit:.1%} (QUICK EXITS)")
    print(f"   Stop Loss: {args.stop_loss:.1%} (TIGHT CONTROL)")
    print(f"   Confirmations: {args.confirmations} (FAST EXECUTION)")
    print(f"   Max Risk per Trade: {args.max_risk:.1%} (HIGH LEVERAGE)")
    print(f"   Starting Capital: {args.capital:,.0f}")
    print(f"   Max Concurrent Positions: 8 (MAXIMUM ACTIVITY)")
    print("-" * 80)
    
    # Risk warning
    print("⚠️  RISK WARNING:")
    print("   This strategy is designed for MAXIMUM AGGRESSION")
    print("   - Higher potential returns but also higher risk")
    print("   - Requires constant monitoring")
    print("   - Best suited for experienced traders")
    print("   - Use only with risk capital you can afford to lose")
    print("-" * 80)
    
    try:
        # Initialize ULTRA-AGGRESSIVE strategy
        print("\n🚀 Initializing ULTRA-AGGRESSIVE strategy...")
        strategy = AggressiveOptionsStrategy(
            ticker=args.ticker,
            threshold=args.threshold,
            take_profit=args.take_profit,
            stop_loss=args.stop_loss,
            confirmations=args.confirmations,
            options_strategy='ultra_aggressive',
            max_options_risk=args.max_risk,
            initial_capital=args.capital
        )
        
        # Load multi-timeframe data
        print("\n📊 Loading aggressive multi-timeframe data...")
        strategy.load_multi_timeframe_data(args.ticker)
        
        # Run aggressive backtest
        print("\n⚡ Executing ULTRA-AGGRESSIVE backtest...")
        results = strategy.backtest(args.ticker)
        
        # Print detailed results
        print("\n📈 AGGRESSIVE STRATEGY RESULTS:")
        strategy.print_options_results()
        
        # Save trades to CSV
        if args.output:
            filename = args.output
        else:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{args.ticker}_aggressive_options_{timestamp}_trades.csv"
        
        strategy.save_options_trades_to_csv(filename)
        
        # Display final summary
        print("\n" + "="*80)
        print("🚀 ULTRA-AGGRESSIVE STRATEGY EXECUTION COMPLETED!")
        print("="*80)
        print(f"Trade log saved to: {filename}")
        
        # Key performance highlights
        if results:
            print(f"\n🎯 AGGRESSIVE Performance Highlights:")
            print(f"  🔥 Win Rate: {results.get('options_win_rate', 0):.1%}")
            print(f"  💰 Total P&L: ${results.get('total_options_pnl', 0):,.2f}")
            print(f"  📊 Total Trades: {results.get('total_options_trades', 0)}")
            print(f"  ⚡ Portfolio Return: {results.get('portfolio_return', 0):.1%}")
            print(f"  🎢 Max Drawdown: {results.get('max_options_drawdown', 0):.1%}")
            print(f"  🚀 Capital Efficiency: {results.get('capital_efficiency_ratio', 0):.1f}x")
        
        # Strategy advantages summary
        print(f"\n🚀 ULTRA-AGGRESSIVE Advantages:")
        print(f"✓ Maximum trading frequency (5M to 4H timeframes)")
        print(f"✓ Ultra-sensitive signals ({args.threshold:.2%} threshold)")
        print(f"✓ Quick profit capture ({args.take_profit:.1%} targets)")
        print(f"✓ Tight risk control ({args.stop_loss:.1%} stops)")
        print(f"✓ High leverage utilization ({args.max_risk:.1%} per trade)")
        print(f"✓ Multiple concurrent positions (up to 8)")
        print(f"✓ Advanced technical indicators (RSI, MACD, Bollinger, CCI, ATR)")
        print(f"✓ Volatility-based position sizing")
        print(f"✓ Breakout momentum capture")
        
        print(f"\n✅ ULTRA-AGGRESSIVE strategy completed successfully!")
        print(f"📊 Check {filename} for detailed trade analysis")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Strategy execution interrupted by user")
        sys.exit(1)
        
    except Exception as e:
        print(f"\n❌ Error during AGGRESSIVE strategy execution: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()

