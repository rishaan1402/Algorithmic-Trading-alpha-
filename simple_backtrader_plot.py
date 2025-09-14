#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simple Backtrader Strategy with Plotting to Test Window Opening
"""

import backtrader as bt
import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta

class SimpleStrategy(bt.Strategy):
    """Simple strategy that just tracks price and plots"""
    
    params = (
        ('period', 20),
    )
    
    def __init__(self):
        self.sma = bt.indicators.SimpleMovingAverage(self.data, period=self.params.period)
        self.order = None
        
    def next(self):
        if not self.position:
            if self.data.close[0] > self.sma[0]:
                self.buy()
        else:
            if self.data.close[0] < self.sma[0]:
                self.sell()
    
    def stop(self):
        print(f'Strategy completed! Final Portfolio Value: ${self.broker.getvalue():,.2f}')

def run_simple_backtest():
    """Run a simple backtest with plotting"""
    
    # Download data
    print("📥 Downloading SPY data...")
    data = yf.download('SPY', start='2023-01-01', end='2024-01-01', interval='1d')
    
    if data.empty:
        print("❌ No data downloaded!")
        return None
    
    # Flatten multi-level columns if they exist
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = [col[0] for col in data.columns]
        print("Flattened multi-level columns")
    
    print(f"📊 Downloaded {len(data)} bars of data")
    print(f"Data columns: {data.columns.tolist()}")
    
    # Create Cerebro engine
    cerebro = bt.Cerebro()
    
    # Add data feed
    data_feed = bt.feeds.PandasData(
        dataname=data, 
        datetime=None, 
        open='Open', 
        high='High', 
        low='Low', 
        close='Close', 
        volume='Volume', 
        openinterest=-1
    )
    cerebro.adddata(data_feed, name='SPY')
    
    # Set initial cash
    initial_cash = 10000
    cerebro.broker.setcash(initial_cash)
    
    # Add strategy
    cerebro.addstrategy(SimpleStrategy)
    
    # Add observers for plotting
    cerebro.addobserver(bt.observers.BuySell)
    cerebro.addobserver(bt.observers.DrawDown)
    cerebro.addobserver(bt.observers.Trades)
    
    print(f"💰 Initial Portfolio Value: ${cerebro.broker.getvalue():,.2f}")
    print("🚀 Running strategy...")
    print("📊 Backtrader window will open to show charts...")
    
    # Run the strategy
    try:
        results = cerebro.run()
        print("✅ Strategy completed successfully!")
        
        # Plot the results
        print("📈 Generating interactive charts...")
        cerebro.plot(style='candlestick', barup='green', bardown='red', 
                    volume=True, numfigs=2, width=16, height=9)
        
        return results[0] if results else None
        
    except Exception as e:
        print(f"❌ Error during backtest: {e}")
        print("📈 Attempting to plot partial results...")
        
        try:
            cerebro.plot(style='candlestick', barup='green', bardown='red', 
                        volume=True, numfigs=2, width=16, height=9)
            print("✅ Plotting successful!")
        except Exception as plot_error:
            print(f"❌ Could not plot results: {plot_error}")
        
        return None

if __name__ == '__main__':
    print("🎯 Simple Backtrader Strategy with Plotting Test")
    print("=" * 50)
    
    try:
        results = run_simple_backtest()
        
        if results:
            print("\n✅ Simple strategy completed successfully!")
            print(f"Check the Backtrader window for interactive charts.")
        else:
            print("\n❌ Strategy failed, but plotting was attempted!")
            
    except Exception as e:
        print(f"\n❌ Backtest failed with error: {e}")
        print("However, plotting was attempted to show the Backtrader window.")
