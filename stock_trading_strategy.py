#!/usr/bin/env python3
"""
Stock Trading Strategy - Modified from Options Enhanced Strategy

Trade stocks instead of options with ₹10,000 starting capital
for 3-year backtest simulation using the same proven strategy logic.
"""

import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class StockTradingStrategy:
    def __init__(self, initial_capital=10000):
        """Initialize stock trading strategy with proven parameters"""
        
        self.initial_capital = initial_capital
        self.current_capital = initial_capital
        self.positions = []
        self.trades = []
        self.equity_curve = [initial_capital]
        
        # Strategy parameters (from your proven options strategy)
        self.threshold = 0.06           # 6% signal threshold
        self.take_profit = 0.04         # 4% take profit
        self.stop_loss = 0.02           # 2% stop loss  
        self.max_positions = 3          # Maximum concurrent positions
        self.confirmations = 1          # Minimum confirmations needed
        self.position_size_pct = 0.30   # 30% of capital per position
        
        # Timeframes for multi-timeframe analysis
        self.timeframes = {
            '1D': {'period': '2y', 'interval': '1d', 'weight': 0.40},
            '4H': {'period': '6mo', 'interval': '1h', 'weight': 0.30},
            '1H': {'period': '3mo', 'interval': '1h', 'weight': 0.20},
            '15M': {'period': '1mo', 'interval': '15m', 'weight': 0.10}
        }
        
        print(f"📈 STOCK TRADING STRATEGY INITIALIZED")
        print(f"   Starting Capital: ₹{initial_capital:,}")
        print(f"   Strategy: Multi-timeframe stock trading")
        print(f"   Risk Management: {self.stop_loss:.1%} stop, {self.take_profit:.1%} target")
    
    def calculate_technical_indicators(self, data):
        """Calculate technical indicators for signal generation"""
        
        # Price action
        data['SMA_20'] = data['Close'].rolling(window=20).mean()
        data['SMA_50'] = data['Close'].rolling(window=50).mean()
        
        # RSI
        delta = data['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        data['RSI'] = 100 - (100 / (1 + rs))
        
        # MACD
        exp1 = data['Close'].ewm(span=12, adjust=False).mean()
        exp2 = data['Close'].ewm(span=26, adjust=False).mean()
        data['MACD'] = exp1 - exp2
        data['Signal_Line'] = data['MACD'].ewm(span=9, adjust=False).mean()
        
        # Bollinger Bands
        data['BB_Middle'] = data['Close'].rolling(window=20).mean()
        bb_std = data['Close'].rolling(window=20).std()
        data['BB_Upper'] = data['BB_Middle'] + (bb_std * 2)
        data['BB_Lower'] = data['BB_Middle'] - (bb_std * 2)
        
        # ATR for volatility
        high_low = data['High'] - data['Low']
        high_close = np.abs(data['High'] - data['Close'].shift())
        low_close = np.abs(data['Low'] - data['Close'].shift())
        ranges = pd.concat([high_low, high_close, low_close], axis=1)
        data['ATR'] = ranges.max(axis=1).rolling(window=14).mean()
        
        return data
    
    def generate_signals(self, ticker, current_date):
        """Generate trading signals using multi-timeframe analysis"""
        
        signals = []
        
        try:
            for tf_name, tf_config in self.timeframes.items():
                # Get historical data
                end_date = current_date
                start_date = end_date - timedelta(days=730)  # 2 years back
                
                stock = yf.Ticker(ticker)
                data = stock.history(
                    start=start_date,
                    end=end_date,
                    interval=tf_config['interval']
                )
                
                if len(data) < 50:
                    continue
                
                # Calculate indicators
                data = self.calculate_technical_indicators(data)
                
                # Get latest values
                latest = data.iloc[-1]
                prev = data.iloc[-2]
                
                # Signal conditions
                signal_strength = 0
                
                # Trend following
                if latest['Close'] > latest['SMA_20'] > latest['SMA_50']:
                    signal_strength += 0.25
                
                # Momentum
                if latest['RSI'] > 50 and latest['RSI'] < 70:
                    signal_strength += 0.20
                
                # MACD
                if latest['MACD'] > latest['Signal_Line'] and prev['MACD'] <= prev['Signal_Line']:
                    signal_strength += 0.30
                
                # Price action
                if latest['Close'] > prev['Close'] and latest['Volume'] > data['Volume'].rolling(20).mean().iloc[-1]:
                    signal_strength += 0.25
                
                # Weight by timeframe
                signal_strength *= tf_config['weight']
                
                if signal_strength > 0:
                    signals.append({
                        'timeframe': tf_name,
                        'strength': signal_strength,
                        'price': latest['Close'],
                        'volume': latest['Volume'],
                        'rsi': latest['RSI'],
                        'atr': latest['ATR']
                    })
            
            # Aggregate signals
            if len(signals) >= self.confirmations:
                avg_strength = sum(s['strength'] for s in signals) / len(signals)
                if avg_strength >= self.threshold:
                    return {
                        'action': 'BUY',
                        'strength': avg_strength,
                        'price': signals[0]['price'],
                        'signals': signals
                    }
        
        except Exception as e:
            pass
        
        return None
    
    def execute_trade(self, ticker, signal, date):
        """Execute stock trade with position sizing"""
        
        # Check if we can take more positions
        open_positions = len([p for p in self.positions if p['status'] == 'OPEN'])
        if open_positions >= self.max_positions:
            return None
        
        # Calculate position size
        position_size = self.current_capital * self.position_size_pct
        shares = int(position_size / signal['price'])
        
        if shares == 0:
            return None
        
        actual_cost = shares * signal['price']
        
        # Add transaction costs (0.5% for Indian stocks)
        transaction_cost = actual_cost * 0.005
        total_cost = actual_cost + transaction_cost
        
        if total_cost > self.current_capital:
            return None
        
        # Create position
        position = {
            'ticker': ticker,
            'entry_date': date,
            'entry_price': signal['price'],
            'shares': shares,
            'cost': actual_cost,
            'total_cost': total_cost,
            'target_price': signal['price'] * (1 + self.take_profit),
            'stop_price': signal['price'] * (1 - self.stop_loss),
            'signal_strength': signal['strength'],
            'status': 'OPEN'
        }
        
        self.positions.append(position)
        self.current_capital -= total_cost
        
        return position
    
    def check_exits(self, ticker, current_price, date):
        """Check for exit conditions on open positions"""
        
        for position in self.positions:
            if position['ticker'] == ticker and position['status'] == 'OPEN':
                # Check stop loss
                if current_price <= position['stop_price']:
                    self.close_position(position, current_price, date, 'STOP_LOSS')
                
                # Check take profit
                elif current_price >= position['target_price']:
                    self.close_position(position, current_price, date, 'TAKE_PROFIT')
                
                # Time-based exit (holding for more than 30 days)
                elif (date - position['entry_date']).days > 30:
                    self.close_position(position, current_price, date, 'TIME_EXIT')
    
    def close_position(self, position, exit_price, date, reason):
        """Close a position and record the trade"""
        
        # Calculate proceeds
        proceeds = position['shares'] * exit_price
        exit_cost = proceeds * 0.005  # Transaction costs
        net_proceeds = proceeds - exit_cost
        
        # Calculate P&L
        pnl = net_proceeds - position['total_cost']
        pnl_pct = pnl / position['total_cost']
        
        # Update position
        position['exit_date'] = date
        position['exit_price'] = exit_price
        position['exit_reason'] = reason
        position['pnl'] = pnl
        position['pnl_pct'] = pnl_pct
        position['status'] = 'CLOSED'
        
        # Update capital
        self.current_capital += net_proceeds
        
        # Record trade
        self.trades.append({
            'ticker': position['ticker'],
            'entry_date': position['entry_date'],
            'exit_date': date,
            'entry_price': position['entry_price'],
            'exit_price': exit_price,
            'shares': position['shares'],
            'pnl': pnl,
            'pnl_pct': pnl_pct,
            'reason': reason
        })
    
    def run_backtest(self, tickers, start_date, end_date):
        """Run 3-year backtest on multiple stocks"""
        
        print(f"\n🚀 RUNNING 3-YEAR STOCK BACKTEST")
        print(f"Period: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
        print(f"Stocks: {', '.join(tickers)}")
        
        # Create date range
        dates = pd.date_range(start=start_date, end=end_date, freq='D')
        
        # Get all stock data upfront
        stock_data = {}
        for ticker in tickers:
            print(f"Loading data for {ticker}...")
            stock = yf.Ticker(ticker)
            data = stock.history(start=start_date - timedelta(days=730), end=end_date)
            if len(data) > 0:
                stock_data[ticker] = data
        
        # Run day-by-day simulation
        for date in dates:
            # Check for signals and execute trades
            for ticker in tickers:
                if ticker not in stock_data:
                    continue
                
                # Get current price
                try:
                    current_data = stock_data[ticker]
                    if date in current_data.index:
                        current_price = current_data.loc[date, 'Close']
                        
                        # Check exits first
                        self.check_exits(ticker, current_price, date)
                        
                        # Check for new signals
                        signal = self.generate_signals(ticker, date)
                        if signal:
                            self.execute_trade(ticker, signal, date)
                
                except Exception as e:
                    continue
            
            # Update equity curve
            # Calculate portfolio value
            portfolio_value = self.current_capital
            for position in self.positions:
                if position['status'] == 'OPEN' and position['ticker'] in stock_data:
                    try:
                        if date in stock_data[position['ticker']].index:
                            current_price = stock_data[position['ticker']].loc[date, 'Close']
                            position_value = position['shares'] * current_price
                            portfolio_value += position_value
                    except:
                        pass
            
            self.equity_curve.append(portfolio_value)
        
        # Close any remaining positions
        for position in self.positions:
            if position['status'] == 'OPEN' and position['ticker'] in stock_data:
                last_price = stock_data[position['ticker']]['Close'].iloc[-1]
                self.close_position(position, last_price, end_date, 'BACKTEST_END')
        
        return self.generate_report()
    
    def generate_report(self):
        """Generate comprehensive backtest report"""
        
        total_trades = len(self.trades)
        winning_trades = len([t for t in self.trades if t['pnl'] > 0])
        losing_trades = len([t for t in self.trades if t['pnl'] <= 0])
        
        if total_trades > 0:
            win_rate = winning_trades / total_trades
            avg_win = sum(t['pnl'] for t in self.trades if t['pnl'] > 0) / winning_trades if winning_trades > 0 else 0
            avg_loss = sum(t['pnl'] for t in self.trades if t['pnl'] <= 0) / losing_trades if losing_trades > 0 else 0
            
            # Calculate max drawdown
            equity_array = np.array(self.equity_curve)
            peak = np.maximum.accumulate(equity_array)
            drawdown = (peak - equity_array) / peak
            max_drawdown = np.max(drawdown)
        else:
            win_rate = 0
            avg_win = 0
            avg_loss = 0
            max_drawdown = 0
        
        final_capital = self.current_capital
        total_return = (final_capital - self.initial_capital) / self.initial_capital
        
        # Annual return (CAGR)
        years = 3
        cagr = (final_capital / self.initial_capital) ** (1/years) - 1
        
        return {
            'initial_capital': self.initial_capital,
            'final_capital': final_capital,
            'total_return': total_return,
            'cagr': cagr,
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'losing_trades': losing_trades,
            'win_rate': win_rate,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'max_drawdown': max_drawdown,
            'trades': self.trades,
            'equity_curve': self.equity_curve
        }

def run_stock_backtest():
    """Run the stock trading backtest"""
    
    print("💰 STOCK TRADING STRATEGY - 3 YEAR BACKTEST")
    print("="*60)
    print("Using proven multi-timeframe strategy on stocks")
    print("Starting Capital: ₹10,000")
    
    # Initialize strategy
    strategy = StockTradingStrategy(initial_capital=10000)
    
    # Define stocks to trade (top Indian stocks)
    tickers = [
        'RELIANCE.NS',
        'HDFCBANK.NS',
        'INFY.NS',
        'TCS.NS',
        'ICICIBANK.NS',
        'HINDUNILVR.NS',
        'ITC.NS',
        'SBIN.NS',
        'BHARTIARTL.NS',
        'KOTAKBANK.NS'
    ]
    
    # Set backtest period
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365*3)  # 3 years
    
    # Run backtest
    results = strategy.run_backtest(tickers, start_date, end_date)
    
    # Display results
    print(f"\n📊 BACKTEST RESULTS (3 YEARS)")
    print("="*50)
    print(f"Initial Capital: ₹{results['initial_capital']:,}")
    print(f"Final Capital: ₹{results['final_capital']:,.0f}")
    print(f"Total Return: {results['total_return']:.1%}")
    print(f"Annual Return (CAGR): {results['cagr']:.1%}")
    print(f"Maximum Drawdown: {results['max_drawdown']:.1%}")
    
    print(f"\n📈 TRADING STATISTICS")
    print(f"Total Trades: {results['total_trades']}")
    print(f"Winning Trades: {results['winning_trades']}")
    print(f"Losing Trades: {results['losing_trades']}")
    print(f"Win Rate: {results['win_rate']:.1%}")
    print(f"Average Win: ₹{results['avg_win']:.0f}")
    print(f"Average Loss: ₹{results['avg_loss']:.0f}")
    
    # Show year-by-year performance
    equity_curve = results['equity_curve']
    if len(equity_curve) > 365:
        year1_capital = equity_curve[365] if len(equity_curve) > 365 else equity_curve[-1]
        year2_capital = equity_curve[730] if len(equity_curve) > 730 else equity_curve[-1]
        year3_capital = equity_curve[-1]
        
        print(f"\n📅 YEAR-BY-YEAR PERFORMANCE")
        print(f"Year 1: ₹{10000:,} → ₹{year1_capital:,.0f} ({(year1_capital/10000-1)*100:.1f}%)")
        print(f"Year 2: ₹{year1_capital:,.0f} → ₹{year2_capital:,.0f} ({(year2_capital/year1_capital-1)*100:.1f}%)")
        print(f"Year 3: ₹{year2_capital:,.0f} → ₹{year3_capital:,.0f} ({(year3_capital/year2_capital-1)*100:.1f}%)")
    
    # Show top trades
    if results['trades']:
        sorted_trades = sorted(results['trades'], key=lambda x: x['pnl'], reverse=True)
        
        print(f"\n🏆 TOP 5 TRADES")
        for i, trade in enumerate(sorted_trades[:5], 1):
            print(f"{i}. {trade['ticker']}: ₹{trade['pnl']:.0f} ({trade['pnl_pct']:.1%}) - {trade['reason']}")
    
    # Investment comparison
    print(f"\n💡 COMPARISON WITH OTHER INVESTMENTS")
    print(f"Your Strategy: ₹10,000 → ₹{results['final_capital']:,.0f} ({results['cagr']:.1%} CAGR)")
    print(f"Fixed Deposit (7%): ₹10,000 → ₹{10000 * (1.07**3):,.0f}")
    print(f"Mutual Funds (12%): ₹10,000 → ₹{10000 * (1.12**3):,.0f}")
    print(f"Direct Equity (15%): ₹10,000 → ₹{10000 * (1.15**3):,.0f}")
    
    # Recommendations
    print(f"\n🎯 RECOMMENDATIONS")
    if results['cagr'] > 0.20:  # 20%+ CAGR
        print(f"✅ EXCELLENT: Strategy outperforms market benchmarks")
        print(f"💡 Consider scaling with more capital")
        print(f"🚀 Ready for options trading after building capital")
    elif results['cagr'] > 0.12:  # 12%+ CAGR
        print(f"✅ GOOD: Strategy beats traditional investments")
        print(f"💡 Continue with stock trading to build capital")
        print(f"📈 Consider options after reaching ₹50,000")
    else:
        print(f"⚠️ MODERATE: Strategy needs optimization")
        print(f"💡 Focus on improving win rate")
        print(f"📊 Paper trade more before live trading")
    
    return results

if __name__ == "__main__":
    results = run_stock_backtest()
    print(f"\n✅ Stock backtest complete! 🎯")

