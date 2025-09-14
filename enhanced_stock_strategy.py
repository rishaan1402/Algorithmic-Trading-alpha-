#!/usr/bin/env python3
"""
Enhanced Stock Trading Strategy with ₹10,000

Optimized stock trading strategy with better signal generation
for 3-year backtest simulation.
"""

import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class EnhancedStockStrategy:
    def __init__(self, initial_capital=10000):
        """Initialize enhanced stock trading strategy"""
        
        self.initial_capital = initial_capital
        self.current_capital = initial_capital
        self.positions = []
        self.trades = []
        self.equity_curve = [initial_capital]
        
        # Optimized parameters for stock trading
        self.signal_threshold = 0.02    # Lower threshold for stocks
        self.take_profit = 0.05         # 5% take profit
        self.stop_loss = 0.025          # 2.5% stop loss
        self.max_positions = 4          # More positions with stocks
        self.position_size_pct = 0.25   # 25% per position
        
        print(f"📈 ENHANCED STOCK TRADING STRATEGY")
        print(f"   Starting Capital: ₹{initial_capital:,}")
        print(f"   Position Size: {self.position_size_pct:.0%} per trade")
        print(f"   Risk Management: {self.stop_loss:.1%} stop, {self.take_profit:.1%} target")
    
    def calculate_indicators(self, data):
        """Calculate simplified indicators for better signals"""
        
        # Trend indicators
        data['SMA_10'] = data['Close'].rolling(window=10).mean()
        data['SMA_30'] = data['Close'].rolling(window=30).mean()
        data['SMA_50'] = data['Close'].rolling(window=50).mean()
        
        # Momentum
        data['ROC'] = data['Close'].pct_change(periods=10) * 100
        
        # RSI
        delta = data['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        data['RSI'] = 100 - (100 / (1 + rs))
        
        # Volume indicator
        data['Volume_SMA'] = data['Volume'].rolling(window=20).mean()
        data['Volume_Ratio'] = data['Volume'] / data['Volume_SMA']
        
        # Price momentum
        data['Price_Change'] = data['Close'].pct_change()
        
        return data
    
    def generate_signal(self, ticker, date):
        """Generate trading signal for a specific date"""
        
        try:
            # Get historical data
            end_date = date + timedelta(days=1)
            start_date = date - timedelta(days=100)
            
            stock = yf.Ticker(ticker)
            data = stock.history(start=start_date, end=end_date)
            
            if len(data) < 50:
                return None
            
            # Calculate indicators
            data = self.calculate_indicators(data)
            
            # Get current and previous values
            if date not in data.index:
                # Find the closest available date
                available_dates = data.index[data.index <= date]
                if len(available_dates) == 0:
                    return None
                date = available_dates[-1]
            
            current = data.loc[date]
            
            # Signal strength calculation
            signal_strength = 0
            signal_reasons = []
            
            # Trend following (30%)
            if pd.notna(current['SMA_10']) and pd.notna(current['SMA_30']):
                if current['Close'] > current['SMA_10'] > current['SMA_30']:
                    signal_strength += 0.30
                    signal_reasons.append("Uptrend")
            
            # Momentum (25%)
            if pd.notna(current['ROC']) and current['ROC'] > 5:
                signal_strength += 0.25
                signal_reasons.append("Strong momentum")
            
            # RSI (20%)
            if pd.notna(current['RSI']):
                if 40 < current['RSI'] < 70:
                    signal_strength += 0.20
                    signal_reasons.append("Good RSI")
            
            # Volume confirmation (15%)
            if pd.notna(current['Volume_Ratio']) and current['Volume_Ratio'] > 1.2:
                signal_strength += 0.15
                signal_reasons.append("High volume")
            
            # Recent price action (10%)
            if pd.notna(current['Price_Change']) and current['Price_Change'] > 0.01:
                signal_strength += 0.10
                signal_reasons.append("Positive move")
            
            # Generate signal if strength exceeds threshold
            if signal_strength >= self.signal_threshold:
                return {
                    'action': 'BUY',
                    'strength': signal_strength,
                    'price': current['Close'],
                    'reasons': signal_reasons,
                    'date': date
                }
            
        except Exception as e:
            pass
        
        return None
    
    def execute_trade(self, ticker, signal, date):
        """Execute stock trade"""
        
        # Check position limit
        open_positions = len([p for p in self.positions if p['status'] == 'OPEN'])
        if open_positions >= self.max_positions:
            return None
        
        # Check if already have position in this stock
        existing = any(p['ticker'] == ticker and p['status'] == 'OPEN' for p in self.positions)
        if existing:
            return None
        
        # Calculate position size
        position_value = self.current_capital * self.position_size_pct
        shares = int(position_value / signal['price'])
        
        if shares == 0:
            return None
        
        actual_cost = shares * signal['price']
        
        # Transaction costs (0.3% for stocks)
        transaction_cost = actual_cost * 0.003
        total_cost = actual_cost + transaction_cost
        
        if total_cost > self.current_capital:
            # Adjust shares if needed
            shares = int((self.current_capital * 0.95) / signal['price'])
            if shares == 0:
                return None
            actual_cost = shares * signal['price']
            transaction_cost = actual_cost * 0.003
            total_cost = actual_cost + transaction_cost
        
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
            'reasons': signal['reasons'],
            'status': 'OPEN'
        }
        
        self.positions.append(position)
        self.current_capital -= total_cost
        
        return position
    
    def check_exits(self, date, stock_data):
        """Check exit conditions for all open positions"""
        
        for position in self.positions:
            if position['status'] == 'OPEN':
                ticker = position['ticker']
                
                if ticker in stock_data and date in stock_data[ticker].index:
                    current_price = stock_data[ticker].loc[date, 'Close']
                    
                    # Check stop loss
                    if current_price <= position['stop_price']:
                        self.close_position(position, current_price, date, 'STOP_LOSS')
                    
                    # Check take profit
                    elif current_price >= position['target_price']:
                        self.close_position(position, current_price, date, 'TAKE_PROFIT')
                    
                    # Time exit (30 days)
                    elif (date - position['entry_date']).days >= 30:
                        self.close_position(position, current_price, date, 'TIME_EXIT')
    
    def close_position(self, position, exit_price, date, reason):
        """Close position and record trade"""
        
        # Calculate proceeds
        proceeds = position['shares'] * exit_price
        exit_cost = proceeds * 0.003  # Transaction costs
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
            'reason': reason,
            'duration': (date - position['entry_date']).days
        })
    
    def run_backtest(self, tickers, start_date, end_date):
        """Run backtest with improved logic"""
        
        print(f"\n🚀 RUNNING ENHANCED BACKTEST")
        print(f"Period: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
        
        # Load all stock data
        stock_data = {}
        valid_tickers = []
        
        for ticker in tickers:
            print(f"Loading {ticker}...", end=" ")
            try:
                stock = yf.Ticker(ticker)
                data = stock.history(start=start_date - timedelta(days=100), end=end_date + timedelta(days=1))
                if len(data) > 0:
                    stock_data[ticker] = data
                    valid_tickers.append(ticker)
                    print(f"✓ ({len(data)} days)")
                else:
                    print("✗ (no data)")
            except Exception as e:
                print(f"✗ (error)")
        
        print(f"\nTrading {len(valid_tickers)} stocks")
        
        # Generate trading days
        trading_days = pd.bdate_range(start=start_date, end=end_date)
        
        # Track monthly statistics
        monthly_trades = 0
        last_month = start_date.month
        
        # Run simulation
        for i, date in enumerate(trading_days):
            # Reset monthly counter
            if date.month != last_month:
                print(f"Month {last_month}: {monthly_trades} trades executed")
                monthly_trades = 0
                last_month = date.month
            
            # Check exits first
            self.check_exits(date, stock_data)
            
            # Generate new signals (limit to prevent overtrading)
            open_positions = len([p for p in self.positions if p['status'] == 'OPEN'])
            
            if open_positions < self.max_positions:
                # Try each stock for signals
                for ticker in valid_tickers:
                    # Skip if already have position
                    if any(p['ticker'] == ticker and p['status'] == 'OPEN' for p in self.positions):
                        continue
                    
                    signal = self.generate_signal(ticker, date)
                    if signal:
                        position = self.execute_trade(ticker, signal, date)
                        if position:
                            monthly_trades += 1
                            if i < 10 or monthly_trades <= 3:  # Show first few trades
                                print(f"  {date.strftime('%Y-%m-%d')}: BUY {ticker} @ ₹{signal['price']:.2f} (Signal: {signal['strength']:.2f})")
                            break  # One trade per day max
            
            # Update equity curve
            portfolio_value = self.current_capital
            for position in self.positions:
                if position['status'] == 'OPEN' and position['ticker'] in stock_data:
                    if date in stock_data[position['ticker']].index:
                        current_price = stock_data[position['ticker']].loc[date, 'Close']
                        position_value = position['shares'] * current_price
                        portfolio_value += position_value
            
            self.equity_curve.append(portfolio_value)
        
        # Close remaining positions
        for position in self.positions:
            if position['status'] == 'OPEN':
                ticker = position['ticker']
                if ticker in stock_data:
                    last_price = stock_data[ticker]['Close'].iloc[-1]
                    self.close_position(position, last_price, end_date, 'BACKTEST_END')
        
        return self.generate_report()
    
    def generate_report(self):
        """Generate detailed backtest report"""
        
        total_trades = len(self.trades)
        
        if total_trades == 0:
            return {
                'initial_capital': self.initial_capital,
                'final_capital': self.current_capital,
                'total_return': 0,
                'cagr': 0,
                'total_trades': 0,
                'message': 'No trades executed'
            }
        
        winning_trades = [t for t in self.trades if t['pnl'] > 0]
        losing_trades = [t for t in self.trades if t['pnl'] <= 0]
        
        win_rate = len(winning_trades) / total_trades
        avg_win = sum(t['pnl'] for t in winning_trades) / len(winning_trades) if winning_trades else 0
        avg_loss = sum(t['pnl'] for t in losing_trades) / len(losing_trades) if losing_trades else 0
        avg_duration = sum(t['duration'] for t in self.trades) / total_trades
        
        # Calculate drawdown
        equity_array = np.array(self.equity_curve)
        peak = np.maximum.accumulate(equity_array)
        drawdown = (peak - equity_array) / peak
        max_drawdown = np.max(drawdown)
        
        final_capital = self.current_capital
        total_return = (final_capital - self.initial_capital) / self.initial_capital
        years = 3
        cagr = (final_capital / self.initial_capital) ** (1/years) - 1 if final_capital > 0 else -1
        
        return {
            'initial_capital': self.initial_capital,
            'final_capital': final_capital,
            'total_return': total_return,
            'cagr': cagr,
            'total_trades': total_trades,
            'winning_trades': len(winning_trades),
            'losing_trades': len(losing_trades),
            'win_rate': win_rate,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'avg_duration': avg_duration,
            'max_drawdown': max_drawdown,
            'trades': self.trades,
            'equity_curve': self.equity_curve
        }

def main():
    """Run enhanced stock trading backtest"""
    
    print("💰 ENHANCED STOCK TRADING - 3 YEAR BACKTEST")
    print("="*60)
    print("Starting Capital: ₹10,000")
    
    # Initialize strategy
    strategy = EnhancedStockStrategy(initial_capital=10000)
    
    # Top Indian stocks
    tickers = [
        'RELIANCE.NS',
        'TCS.NS',
        'HDFCBANK.NS',
        'INFY.NS',
        'HINDUNILVR.NS',
        'ICICIBANK.NS',
        'SBIN.NS',
        'BHARTIARTL.NS',
        'KOTAKBANK.NS',
        'ITC.NS',
        'LT.NS',
        'AXISBANK.NS',
        'WIPRO.NS',
        'MARUTI.NS',
        'ASIANPAINT.NS'
    ]
    
    # Set dates
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365*3)
    
    # Run backtest
    results = strategy.run_backtest(tickers, start_date, end_date)
    
    if results.get('message'):
        print(f"\n❌ {results['message']}")
        return results
    
    # Display results
    print(f"\n📊 3-YEAR BACKTEST RESULTS")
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
    print(f"Average Win: ₹{results['avg_win']:,.0f}")
    print(f"Average Loss: ₹{results['avg_loss']:,.0f}")
    print(f"Avg Trade Duration: {results['avg_duration']:.0f} days")
    
    # Year by year
    equity_curve = results['equity_curve']
    days_per_year = len(equity_curve) // 3
    
    if len(equity_curve) > days_per_year:
        year1_capital = equity_curve[days_per_year]
        year2_capital = equity_curve[days_per_year * 2] if len(equity_curve) > days_per_year * 2 else equity_curve[-1]
        year3_capital = equity_curve[-1]
        
        print(f"\n📅 YEAR-BY-YEAR GROWTH")
        print(f"Year 1: ₹10,000 → ₹{year1_capital:,.0f} ({(year1_capital/10000-1)*100:+.1f}%)")
        print(f"Year 2: ₹{year1_capital:,.0f} → ₹{year2_capital:,.0f} ({(year2_capital/year1_capital-1)*100:+.1f}%)")
        print(f"Year 3: ₹{year2_capital:,.0f} → ₹{year3_capital:,.0f} ({(year3_capital/year2_capital-1)*100:+.1f}%)")
    
    # Top trades
    if results['trades']:
        sorted_trades = sorted(results['trades'], key=lambda x: x['pnl'], reverse=True)
        
        print(f"\n🏆 TOP 5 PROFITABLE TRADES")
        for i, trade in enumerate(sorted_trades[:5], 1):
            print(f"{i}. {trade['ticker']}: ₹{trade['pnl']:,.0f} ({trade['pnl_pct']:.1%}) in {trade['duration']} days")
        
        print(f"\n📉 WORST 5 TRADES")
        for i, trade in enumerate(sorted_trades[-5:], 1):
            print(f"{i}. {trade['ticker']}: ₹{trade['pnl']:,.0f} ({trade['pnl_pct']:.1%}) - {trade['reason']}")
    
    # Investment comparison
    print(f"\n💡 VS TRADITIONAL INVESTMENTS (3 YEARS)")
    print(f"Your Strategy: ₹10,000 → ₹{results['final_capital']:,.0f} ({results['cagr']:.1%} CAGR)")
    print(f"Fixed Deposit (7%): ₹10,000 → ₹{10000 * (1.07**3):,.0f}")
    print(f"Nifty Index (12%): ₹10,000 → ₹{10000 * (1.12**3):,.0f}")
    print(f"Gold (8%): ₹10,000 → ₹{10000 * (1.08**3):,.0f}")
    
    # Recommendations
    print(f"\n🎯 RECOMMENDATIONS")
    if results['final_capital'] > 50000:
        print(f"🚀 EXCELLENT! Capital grown to ₹{results['final_capital']:,.0f}")
        print(f"✅ Ready for OPTIONS TRADING with proper capital")
        print(f"💡 Continue stock trading while learning options")
    elif results['final_capital'] > 25000:
        print(f"✅ GOOD! Capital grown to ₹{results['final_capital']:,.0f}")
        print(f"📈 Continue for 6 more months to reach ₹50,000")
        print(f"💡 Then transition to options trading")
    elif results['final_capital'] > 15000:
        print(f"👍 MODERATE growth to ₹{results['final_capital']:,.0f}")
        print(f"📊 Focus on improving win rate")
        print(f"💡 Need 1 more year to build sufficient capital")
    else:
        print(f"⚠️ Limited growth to ₹{results['final_capital']:,.0f}")
        print(f"📚 Continue learning and paper trading")
        print(f"💡 Consider adding fresh capital monthly")
    
    return results

if __name__ == "__main__":
    results = main()
    print(f"\n✅ Enhanced stock backtest complete! 🎯")

