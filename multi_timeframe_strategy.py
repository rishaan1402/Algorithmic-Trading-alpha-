#!/usr/bin/env python3
"""
Multi-Timeframe Parallel Channel Trading Strategy

This enhanced strategy analyzes multiple timeframes simultaneously:
- 1 Day (1D) - Long-term trend
- 4 Hour (4H) - Medium-term trend  
- 2 Hour (2H) - Short-term trend
- 15 Minute (15M) - Intraday precision

Trades are executed only when multiple timeframes align, improving accuracy.
"""

import pandas as pd
import numpy as np
import yfinance as yf
from sklearn.linear_model import LinearRegression
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class MultiTimeframeStrategy:
    """
    Multi-Timeframe Parallel Channel Trading Strategy
    
    Analyzes 1D, 4H, 2H, and 15M timeframes simultaneously to identify
    high-probability trade setups with aligned channel signals.
    """
    
    def __init__(self, 
                 threshold_distance=0.02,
                 take_profit=0.10,      # 10% profit target
                 stop_loss=0.08,        # 8% stop loss
                 min_timeframe_confirmations=2,  # Minimum timeframes that must align
                 capital_allocation=1.0,
                 initial_capital=10000.0):
        """
        Initialize multi-timeframe strategy parameters
        
        Args:
            threshold_distance (float): Distance from channel boundary to trigger entry (default: 0.02 = 2%)
            take_profit (float): Take profit percentage (default: 0.10 = 10%)
            stop_loss (float): Stop loss percentage (default: 0.08 = 8%)
            min_timeframe_confirmations (int): Minimum timeframes that must align for trade (default: 2)
            capital_allocation (float): Capital allocation per trade (default: 1.0 = 100%)
            initial_capital (float): Starting capital for the backtest
        """
        self.threshold_distance = threshold_distance
        self.take_profit = take_profit
        self.stop_loss = stop_loss
        self.min_timeframe_confirmations = min_timeframe_confirmations
        self.capital_allocation = capital_allocation
        self.initial_capital = initial_capital
        
        # Strategy state
        self.trades = []
        self.current_position = None
        self.entry_price = None
        self.entry_date = None
        self.position_type = None  # 'long' or 'short'
        
        # Multi-timeframe data storage
        self.timeframe_data = {}
        self.timeframe_channels = {}
        
        # Timeframe configurations (using Yahoo Finance supported intervals)
        self.timeframes = {
            '1D': {'period': '2y', 'interval': '1d', 'window': 60},
            '4H': {'period': '6mo', 'interval': '4h', 'window': 45},
            '1H': {'period': '3mo', 'interval': '1h', 'window': 40},
            '15M': {'period': '1mo', 'interval': '15m', 'window': 30}
        }
    
    def load_multi_timeframe_data(self, ticker):
        """
        Load data for all timeframes
        
        Args:
            ticker (str): Ticker symbol (e.g., "AAPL", "BTC-USD")
            
        Returns:
            bool: True if all timeframes loaded successfully
        """
        print(f"Loading multi-timeframe data for {ticker}...")
        
        for tf_name, tf_config in self.timeframes.items():
            print(f"  Loading {tf_name} data...")
            
            try:
                ticker_obj = yf.Ticker(ticker)
                data = ticker_obj.history(period=tf_config['period'], 
                                        interval=tf_config['interval'])
                
                if data.empty:
                    print(f"    Warning: No {tf_name} data found")
                    continue
                
                # Ensure datetime index
                if not isinstance(data.index, pd.DatetimeIndex):
                    data.index = pd.to_datetime(data.index)
                
                # Calculate additional metrics
                data['Returns'] = data['Close'].pct_change()
                data['High_Low_Range'] = data['High'] - data['Low']
                
                self.timeframe_data[tf_name] = data
                print(f"    Loaded {len(data)} {tf_name} data points from {data.index[0].date()} to {data.index[-1].date()}")
                
            except Exception as e:
                print(f"    Error loading {tf_name} data: {e}")
                continue
        
        # Check if we have at least 2 timeframes
        if len(self.timeframe_data) < 2:
            print("Error: Need at least 2 timeframes to proceed")
            return False
        
        print(f"Successfully loaded {len(self.timeframe_data)} timeframes")
        return True
    
    def find_local_extrema(self, data, window=10):
        """
        Find local highs and lows within a rolling window
        
        Args:
            data (pd.DataFrame): OHLCV data
            window (int): Window size for local extrema detection
            
        Returns:
            tuple: (highs_df, lows_df) with datetime index and price values
        """
        highs = []
        lows = []
        
        for i in range(window, len(data) - window):
            # Check if current point is a local high
            if all(data['High'].iloc[i] >= data['High'].iloc[i-window:i]) and \
               all(data['High'].iloc[i] >= data['High'].iloc[i+1:i+window+1]):
                highs.append({
                    'date': data.index[i],
                    'price': data['High'].iloc[i]
                })
            
            # Check if current point is a local low
            if all(data['Low'].iloc[i] <= data['Low'].iloc[i-window:i]) and \
               all(data['Low'].iloc[i] <= data['Low'].iloc[i+1:i+window+1]):
                lows.append({
                    'date': data.index[i],
                    'price': data['Low'].iloc[i]
                })
        
        highs_df = pd.DataFrame(highs)
        lows_df = pd.DataFrame(lows)
        
        if not highs_df.empty:
            highs_df.set_index('date', inplace=True)
        if not lows_df.empty:
            lows_df.set_index('date', inplace=True)
            
        return highs_df, lows_df
    
    def fit_timeframe_channels(self, tf_name, data):
        """
        Fit parallel channels for a specific timeframe
        
        Args:
            tf_name (str): Timeframe name (e.g., '1D', '4H')
            data (pd.DataFrame): OHLCV data for this timeframe
            
        Returns:
            tuple: (upper_slope, upper_intercept, lower_slope, lower_intercept) or None
        """
        # Find all significant extrema across the entire dataset
        window = self.timeframes[tf_name]['window']
        highs, lows = self.find_local_extrema(data, window=window//4)
        
        if len(highs) < 3 or len(lows) < 3:
            return None
        
        # Convert dates to numeric for regression
        start_date = data.index[0]
        
        # Use unified time units (hours) for all timeframes
        time_units = (highs.index - start_date).total_seconds() / 3600
        time_units = time_units.values.reshape(-1, 1)
        low_time_units = (lows.index - start_date).total_seconds() / 3600
        low_time_units = low_time_units.values.reshape(-1, 1)
        
        high_prices = highs['price'].values
        low_prices = lows['price'].values
        
        # Fit regression for upper channel (resistance)
        upper_reg = LinearRegression()
        upper_reg.fit(time_units, high_prices)
        
        # Fit regression for lower channel (support)
        lower_reg = LinearRegression()
        lower_reg.fit(low_time_units, low_prices)
        
        # Ensure channels are parallel by using the same slope
        avg_slope = (upper_reg.coef_[0] + lower_reg.coef_[0]) / 2
        
        # Recalculate intercepts to maintain parallel relationship
        upper_intercept = np.mean(high_prices - avg_slope * time_units.flatten())
        lower_intercept = np.mean(low_prices - avg_slope * low_time_units.flatten())
        
        return (avg_slope, upper_intercept, avg_slope, lower_intercept)
    
    def calculate_all_timeframe_channels(self):
        """
        Calculate parallel channels for all timeframes
        """
        print("Calculating parallel channels for all timeframes...")
        
        for tf_name, data in self.timeframe_data.items():
            print(f"  Calculating {tf_name} channels...")
            
            channels = self.fit_timeframe_channels(tf_name, data)
            if channels is not None:
                self.timeframe_channels[tf_name] = channels
                print(f"    {tf_name} channels calculated successfully")
            else:
                print(f"    Warning: Could not calculate {tf_name} channels")
        
        if len(self.timeframe_channels) < 2:
            print("Error: Need at least 2 timeframes with valid channels")
            return False
        
        print(f"Successfully calculated channels for {len(self.timeframe_channels)} timeframes")
        return True
    
    def get_timeframe_channel_levels(self, tf_name, current_date):
        """
        Get channel levels for a specific timeframe at a given date
        
        Args:
            tf_name (str): Timeframe name
            current_date (datetime): Current date/time
            
        Returns:
            tuple: (upper_level, lower_level) or None
        """
        if tf_name not in self.timeframe_channels:
            return None
        
        data = self.timeframe_data[tf_name]
        channels = self.timeframe_channels[tf_name]
        
        # Find the closest data point to current_date
        if current_date in data.index:
            current_idx = data.index.get_loc(current_date)
        else:
            # Find closest index
            time_diff = abs(data.index - current_date)
            current_idx = time_diff.argmin()
        
        upper_slope, upper_intercept, lower_slope, lower_intercept = channels
        
        # Calculate time since start using unified approach
        start_date = data.index[0]
        
        # Convert all timeframes to hours for consistent calculation
        if tf_name == '1D':
            # For daily data, convert days to hours
            time_since_start = (data.index[current_idx] - start_date).total_seconds() / 3600
        else:
            # For intraday data, already in hours
            time_since_start = (data.index[current_idx] - start_date).total_seconds() / 3600
        
        # Project channels to current position
        upper_level = upper_slope * time_since_start + upper_intercept
        lower_level = lower_slope * time_since_start + lower_intercept
        
        return upper_level, lower_level
    
    def check_multi_timeframe_entry_conditions(self, current_price, current_date):
        """
        Check entry conditions across all timeframes
        
        Args:
            current_price (float): Current price
            current_date (datetime): Current date/time
            
        Returns:
            dict: Entry signals for each timeframe and overall signal
        """
        timeframe_signals = {}
        long_signals = 0
        short_signals = 0
        
        for tf_name in self.timeframe_channels.keys():
            channel_levels = self.get_timeframe_channel_levels(tf_name, current_date)
            
            if channel_levels is not None:
                upper_level, lower_level = channel_levels
                
                # Calculate distance to channel boundaries (can be positive or negative)
                distance_to_upper = abs(current_price - upper_level) / upper_level
                distance_to_lower = abs(current_price - lower_level) / lower_level
                
                # Check if price is near either channel boundary (inside or outside)
                if distance_to_lower <= self.threshold_distance:
                    # Price is near lower channel - LONG signal
                    timeframe_signals[tf_name] = 'long'
                    long_signals += 1
                elif distance_to_upper <= self.threshold_distance:
                    # Price is near upper channel - SHORT signal
                    timeframe_signals[tf_name] = 'short'
                    short_signals += 1
                else:
                    timeframe_signals[tf_name] = None
            else:
                timeframe_signals[tf_name] = None
        
        # Determine overall signal based on timeframe confirmations
        overall_signal = None
        if long_signals >= self.min_timeframe_confirmations:
            overall_signal = 'long'
        elif short_signals >= self.min_timeframe_confirmations:
            overall_signal = 'short'
        
        return {
            'timeframe_signals': timeframe_signals,
            'long_signals': long_signals,
            'short_signals': short_signals,
            'overall_signal': overall_signal
        }
    
    def check_exit_conditions(self, current_price, current_date):
        """
        Check if exit conditions are met for current position
        
        Args:
            current_price (float): Current price
            current_date (datetime): Current date
            
        Returns:
            bool: True if position should be exited
        """
        if self.current_position is None:
            return False
        
        if self.position_type == 'long':
            # Check take profit
            if current_price >= self.entry_price * (1 + self.take_profit):
                return True
            # Check stop loss
            if current_price <= self.entry_price * (1 - self.stop_loss):
                return True
                
        elif self.position_type == 'short':
            # Check take profit
            if current_price <= self.entry_price * (1 - self.take_profit):
                return True
            # Check stop loss
            if current_price >= self.entry_price * (1 + self.stop_loss):
                return True
        
        return False
    
    def execute_trade(self, action, price, date, position_type, timeframe_signals=None):
        """
        Execute a trade (entry or exit)
        
        Args:
            action (str): 'entry' or 'exit'
            price (float): Trade price
            date (datetime): Trade date
            position_type (str): 'long' or 'short' (for entry)
            timeframe_signals (dict): Signals from each timeframe (for entry)
        """
        if action == 'entry':
            self.current_position = True
            self.entry_price = price
            self.entry_date = date
            self.position_type = position_type
            
        elif action == 'exit':
            # Calculate PnL
            if self.position_type == 'long':
                pnl = (price - self.entry_price) / self.entry_price
            else:  # short
                pnl = (self.entry_price - price) / self.entry_price
            
            # Record trade with timeframe information
            trade = {
                'entry_date': self.entry_date,
                'exit_date': date,
                'entry_price': self.entry_price,
                'exit_price': price,
                'position_type': self.position_type,
                'pnl': pnl,
                'pnl_pct': pnl * 100,
                'outcome': 'win' if pnl > 0 else 'loss',
                'timeframe_signals': timeframe_signals
            }
            
            self.trades.append(trade)
            
            # Reset position
            self.current_position = None
            self.entry_price = None
            self.entry_date = None
            self.position_type = None
    
    def backtest(self, ticker):
        """
        Run multi-timeframe backtest
        
        Args:
            ticker (str): Ticker symbol
            
        Returns:
            dict: Backtest results and metrics
        """
        print(f"Starting multi-timeframe backtest for {ticker}...")
        
        # Load data for all timeframes
        if not self.load_multi_timeframe_data(ticker):
            return None
        
        # Calculate channels for all timeframes
        if not self.calculate_all_timeframe_channels():
            return None
        
        # Reset strategy state
        self.trades = []
        self.current_position = None
        self.entry_price = None
        self.entry_date = None
        self.position_type = None
        
        # Use the highest frequency timeframe (15M) for the main backtest loop
        main_data = self.timeframe_data['15M']
        
        # Track portfolio value
        portfolio_values = []
        portfolio_dates = []
        initial_capital = self.initial_capital
        current_capital = initial_capital
        
        print(f"Running backtest on {len(main_data)} 15-minute data points...")
        
        # Show initial channel status
        if len(main_data) > 0:
            initial_price = main_data['Close'].iloc[0]
            initial_date = main_data.index[0]
            print(f"\nInitial Channel Status (Price: ${initial_price:.2f}):")
            initial_status = self.get_channel_status(initial_price, initial_date)
            for tf_name, status in initial_status.items():
                if status:
                    print(f"  {tf_name}: {status['position']} | "
                          f"Upper: ${status['upper_level']:.2f} | "
                          f"Lower: ${status['lower_level']:.2f} | "
                          f"Nearest: {status['nearest_boundary']} ({status['distance_to_nearest']:.2%})")
        
        for i in range(len(main_data)):
            current_price = main_data['Close'].iloc[i]
            current_date = main_data.index[i]
            
            # Check exit conditions first if we have a position
            if self.current_position:
                if self.check_exit_conditions(current_price, current_date):
                    self.execute_trade('exit', current_price, current_date, None)
                    # Update capital based on PnL
                    if self.trades:
                        last_trade = self.trades[-1]
                        current_capital *= (1 + last_trade['pnl'])
            
            # Check multi-timeframe entry conditions if we don't have a position
            if not self.current_position:
                entry_analysis = self.check_multi_timeframe_entry_conditions(current_price, current_date)
                
                if entry_analysis['overall_signal']:
                    print(f"Multi-timeframe signal: {entry_analysis['overall_signal'].upper()}")
                    print(f"  Timeframe confirmations: {entry_analysis['timeframe_signals']}")
                    print(f"  Long signals: {entry_analysis['long_signals']}, Short signals: {entry_analysis['short_signals']}")
                    print(f"  Current price: ${current_price:.2f}")
                    
                    # Show channel levels for context
                    for tf_name in self.timeframe_channels.keys():
                        levels = self.get_timeframe_channel_levels(tf_name, current_date)
                        if levels:
                            upper, lower = levels
                            print(f"    {tf_name}: Upper=${upper:.2f}, Lower=${lower:.2f}")
                    
                    self.execute_trade('entry', current_price, current_date, 
                                    entry_analysis['overall_signal'], 
                                    entry_analysis['timeframe_signals'])
            
            # Record portfolio value
            portfolio_values.append(current_capital)
            portfolio_dates.append(current_date)
        
        # Close any remaining position at the end
        if self.current_position:
            final_price = main_data['Close'].iloc[-1]
            final_date = main_data.index[-1]
            self.execute_trade('exit', final_price, final_date, None)
            if self.trades:
                last_trade = self.trades[-1]
                current_capital *= (1 + last_trade['pnl'])
        
        # Calculate performance metrics
        results = self.calculate_performance_metrics(portfolio_values, initial_capital)
        results['portfolio_dates'] = portfolio_dates
        
        print(f"Multi-timeframe backtest completed. Total trades: {len(self.trades)}")
        return results
    
    def calculate_performance_metrics(self, portfolio_values, initial_capital):
        """
        Calculate performance metrics from backtest results
        
        Args:
            portfolio_values (list): List of portfolio values over time
            initial_capital (float): Starting capital
            
        Returns:
            dict: Performance metrics
        """
        if not self.trades:
            return {
                'total_return': 0,
                'win_rate': 0,
                'avg_trade_return': 0,
                'max_drawdown': 0,
                'total_trades': 0,
                'winning_trades': 0,
                'losing_trades': 0
            }
        
        # Total return
        final_capital = portfolio_values[-1]
        total_return = (final_capital - initial_capital) / initial_capital
        
        # Win rate
        winning_trades = sum(1 for trade in self.trades if trade['outcome'] == 'win')
        total_trades = len(self.trades)
        win_rate = winning_trades / total_trades if total_trades > 0 else 0
        
        # Average trade return
        avg_trade_return = np.mean([trade['pnl'] for trade in self.trades])
        
        # Maximum drawdown
        portfolio_array = np.array(portfolio_values)
        peak = np.maximum.accumulate(portfolio_array)
        drawdown = (portfolio_array - peak) / peak
        max_drawdown = np.min(drawdown)
        
        return {
            'total_return': total_return,
            'win_rate': win_rate,
            'avg_trade_return': avg_trade_return,
            'max_drawdown': max_drawdown,
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'losing_trades': total_trades - winning_trades,
            'portfolio_values': portfolio_values
        }
    
    def plot_multi_timeframe_results(self, results):
        """
        Create comprehensive visualization of multi-timeframe results
        
        Args:
            results (dict): Backtest results
        """
        # Create subplots for each timeframe plus portfolio
        num_timeframes = len(self.timeframe_data)
        fig, axes = plt.subplots(num_timeframes + 1, 1, figsize=(20, 6 * (num_timeframes + 1)))
        
        # Plot each timeframe
        for i, (tf_name, data) in enumerate(self.timeframe_data.items()):
            ax = axes[i] if num_timeframes > 1 else axes
            
            # Plot candlesticks
            for j in range(len(data)):
                open_price = data['Open'].iloc[j]
                close_price = data['Close'].iloc[j]
                high_price = data['High'].iloc[j]
                low_price = data['Low'].iloc[j]
                date = data.index[j]
                
                # Determine candle color
                if close_price >= open_price:
                    color = 'green'
                    body_color = 'lightgreen'
                else:
                    color = 'red'
                    body_color = 'lightcoral'
                
                # Plot candle body
                ax.bar(date, close_price - open_price, bottom=min(open_price, close_price), 
                       width=0.0005, color=body_color, alpha=0.8)
                
                # Plot wicks
                ax.plot([date, date], [low_price, high_price], color=color, linewidth=1)
            
            # Plot channels if available
            if tf_name in self.timeframe_channels:
                channels = self.timeframe_channels[tf_name]
                upper_slope, upper_intercept, lower_slope, lower_intercept = channels
                
                # Calculate channel levels using unified time units
                start_date = data.index[0]
                time_units = (data.index - start_date).total_seconds() / 3600
                
                upper_channel = upper_slope * time_units + upper_intercept
                lower_channel = lower_slope * time_units + lower_intercept
                
                # Plot channels
                ax.plot(data.index, upper_channel, color='red', alpha=0.8, linewidth=3, 
                       label=f'{tf_name} Upper Channel')
                ax.plot(data.index, lower_channel, color='green', alpha=0.8, linewidth=3, 
                       label=f'{tf_name} Lower Channel')
                
                # Fill channel area
                ax.fill_between(data.index, upper_channel, lower_channel, 
                              alpha=0.1, color='lightblue')
            
            # Plot trade markers
            for trade in self.trades:
                # Only show trades that occurred during this timeframe's data range
                if trade['entry_date'] in data.index or trade['exit_date'] in data.index:
                    # Entry point
                    color = 'green' if trade['position_type'] == 'long' else 'red'
                    marker = '^' if trade['position_type'] == 'long' else 'v'
                    ax.scatter(trade['entry_date'], trade['entry_price'], 
                             color=color, marker=marker, s=100, alpha=0.8, zorder=5)
                    
                    # Exit point
                    exit_color = 'green' if trade['pnl'] > 0 else 'red'
                    ax.scatter(trade['exit_date'], trade['exit_price'], 
                             color=exit_color, marker='o', s=80, alpha=0.8, zorder=5)
            
            ax.set_title(f'{tf_name} Timeframe - Candlestick Chart with Channels', fontsize=14, fontweight='bold')
            ax.set_ylabel('Price ($)', fontsize=12)
            ax.legend(fontsize=10)
            ax.grid(True, alpha=0.3)
            
            # Format x-axis
            ax.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter('%m/%d %H:%M'))
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
        
        # Plot portfolio value
        portfolio_ax = axes[-1] if num_timeframes > 1 else axes
        if 'portfolio_values' in results:
            portfolio_ax.plot(self.timeframe_data['15M'].index, results['portfolio_values'], 
                            label='Portfolio Value', color='blue', linewidth=3)
            portfolio_ax.axhline(y=10000, color='red', linestyle='--', alpha=0.7, 
                               label='Initial Capital')
            portfolio_ax.set_title('Portfolio Value Over Time', fontsize=16, fontweight='bold')
            portfolio_ax.set_ylabel('Portfolio Value ($)', fontsize=14)
            portfolio_ax.set_xlabel('Date & Time', fontsize=14)
            portfolio_ax.legend(fontsize=12)
            portfolio_ax.grid(True, alpha=0.3)
            
            # Format x-axis
            portfolio_ax.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter('%m/%d %H:%M'))
            plt.setp(portfolio_ax.xaxis.get_majorticklabels(), rotation=45)
        
        plt.tight_layout()
        plt.show()
    
    def print_multi_timeframe_results(self, results):
        """
        Print formatted multi-timeframe backtest results
        
        Args:
            results (dict): Backtest results
        """
        print("\n" + "="*80)
        print("MULTI-TIMEFRAME PARALLEL CHANNEL STRATEGY - BACKTEST RESULTS")
        print("="*80)
        
        print(f"Timeframes Analyzed: {', '.join(self.timeframe_data.keys())}")
        print(f"Minimum Confirmations Required: {self.min_timeframe_confirmations}")
        print(f"Take Profit: {self.take_profit:.1%}")
        print(f"Stop Loss: {self.stop_loss:.1%}")
        print("-" * 80)
        
        print(f"Total Return: {results['total_return']:.2%}")
        print(f"Win Rate: {results['win_rate']:.2%}")
        print(f"Average Trade Return: {results['avg_trade_return']:.2%}")
        print(f"Maximum Drawdown: {results['max_drawdown']:.2%}")
        print(f"Total Trades: {results['total_trades']}")
        print(f"Winning Trades: {results['winning_trades']}")
        print(f"Losing Trades: {results['losing_trades']}")
        
        if results['total_trades'] > 0:
            print(f"\nTrade Details:")
            for i, trade in enumerate(self.trades, 1):
                print(f"Trade {i}: {trade['position_type'].upper()} | "
                      f"Entry: {trade['entry_date'].date()} @ ${trade['entry_price']:.2f} | "
                      f"Exit: {trade['exit_date'].date()} @ ${trade['exit_price']:.2f} | "
                      f"PnL: {trade['pnl_pct']:.2f}% | "
                      f"Outcome: {trade['outcome'].upper()}")
                
                # Show timeframe confirmations for entry
                if 'timeframe_signals' in trade and trade['timeframe_signals']:
                    print(f"  Timeframe Confirmations: {trade['timeframe_signals']}")
        
        print("="*80)
    
    def get_channel_status(self, current_price, current_date):
        """
        Get current channel status for all timeframes
        
        Args:
            current_price (float): Current price
            current_date (datetime): Current date/time
            
        Returns:
            dict: Channel status for each timeframe
        """
        status = {}
        
        for tf_name in self.timeframe_channels.keys():
            channel_levels = self.get_timeframe_channel_levels(tf_name, current_date)
            
            if channel_levels is not None:
                upper_level, lower_level = channel_levels
                
                # Calculate distances and position
                distance_to_upper = abs(current_price - upper_level) / upper_level
                distance_to_lower = abs(current_price - lower_level) / lower_level
                
                # Determine if price is inside or outside channels
                if current_price > upper_level:
                    position = "Above Upper Channel"
                elif current_price < lower_level:
                    position = "Below Lower Channel"
                else:
                    position = "Inside Channel"
                
                # Determine nearest boundary
                if distance_to_lower <= distance_to_upper:
                    nearest_boundary = "Lower Channel"
                    nearest_distance = distance_to_lower
                else:
                    nearest_boundary = "Upper Channel"
                    nearest_distance = nearest_distance = distance_to_upper
                
                status[tf_name] = {
                    'upper_level': upper_level,
                    'lower_level': lower_level,
                    'position': position,
                    'nearest_boundary': nearest_boundary,
                    'distance_to_nearest': nearest_distance,
                    'distance_to_upper': distance_to_upper,
                    'distance_to_lower': distance_to_lower
                }
            else:
                status[tf_name] = None
        
        return status
    
    def save_trades_to_csv(self, filename="multi_timeframe_trades.csv"):
        """
        Save trade log to CSV file with timeframe information
        
        Args:
            filename (str): Output filename
        """
        if self.trades:
            # Prepare trades data for CSV
            trades_data = []
            for trade in self.trades:
                trade_row = {
                    'entry_date': trade['entry_date'],
                    'exit_date': trade['exit_date'],
                    'entry_price': trade['entry_price'],
                    'exit_price': trade['exit_price'],
                    'position_type': trade['position_type'],
                    'pnl': trade['pnl'],
                    'pnl_pct': trade['pnl_pct'],
                    'outcome': trade['outcome']
                }
                
                # Add timeframe signals
                if 'timeframe_signals' in trade and trade['timeframe_signals']:
                    for tf_name, signal in trade['timeframe_signals'].items():
                        trade_row[f'{tf_name}_signal'] = signal
                
                trades_data.append(trade_row)
            
            trades_df = pd.DataFrame(trades_data)
            trades_df.to_csv(filename, index=False)
            print(f"Multi-timeframe trade log saved to {filename}")
        else:
            print("No trades to save")


