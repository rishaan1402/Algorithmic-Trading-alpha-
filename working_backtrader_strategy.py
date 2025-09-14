#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Working Parallel Channel Strategy for Backtrader
Simplified version to get it running first
"""

import backtrader as bt
import pandas as pd
import numpy as np
import yfinance as yf
import warnings
warnings.filterwarnings('ignore')

class WorkingParallelChannelStrategy(bt.Strategy):
    """
    Working Parallel Channel Trading Strategy for Backtrader
    """
    
    params = (
        ('threshold', 0.02),           # Channel proximity threshold (2%)
        ('take_profit', 0.10),        # Take profit percentage (10%)
        ('stop_loss', 0.08),          # Stop loss percentage (8%)
        ('confirmations', 2),         # Minimum timeframe confirmations required
        ('position_size', 0.1),       # Position size as % of portfolio
    )
    
    def __init__(self):
        """Initialize the strategy"""
        super().__init__()
        
        # Data feed
        self.data_main = self.datas[0]
        
        # Performance tracking
        self.trades = []
        self.initial_capital = self.broker.getvalue()
        self.portfolio_value = self.initial_capital
        
        # Risk management
        self.open_positions = []
        
        # Order tracking
        self.order = None
        self.buyprice = None
        self.buycomm = None
        
        # Logging
        self.log(f'Strategy initialized with capital: ${self.initial_capital:,.2f}')
    
    def log(self, txt, dt=None):
        """Logging function"""
        dt = dt or self.datas[0].datetime.date(0)
        print(f'{dt.isoformat()}: {txt}')
    
    def find_local_extrema(self, data, column, extrema_type, window=10):
        """Find local extrema in price data"""
        if len(data) < window * 2:
            return None
        
        try:
            if extrema_type == 'max':
                extrema = data[column].rolling(window=window, center=True).max()
                mask = (data[column] == extrema) & (data[column] > data[column].shift(1)) & (data[column] > data[column].shift(-1))
            else:
                extrema = data[column].rolling(window=window, center=True).min()
                mask = (data[column] == extrema) & (data[column] < data[column].shift(1)) & (data[column] < data[column].shift(-1))
            
            extrema_points = data[column][mask].dropna()
            return extrema_points if len(extrema_points) >= 2 else None
            
        except Exception as e:
            self.log(f"Error finding extrema: {e}")
            return None
    
    def calculate_channels(self, data):
        """Calculate simple parallel channels"""
        try:
            # Find local extrema
            highs = self.find_local_extrema(data, 'High', 'max', window=8)
            lows = self.find_local_extrema(data, 'Low', 'min', window=8)
            
            if highs is None or lows is None:
                return None
            
            if len(highs) < 2 or len(lows) < 2:
                return None
            
            # Simple channel calculation - use last few extrema
            recent_highs = highs.tail(3)
            recent_lows = lows.tail(3)
            
            upper_channel = recent_highs.mean()
            lower_channel = recent_lows.mean()
            
            return {'upper': upper_channel, 'lower': lower_channel}
            
        except Exception as e:
            self.log(f"Error calculating channels: {e}")
            return None
    
    def check_entry_conditions(self, current_price):
        """Check entry conditions"""
        try:
            # Use a simpler approach - just check if we have enough data
            if len(self) < 30:
                return None
            
            # Create a simple DataFrame from recent bars
            start_idx = max(0, len(self)-60)
            end_idx = len(self)
            
            # Ensure we don't go out of bounds
            if start_idx >= end_idx:
                return None
            
            df = pd.DataFrame({
                'Open': [self.data_main.open[i] for i in range(start_idx, end_idx)],
                'High': [self.data_main.high[i] for i in range(start_idx, end_idx)],
                'Low': [self.data_main.low[i] for i in range(start_idx, end_idx)],
                'Close': [self.data_main.close[i] for i in range(start_idx, end_idx)],
                'Volume': [self.data_main.volume[i] for i in range(start_idx, end_idx)]
            })
            
            # Calculate channels
            channels = self.calculate_channels(df)
            
            if channels is None:
                return None
            
            upper, lower = channels['upper'], channels['lower']
            
            # Calculate distance to channels
            distance_to_upper = abs(current_price - upper) / upper
            distance_to_lower = abs(current_price - lower) / lower
            
            # Check if price is near channel boundaries
            if distance_to_lower <= self.p.threshold:
                return {'signal_type': 'long', 'quality': 80}
            elif distance_to_upper <= self.p.threshold:
                return {'signal_type': 'short', 'quality': 80}
            
            return None
            
        except Exception as e:
            self.log(f"Error checking entry conditions: {e}")
            return None
    
    def calculate_position_size(self, current_price):
        """Calculate position size based on risk management"""
        try:
            # Base position size calculation
            max_risk_amount = self.broker.getvalue() * self.p.position_size
            
            # Calculate shares to buy
            shares = int(max_risk_amount / current_price)
            
            # Ensure minimum position size
            if shares < 1:
                shares = 1
            
            # Limit maximum position size
            max_shares = int(self.broker.getvalue() * 0.2 / current_price)  # Max 20% of portfolio
            shares = min(shares, max_shares)
            
            return shares
            
        except Exception as e:
            self.log(f"Error calculating position size: {e}")
            return 1
    
    def notify_order(self, order):
        """Handle order notifications"""
        if order.status in [order.Submitted, order.Accepted]:
            return
        
        if order.status in [order.Completed]:
            if order.isbuy():
                self.log(f'BUY EXECUTED, Price: ${order.executed.price:.2f}, '
                        f'Cost: ${order.executed.value:.2f}, '
                        f'Comm: ${order.executed.comm:.2f}')
                self.buyprice = order.executed.price
                self.buycomm = order.executed.comm
            else:
                self.log(f'SELL EXECUTED, Price: ${order.executed.price:.2f}, '
                        f'Cost: ${order.executed.value:.2f}, '
                        f'Comm: ${order.executed.comm:.2f}')
            
            self.bar_executed = len(self)
        
        elif order.status in [order.Canceled, order.Margin, order.Rejected]:
            self.log('Order Canceled/Margin/Rejected')
        
        self.order = None
    
    def notify_trade(self, trade):
        """Handle trade notifications"""
        if not trade.isclosed:
            return
        
        self.log(f'OPERATION PROFIT, GROSS: ${trade.pnl:.2f}, NET: ${trade.pnlcomm:.2f}')
        
        # Record trade
        trade_record = {
            'entry_date': self.data_main.datetime.date(-len(trade.history)),
            'exit_date': self.data_main.datetime.date(0),
            'entry_price': trade.price,
            'exit_price': trade.price,
            'pnl': trade.pnl,
            'pnl_pct': trade.pnl / trade.price if trade.price > 0 else 0,
            'size': trade.size,
            'status': 'closed'
        }
        self.trades.append(trade_record)
    
    def next(self):
        """Main strategy logic executed on each bar"""
        # Skip if we have a pending order
        if self.order:
            return
        
        # Get current price
        current_price = self.data_main.close[0]
        current_time = self.data_main.datetime.date(0)
        
        # Update portfolio value
        self.portfolio_value = self.broker.getvalue()
        
        # Check for trading opportunities (only every 5 bars to reduce noise)
        if len(self) % 5 == 0:
            signal_analysis = self.check_entry_conditions(current_price)
            
            if signal_analysis:
                self.log(f"Signal detected: {signal_analysis['signal_type']} "
                        f"with quality: {signal_analysis['quality']}")
                
                # Check if we can take a new position
                if len(self.open_positions) < 3:  # Max 3 positions
                    self.execute_trade(current_price, current_time, signal_analysis)
        
        # Manage existing positions
        self.manage_positions(current_price, current_time)
    
    def execute_trade(self, current_price, current_time, signal_analysis):
        """Execute a trade based on the analysis"""
        signal_type = signal_analysis.get('signal_type')
        if not signal_type:
            return
        
        # Calculate position size
        position_size = self.calculate_position_size(current_price)
        
        # Place order
        try:
            if signal_type == 'long':
                # Buy equity
                self.order = self.buy(size=position_size)
                self.log(f'BUY ORDER SENT: {signal_type} | Size: {position_size} | Price: ${current_price:.2f}')
                
                # Record position
                position = {
                    'entry_date': current_time,
                    'entry_price': current_price,
                    'signal_type': signal_type,
                    'signal_quality': signal_analysis['quality'],
                    'position_size': position_size,
                    'status': 'open'
                }
                self.open_positions.append(position)
                
            else:
                # Short equity (if supported)
                self.order = self.sell(size=position_size)
                self.log(f'SELL ORDER SENT: {signal_type} | Size: {position_size} | Price: ${current_price:.2f}')
                
                # Record position
                position = {
                    'entry_date': current_time,
                    'entry_price': current_price,
                    'signal_type': signal_type,
                    'signal_quality': signal_analysis['quality'],
                    'position_size': position_size,
                    'status': 'open'
                }
                self.open_positions.append(position)
        
        except Exception as e:
            self.log(f"Error executing trade: {e}")
    
    def manage_positions(self, current_price, current_time):
        """Manage open positions"""
        if not self.open_positions:
            return
        
        positions_to_close = []
        
        for i, position in enumerate(self.open_positions):
            if position.get('status') == 'closed':
                continue
            
            # Calculate P&L
            if position['signal_type'] == 'long':
                pnl_pct = (current_price - position['entry_price']) / position['entry_price']
            else:  # short
                pnl_pct = (position['entry_price'] - current_price) / position['entry_price']
            
            # Check take profit
            if pnl_pct >= self.p.take_profit:
                positions_to_close.append((i, 'take_profit', pnl_pct))
                continue
            
            # Check stop loss
            if pnl_pct <= -self.p.stop_loss:
                positions_to_close.append((i, 'stop_loss', pnl_pct))
                continue
        
        # Close positions
        for idx, reason, pnl_pct in positions_to_close:
            self.close_position(idx, current_price, current_time, reason, pnl_pct)
    
    def close_position(self, position_index, current_price, current_time, exit_reason, pnl_pct):
        """Close a position"""
        if position_index >= len(self.open_positions):
            return
        
        position = self.open_positions[position_index]
        
        try:
            # Close the position
            if position['signal_type'] == 'long':
                self.order = self.sell(size=position['position_size'])
            else:
                self.order = self.buy(size=position['position_size'])
            
            # Update position record
            position['exit_date'] = current_time
            position['exit_price'] = current_price
            position['exit_reason'] = exit_reason
            position['status'] = 'closed'
            position['pnl_pct'] = pnl_pct
            
            self.log(f"Position closed: {exit_reason} | P&L: {pnl_pct:.2%}")
        
        except Exception as e:
            self.log(f"Error closing position: {e}")
    
    def stop(self):
        """Called at the end of the strategy"""
        self.log(f'Strategy completed!')
        self.log(f'Final Portfolio Value: ${self.broker.getvalue():,.2f}')
        self.log(f'Total Return: {((self.broker.getvalue() - self.initial_capital) / self.initial_capital * 100):.2f}%')
        
        if self.trades:
            winning_trades = [t for t in self.trades if t['pnl'] > 0]
            win_rate = len(winning_trades) / len(self.trades) * 100
            self.log(f'Win rate: {win_rate:.2f}%')
            
            total_pnl = sum(t['pnl'] for t in self.trades)
            self.log(f'Total P&L: ${total_pnl:,.2f}')
            
            avg_trade_return = np.mean([t['pnl_pct'] for t in self.trades])
            self.log(f'Average trade return: {avg_trade_return:.2%}')


def run_working_backtest(symbol='SPY', start_date='2023-01-01', end_date='2024-01-01', 
                        initial_cash=10000, commission=0.001):
    """Run the working backtest with the strategy"""
    
    # Create a cerebro entity
    cerebro = bt.Cerebro()
    
    # Add strategy
    cerebro.addstrategy(WorkingParallelChannelStrategy)
    
    # Download data
    print(f"Downloading data for {symbol} from {start_date} to {end_date}...")
    data = yf.download(symbol, start=start_date, end=end_date, interval='1d')
    
    if data.empty:
        print(f"No data downloaded for {symbol}")
        return None
    
    # Flatten multi-level columns if they exist
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = [col[0] for col in data.columns]
        print("Flattened multi-level columns")
    
    print(f"Downloaded {len(data)} bars of data")
    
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
    cerebro.broker.setcash(initial_cash)
    
    # Set commission
    cerebro.broker.setcommission(commission=commission)
    
    # Add analyzers
    cerebro.addanalyzer(bt.analyzers.SharpeRatio, _name='sharpe')
    cerebro.addanalyzer(bt.analyzers.DrawDown, _name='drawdown')
    cerebro.addanalyzer(bt.analyzers.Returns, _name='returns')
    cerebro.addanalyzer(bt.analyzers.TradeAnalyzer, _name='trades')
    
    # Print initial portfolio value
    print(f'Initial Portfolio Value: ${cerebro.broker.getvalue():,.2f}')
    
    # Run the strategy
    print('Running working strategy...')
    results = cerebro.run()
    
    # Print final portfolio value
    print(f'Final Portfolio Value: ${cerebro.broker.getvalue():,.2f}')
    
    # Print analysis results
    strat = results[0]
    
    print('\n=== STRATEGY ANALYSIS ===')
    
    # Safely get analyzer results
    sharpe_analysis = strat.analyzers.sharpe.get_analysis()
    if sharpe_analysis and 'sharperatio' in sharpe_analysis and sharpe_analysis['sharperatio'] is not None:
        print(f'Sharpe Ratio: {sharpe_analysis["sharperatio"]:.3f}')
    else:
        print('Sharpe Ratio: N/A')
    
    drawdown_analysis = strat.analyzers.drawdown.get_analysis()
    if drawdown_analysis and 'max' in drawdown_analysis and 'drawdown' in drawdown_analysis['max'] and drawdown_analysis['max']['drawdown'] is not None:
        print(f'Max Drawdown: {drawdown_analysis["max"]["drawdown"]:.2%}')
    else:
        print('Max Drawdown: N/A')
    
    returns_analysis = strat.analyzers.returns.get_analysis()
    if returns_analysis and 'rtot' in returns_analysis and returns_analysis['rtot'] is not None:
        print(f'Total Return: {returns_analysis["rtot"]:.2%}')
    else:
        print('Total Return: N/A')
    
    if returns_analysis and 'rnorm100' in returns_analysis and returns_analysis['rnorm100'] is not None:
        print(f'Annual Return: {returns_analysis["rnorm100"]:.2f}%')
    else:
        print('Annual Return: N/A')
    
    # Trade analysis
    trade_analysis = strat.analyzers.trades.get_analysis()
    if trade_analysis and hasattr(trade_analysis, 'total') and hasattr(trade_analysis.total, 'total'):
        print(f'\n=== TRADE ANALYSIS ===')
        print(f'Total Trades: {trade_analysis.total.total}')
        
        if hasattr(trade_analysis, 'won') and hasattr(trade_analysis.won, 'total'):
            print(f'Winning Trades: {trade_analysis.won.total}')
        
        if hasattr(trade_analysis, 'lost') and hasattr(trade_analysis.lost, 'total'):
            print(f'Losing Trades: {trade_analysis.lost.total}')
        
        if (hasattr(trade_analysis, 'won') and hasattr(trade_analysis.won, 'total') and 
            hasattr(trade_analysis, 'total') and hasattr(trade_analysis.total, 'total') and
            trade_analysis.total.total > 0):
            win_rate = trade_analysis.won.total / trade_analysis.total.total * 100
            print(f'Win Rate: {win_rate:.2f}%')
        
        if (hasattr(trade_analysis, 'total') and hasattr(trade_analysis.total, 'total') and
            hasattr(trade_analysis, 'pnl') and hasattr(trade_analysis.pnl, 'net') and
            trade_analysis.total.total > 0):
            try:
                avg_return = trade_analysis.pnl.net / trade_analysis.total.total
                print(f'Average Trade Return: {avg_return:.2f}')
            except (TypeError, AttributeError):
                print('Average Trade Return: N/A')
    else:
        print(f'\n=== TRADE ANALYSIS ===')
        print('No trades executed')
    
    # Plot results
    try:
        cerebro.plot(style='candlestick', barup='green', bardown='red', 
                    volume=False, figsize=(15, 10))
    except Exception as e:
        print(f"Plotting error: {e}")
        print("Continuing without plot...")
    
    return results


if __name__ == '__main__':
    # Run backtest
    print("🚀 Working Parallel Channel Strategy Backtest")
    print("=" * 50)
    
    # You can change these parameters
    symbol = 'SPY'  # Try: 'AAPL', 'TSLA', 'MSFT', 'NVDA', 'GOOGL'
    start_date = '2023-01-01'
    end_date = '2024-01-01'
    initial_cash = 10000
    commission = 0.001  # 0.1% commission
    
    results = run_working_backtest(
        symbol=symbol,
        start_date=start_date,
        end_date=end_date,
        initial_cash=initial_cash,
        commission=commission
    )
    
    if results:
        print("\n✅ Working strategy backtest completed successfully!")
        print(f"Check the generated plot for visual analysis.")
    else:
        print("\n❌ Working strategy backtest failed!")
