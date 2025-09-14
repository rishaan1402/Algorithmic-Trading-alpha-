#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simple launcher for the Backtrader Parallel Channel Strategy
"""

import argparse
from backtrader_parallel_channel_strategy import run_backtest

def main():
    """Main function to run the strategy with command line arguments"""
    
    parser = argparse.ArgumentParser(description='Parallel Channel Strategy Backtest')
    
    parser.add_argument('--symbol', type=str, default='SPY', 
                       help='Ticker symbol (default: SPY)')
    parser.add_argument('--start-date', type=str, default='2022-01-01',
                       help='Start date YYYY-MM-DD (default: 2022-01-01)')
    parser.add_argument('--end-date', type=str, default='2024-01-01',
                       help='End date YYYY-MM-DD (default: 2024-01-01)')
    parser.add_argument('--initial-cash', type=float, default=10000,
                       help='Initial capital (default: 10000)')
    parser.add_argument('--commission', type=float, default=0.001,
                       help='Commission rate (default: 0.001 = 0.1%)')
    parser.add_argument('--threshold', type=float, default=0.02,
                       help='Channel proximity threshold (default: 0.02 = 2%)')
    parser.add_argument('--take-profit', type=float, default=0.10,
                       help='Take profit percentage (default: 0.10 = 10%)')
    parser.add_argument('--stop-loss', type=float, default=0.08,
                       help='Stop loss percentage (default: 0.08 = 8%)')
    parser.add_argument('--confirmations', type=int, default=2,
                       help='Minimum timeframe confirmations (default: 2)')
    
    args = parser.parse_args()
    
    print("🚀 Parallel Channel Strategy Backtest")
    print("=" * 50)
    print(f"Symbol: {args.symbol}")
    print(f"Period: {args.start_date} to {args.end_date}")
    print(f"Initial Capital: ${args.initial_cash:,.2f}")
    print(f"Commission: {args.commission:.3f} ({args.commission*100:.1f}%)")
    print(f"Threshold: {args.threshold:.3f} ({args.threshold*100:.1f}%)")
    print(f"Take Profit: {args.take_profit:.3f} ({args.take_profit*100:.1f}%)")
    print(f"Stop Loss: {args.stop_loss:.3f} ({args.stop_loss*100:.1f}%)")
    print(f"Confirmations: {args.confirmations}")
    print("=" * 50)
    
    try:
        # Run the backtest
        results = run_backtest(
            symbol=args.symbol,
            start_date=args.start_date,
            end_date=args.end_date,
            initial_cash=args.initial_cash,
            commission=args.commission
        )
        
        if results:
            print("\n✅ Backtest completed successfully!")
            print("📊 Check the generated plot for visual analysis.")
        else:
            print("\n❌ Backtest failed!")
            
    except Exception as e:
        print(f"\n❌ Error running backtest: {e}")
        print("Please check your parameters and try again.")

if __name__ == '__main__':
    main()