def run_multi_timeframe_example():
    """
    Example usage of the Multi-Timeframe Parallel Channel Strategy
    """
    print("Multi-Timeframe Parallel Channel Trading Strategy - Example Run")
    print("="*70)
    
    # Initialize strategy with enhanced parameters
    strategy = MultiTimeframeStrategy(
        threshold_distance=0.02,      # 2% threshold
        take_profit=0.10,            # 10% take profit
        stop_loss=0.08,              # 8% stop loss
        min_timeframe_confirmations=2 # At least 2 timeframes must align
    )
    
    # Test on AAPL
    print("\n1. Testing Multi-Timeframe Strategy on AAPL (Stock)")
    aapl_results = strategy.backtest("AAPL")
    
    if aapl_results is not None:
        strategy.print_multi_timeframe_results(aapl_results)
        strategy.plot_multi_timeframe_results(aapl_results)
        strategy.save_trades_to_csv("aapl_multi_timeframe_trades.csv")
    
    # Test on BTC-USD
    print("\n2. Testing Multi-Timeframe Strategy on BTC-USD (Crypto)")
    # Reset strategy state for new backtest
    strategy.trades = []
    strategy.current_position = None
    strategy.timeframe_data = {}
    strategy.timeframe_channels = {}
    
    btc_results = strategy.backtest("BTC-USD")
    
    if btc_results is not None:
        strategy.print_multi_timeframe_results(btc_results)
        strategy.plot_multi_timeframe_results(btc_results)
        strategy.save_trades_to_csv("btc_multi_timeframe_trades.csv")


if __name__ == "__main__":
    run_multi_timeframe_example()
