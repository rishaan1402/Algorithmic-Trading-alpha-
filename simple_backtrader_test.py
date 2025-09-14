#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simple test script for Backtrader strategy debugging
"""

import backtrader as bt
import pandas as pd
import numpy as np
import yfinance as yf

class SimpleTestStrategy(bt.Strategy):
    """Simple test strategy to debug the issue"""
    
    def __init__(self):
        super().__init__()
        self.log(f'Strategy initialized with capital: ${self.broker.getvalue():,.2f}')
    
    def log(self, txt, dt=None):
        """Logging function"""
        dt = dt or self.datas[0].datetime.date(0)
        print(f'{dt.isoformat()}: {txt}')
    
    def next(self):
        """Main strategy logic executed on each bar"""
        current_price = self.data.close[0]
        current_time = self.data.datetime.date(0)
        
        self.log(f"Current price: ${current_price:.2f}")
        
        # Only trade on every 10th bar to reduce noise
        if len(self) % 10 == 0:
            self.log(f"Trading bar {len(self)}")
            
            # Simple buy/sell logic for testing
            if not self.position:
                self.log("BUY ORDER SENT")
                self.buy()
            else:
                self.log("SELL ORDER SENT")
                self.sell()
    
    def stop(self):
        """Called at the end of the strategy"""
        self.log(f'Strategy completed!')
        self.log(f'Final Portfolio Value: ${self.broker.getvalue():,.2f}')
        self.log(f'Total Return: {((self.broker.getvalue() - 10000) / 10000 * 100):.2f}%')


def run_simple_test():
    """Run a simple test to verify Backtrader works"""
    
    # Create a cerebro entity
    cerebro = bt.Cerebro()
    
    # Add strategy
    cerebro.addstrategy(SimpleTestStrategy)
    
    # Download data
    print("Downloading data for SPY...")
    data = yf.download('SPY', start='2023-01-01', end='2023-02-01', interval='1d')
    
    if data.empty:
        print("No data downloaded")
        return None
    
    print(f"Downloaded {len(data)} bars of data")
    
    # Flatten multi-level columns if they exist
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = [col[0] for col in data.columns]
        print("Flattened multi-level columns")
    
    # Print data info for debugging
    print(f"Data columns: {data.columns.tolist()}")
    print(f"Data shape: {data.shape}")
    print(f"Data head:\n{data.head()}")
    
    # Create data feed
    data_feed = bt.feeds.PandasData(
        dataname=data,
        datetime=None,  # Use index as datetime
        open='Open',    # Column name for open
        high='High',    # Column name for high
        low='Low',      # Column name for low
        close='Close',  # Column name for close
        volume='Volume', # Column name for volume
        openinterest=-1 # Column index for open interest (-1 means not available)
    )
    
    # Add data feed
    cerebro.adddata(data_feed)
    
    # Set initial cash
    cerebro.broker.setcash(10000)
    
    # Set commission
    cerebro.broker.setcommission(commission=0.001)
    
    # Print initial portfolio value
    print(f'Initial Portfolio Value: ${cerebro.broker.getvalue():,.2f}')
    
    # Run the strategy
    print('Running simple test strategy...')
    results = cerebro.run()
    
    # Print final portfolio value
    print(f'Final Portfolio Value: ${cerebro.broker.getvalue():,.2f}')
    
    return results


if __name__ == '__main__':
    print("🧪 Simple Backtrader Test")
    print("=" * 30)
    
    try:
        results = run_simple_test()
        if results:
            print("\n✅ Simple test completed successfully!")
        else:
            print("\n❌ Simple test failed!")
    except Exception as e:
        print(f"\n❌ Error in simple test: {e}")
        import traceback
        traceback.print_exc()
