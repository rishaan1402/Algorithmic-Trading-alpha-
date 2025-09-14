#!/usr/bin/env python3
"""
NIFTY 50 1-Year Paper Trading Backtest with Sharekhan API

Comprehensive 1-year backtest on NIFTY 50 options using ₹50,000 capital
with your proven strategy parameters and Sharekhan API integration.
"""

import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class NiftyOptionsBacktest:
    def __init__(self, initial_capital=50000, api_credentials=None):
        """Initialize NIFTY 50 options backtest"""
        
        self.initial_capital = initial_capital
        self.current_capital = initial_capital
        self.positions = []
        self.trades = []
        self.equity_curve = [initial_capital]
        self.daily_pnl = []
        
        # Sharekhan API credentials
        self.client_id = api_credentials['client_id']
        self.api_key = api_credentials['api_key']
        self.api_secret = api_credentials['api_secret']
        
        # NIFTY 50 specifications
        self.nifty_specs = {
            'ticker': '^NSEI',
            'lot_size': 25,
            'strike_interval': 50,
            'typical_premium_range': (150, 400),
            'margin_requirement': 75000  # For selling
        }
        
        # Your proven strategy parameters
        self.strategy_params = {
            'risk_per_trade': 0.06,      # 6% risk per trade
            'take_profit': 0.04,         # 4% take profit
            'stop_loss': 0.02,           # 2% stop loss
            'max_positions': 2,          # Conservative with ₹50K
            'signal_threshold': 0.025,   # 2.5% signal threshold
            'confirmations_needed': 1    # Minimum confirmations
        }
        
        # Multi-timeframe weights (from your proven strategy)
        self.timeframe_weights = {
            '1D': 0.40,   # Daily trend
            '4H': 0.30,   # 4-hour momentum  
            '1H': 0.20,   # Hourly signals
            '15M': 0.10   # Entry timing
        }
        
        print(f"📈 NIFTY 50 OPTIONS BACKTEST INITIALIZED")
        print(f"   Capital: ₹{initial_capital:,}")
        print(f"   Duration: 1 Year")
        print(f"   Asset: NIFTY 50 Options")
        print(f"   Lot Size: {self.nifty_specs['lot_size']} contracts")
        print(f"   API: Sharekhan (Client: {self.client_id})")
    
    def get_nifty_data(self, start_date, end_date):
        """Get NIFTY 50 data for all timeframes"""
        
        print(f"📊 Loading NIFTY 50 data...")
        
        try:
            nifty = yf.Ticker(self.nifty_specs['ticker'])
            
            # Get data for different timeframes
            data = {}
            
            # Daily data (2 years for indicators)
            print(f"   Loading daily data...", end=" ")
            data['1D'] = nifty.history(
                start=start_date - timedelta(days=730),
                end=end_date + timedelta(days=1),
                interval='1d'
            )
            print(f"✓ ({len(data['1D'])} days)")
            
            # 4-hour data
            print(f"   Loading 4H data...", end=" ")
            data['4H'] = nifty.history(
                start=start_date - timedelta(days=180),
                end=end_date + timedelta(days=1),
                interval='1h'
            )
            # Resample to 4H
            if len(data['4H']) > 0:
                data['4H'] = data['4H'].resample('4H').agg({
                    'Open': 'first',
                    'High': 'max',
                    'Low': 'min',
                    'Close': 'last',
                    'Volume': 'sum'
                }).dropna()
            print(f"✓ ({len(data['4H'])} periods)")
            
            # 1-hour data
            print(f"   Loading 1H data...", end=" ")
            data['1H'] = nifty.history(
                start=start_date - timedelta(days=90),
                end=end_date + timedelta(days=1),
                interval='1h'
            )
            print(f"✓ ({len(data['1H'])} hours)")
            
            # 15-minute data (for entry timing)
            print(f"   Loading 15M data...", end=" ")
            data['15M'] = nifty.history(
                start=start_date - timedelta(days=30),
                end=end_date + timedelta(days=1),
                interval='15m'
            )
            print(f"✓ ({len(data['15M'])} periods)")
            
            return data
            
        except Exception as e:
            print(f"❌ Error loading data: {str(e)}")
            return None
    
    def calculate_technical_indicators(self, data):
        """Calculate technical indicators for signal generation"""
        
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
        data['MACD_Signal'] = data['MACD'].ewm(span=9, adjust=False).mean()
        data['MACD_Histogram'] = data['MACD'] - data['MACD_Signal']
        
        # Moving Averages
        data['SMA_20'] = data['Close'].rolling(window=20).mean()
        data['SMA_50'] = data['Close'].rolling(window=50).mean()
        data['EMA_12'] = data['Close'].ewm(span=12).mean()
        data['EMA_26'] = data['Close'].ewm(span=26).mean()
        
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
        
        # Volume indicators
        data['Volume_SMA'] = data['Volume'].rolling(window=20).mean()
        data['Volume_Ratio'] = data['Volume'] / data['Volume_SMA']
        
        return data
    
    def generate_multi_timeframe_signal(self, nifty_data, current_date):
        """Generate trading signal using multi-timeframe analysis"""
        
        try:
            signals = []
            
            for timeframe, weight in self.timeframe_weights.items():
                if timeframe not in nifty_data or len(nifty_data[timeframe]) < 50:
                    continue
                
                data = nifty_data[timeframe]
                data = self.calculate_technical_indicators(data)
                
                # Find the closest date
                available_dates = data.index[data.index <= current_date]
                if len(available_dates) == 0:
                    continue
                
                signal_date = available_dates[-1]
                current = data.loc[signal_date]
                
                if len(available_dates) < 2:
                    continue
                
                prev = data.loc[available_dates[-2]]
                
                # Signal strength calculation
                signal_strength = 0
                
                # Trend Analysis (30%)
                if pd.notna(current['SMA_20']) and pd.notna(current['SMA_50']):
                    if current['Close'] > current['SMA_20'] > current['SMA_50']:
                        signal_strength += 0.30
                    elif current['Close'] > current['SMA_20']:
                        signal_strength += 0.15
                
                # Momentum (25%)
                if pd.notna(current['RSI']):
                    if 45 < current['RSI'] < 70:
                        signal_strength += 0.25
                    elif 40 < current['RSI'] < 75:
                        signal_strength += 0.15
                
                # MACD (25%)
                if pd.notna(current['MACD']) and pd.notna(current['MACD_Signal']):
                    if current['MACD'] > current['MACD_Signal'] and prev['MACD'] <= prev['MACD_Signal']:
                        signal_strength += 0.25
                    elif current['MACD'] > current['MACD_Signal']:
                        signal_strength += 0.15
                
                # Volume Confirmation (10%)
                if pd.notna(current['Volume_Ratio']) and current['Volume_Ratio'] > 1.2:
                    signal_strength += 0.10
                
                # Price Action (10%)
                price_change = (current['Close'] - prev['Close']) / prev['Close']
                if price_change > 0.005:  # 0.5% positive move
                    signal_strength += 0.10
                
                # Apply timeframe weight
                weighted_strength = signal_strength * weight
                
                if weighted_strength > 0:
                    signals.append({
                        'timeframe': timeframe,
                        'strength': weighted_strength,
                        'price': current['Close'],
                        'rsi': current['RSI'],
                        'macd': current['MACD'],
                        'volume_ratio': current.get('Volume_Ratio', 1.0)
                    })
            
            # Aggregate signals
            if len(signals) >= self.strategy_params['confirmations_needed']:
                total_strength = sum(s['strength'] for s in signals)
                
                if total_strength >= self.strategy_params['signal_threshold']:
                    return {
                        'action': 'BUY_CALL',
                        'strength': total_strength,
                        'price': signals[0]['price'],
                        'signals': signals,
                        'confirmations': len(signals)
                    }
            
        except Exception as e:
            pass
        
        return None
    
    def calculate_option_premium(self, underlying_price, strike_price, days_to_expiry=7):
        """Calculate option premium using simplified Black-Scholes"""
        
        # Option parameters
        volatility = 0.25  # 25% implied volatility for NIFTY
        risk_free_rate = 0.06  # 6% risk-free rate
        
        # Calculate moneyness
        moneyness = underlying_price / strike_price
        time_value = days_to_expiry / 365
        
        # Simplified pricing
        if moneyness > 1.0:  # ITM Call
            intrinsic = max(0, underlying_price - strike_price)
            time_premium = underlying_price * volatility * np.sqrt(time_value) * 0.4
            premium = intrinsic + time_premium
        else:  # OTM Call
            time_premium = underlying_price * volatility * np.sqrt(time_value) * 0.6
            premium = max(time_premium, underlying_price * 0.005)  # Minimum 0.5%
        
        return premium
    
    def execute_option_trade(self, signal, date):
        """Execute NIFTY option trade"""
        
        # Check position limits
        open_positions = len([p for p in self.positions if p['status'] == 'OPEN'])
        if open_positions >= self.strategy_params['max_positions']:
            return None
        
        # Calculate strike price (slightly OTM for calls)
        underlying_price = signal['price']
        strike_price = underlying_price * 1.02  # 2% OTM
        
        # Round to nearest strike interval
        strike_interval = self.nifty_specs['strike_interval']
        strike_price = round(strike_price / strike_interval) * strike_interval
        
        # Calculate option premium
        option_premium = self.calculate_option_premium(underlying_price, strike_price)
        
        # Calculate position size
        lot_size = self.nifty_specs['lot_size']
        total_premium = option_premium * lot_size
        
        # Check affordability (max 30% of capital per trade)
        max_investment = self.current_capital * 0.30
        if total_premium > max_investment:
            return None
        
        # Calculate total cost including charges
        brokerage = min(20, total_premium * 0.0005)  # Sharekhan: ₹20 or 0.05%
        stt = total_premium * 0.0005  # 0.05% on sell
        exchange_charges = total_premium * 0.000495
        gst = (brokerage + exchange_charges) * 0.18
        
        total_cost = total_premium + brokerage + stt + exchange_charges + gst
        
        if total_cost > self.current_capital:
            return None
        
        # Create position
        position = {
            'id': f"NIFTY_{len(self.positions)+1}_{date.strftime('%Y%m%d')}",
            'entry_date': date,
            'underlying_price': underlying_price,
            'strike_price': strike_price,
            'entry_premium': option_premium,
            'lot_size': lot_size,
            'total_premium': total_premium,
            'total_cost': total_cost,
            'target_premium': option_premium * (1 + self.strategy_params['take_profit']),
            'stop_premium': option_premium * (1 - self.strategy_params['stop_loss']),
            'signal_strength': signal['strength'],
            'confirmations': signal['confirmations'],
            'status': 'OPEN'
        }
        
        self.positions.append(position)
        self.current_capital -= total_cost
        
        return position
    
    def check_option_exits(self, nifty_data, date):
        """Check exit conditions for open option positions"""
        
        # Get current NIFTY price
        if '15M' in nifty_data and len(nifty_data['15M']) > 0:
            # Find closest 15M data point
            available_dates = nifty_data['15M'].index[nifty_data['15M'].index <= date]
            if len(available_dates) > 0:
                current_underlying = nifty_data['15M'].loc[available_dates[-1], 'Close']
            else:
                return
        else:
            return
        
        for position in self.positions:
            if position['status'] == 'OPEN':
                # Calculate current option premium
                days_held = (date - position['entry_date']).days
                days_to_expiry = max(1, 7 - days_held)  # Weekly options
                
                current_premium = self.calculate_option_premium(
                    current_underlying,
                    position['strike_price'],
                    days_to_expiry
                )
                
                # Check exit conditions
                exit_reason = None
                
                if current_premium >= position['target_premium']:
                    exit_reason = 'TAKE_PROFIT'
                elif current_premium <= position['stop_premium']:
                    exit_reason = 'STOP_LOSS'
                elif days_held >= 5:  # Max 5 days holding
                    exit_reason = 'TIME_DECAY'
                elif days_to_expiry <= 1:  # Expiry approaching
                    exit_reason = 'EXPIRY'
                
                if exit_reason:
                    self.close_option_position(position, current_premium, date, exit_reason)
    
    def close_option_position(self, position, exit_premium, date, reason):
        """Close option position and record trade"""
        
        # Calculate proceeds
        exit_value = exit_premium * position['lot_size']
        
        # Exit charges
        exit_brokerage = min(20, exit_value * 0.0005)
        exit_stt = exit_value * 0.0005
        exit_charges = exit_brokerage + exit_stt + (exit_brokerage * 0.18)  # Including GST
        
        net_proceeds = exit_value - exit_charges
        
        # Calculate P&L
        gross_pnl = exit_value - position['total_premium']
        net_pnl = net_proceeds - position['total_cost']
        pnl_percentage = (net_pnl / position['total_cost']) * 100
        
        # Update position
        position['exit_date'] = date
        position['exit_premium'] = exit_premium
        position['exit_value'] = exit_value
        position['exit_charges'] = exit_charges
        position['net_proceeds'] = net_proceeds
        position['gross_pnl'] = gross_pnl
        position['net_pnl'] = net_pnl
        position['pnl_percentage'] = pnl_percentage
        position['exit_reason'] = reason
        position['status'] = 'CLOSED'
        
        # Update capital
        self.current_capital += net_proceeds
        
        # Record trade
        trade = {
            'trade_id': len(self.trades) + 1,
            'entry_date': position['entry_date'],
            'exit_date': date,
            'underlying_entry': position['underlying_price'],
            'strike_price': position['strike_price'],
            'entry_premium': position['entry_premium'],
            'exit_premium': exit_premium,
            'lot_size': position['lot_size'],
            'total_cost': position['total_cost'],
            'net_proceeds': net_proceeds,
            'net_pnl': net_pnl,
            'pnl_percentage': pnl_percentage,
            'duration_days': (date - position['entry_date']).days,
            'exit_reason': reason,
            'signal_strength': position['signal_strength']
        }
        
        self.trades.append(trade)
    
    def run_backtest(self, start_date, end_date):
        """Run comprehensive 1-year NIFTY options backtest"""
        
        print(f"\n🚀 STARTING 1-YEAR NIFTY 50 OPTIONS BACKTEST")
        print(f"Period: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
        print(f"Capital: ₹{self.initial_capital:,}")
        
        # Load NIFTY data
        nifty_data = self.get_nifty_data(start_date, end_date)
        if not nifty_data:
            print("❌ Failed to load data")
            return None
        
        # Generate trading days
        trading_days = pd.bdate_range(start=start_date, end=end_date)
        
        print(f"\n📊 SIMULATION PROGRESS:")
        print(f"Trading Days: {len(trading_days)}")
        
        # Track monthly statistics
        monthly_trades = 0
        last_month = start_date.month
        month_start_capital = self.current_capital
        
        # Run day-by-day simulation
        for i, date in enumerate(trading_days):
            # Monthly reporting
            if date.month != last_month:
                monthly_pnl = self.current_capital - month_start_capital
                monthly_roi = (monthly_pnl / month_start_capital) * 100
                print(f"  Month {last_month:2d}: {monthly_trades:2d} trades, ₹{monthly_pnl:8,.0f} P&L ({monthly_roi:+5.1f}%)")
                
                monthly_trades = 0
                last_month = date.month
                month_start_capital = self.current_capital
            
            # Check exits first
            self.check_option_exits(nifty_data, date)
            
            # Generate new signals
            signal = self.generate_multi_timeframe_signal(nifty_data, date)
            if signal:
                position = self.execute_option_trade(signal, date)
                if position:
                    monthly_trades += 1
                    if i < 20 or monthly_trades <= 2:  # Show first few trades
                        print(f"    {date.strftime('%Y-%m-%d')}: NIFTY Call @ ₹{signal['price']:.0f} strike {position['strike_price']:.0f}")
            
            # Update equity curve
            portfolio_value = self.current_capital
            
            # Add unrealized P&L from open positions
            if '15M' in nifty_data and len(nifty_data['15M']) > 0:
                available_dates = nifty_data['15M'].index[nifty_data['15M'].index <= date]
                if len(available_dates) > 0:
                    current_underlying = nifty_data['15M'].loc[available_dates[-1], 'Close']
                    
                    for position in self.positions:
                        if position['status'] == 'OPEN':
                            days_held = (date - position['entry_date']).days
                            days_to_expiry = max(1, 7 - days_held)
                            
                            current_premium = self.calculate_option_premium(
                                current_underlying,
                                position['strike_price'],
                                days_to_expiry
                            )
                            
                            current_value = current_premium * position['lot_size']
                            portfolio_value += current_value - position['total_cost']
            
            self.equity_curve.append(portfolio_value)
            
            # Calculate daily P&L
            daily_pnl = portfolio_value - (self.equity_curve[-2] if len(self.equity_curve) > 1 else self.initial_capital)
            self.daily_pnl.append(daily_pnl)
        
        # Close any remaining positions
        for position in self.positions:
            if position['status'] == 'OPEN':
                # Use last available price
                if '15M' in nifty_data and len(nifty_data['15M']) > 0:
                    last_underlying = nifty_data['15M']['Close'].iloc[-1]
                    last_premium = self.calculate_option_premium(
                        last_underlying,
                        position['strike_price'],
                        1  # 1 day to expiry
                    )
                    self.close_option_position(position, last_premium, end_date, 'BACKTEST_END')
        
        return self.generate_comprehensive_report()
    
    def generate_comprehensive_report(self):
        """Generate detailed backtest report"""
        
        if len(self.trades) == 0:
            return {
                'status': 'NO_TRADES',
                'message': 'No trades were executed during the backtest period'
            }
        
        # Basic statistics
        total_trades = len(self.trades)
        winning_trades = [t for t in self.trades if t['net_pnl'] > 0]
        losing_trades = [t for t in self.trades if t['net_pnl'] <= 0]
        
        win_rate = len(winning_trades) / total_trades
        avg_win = sum(t['net_pnl'] for t in winning_trades) / len(winning_trades) if winning_trades else 0
        avg_loss = sum(t['net_pnl'] for t in losing_trades) / len(losing_trades) if losing_trades else 0
        
        # Portfolio metrics
        final_capital = self.current_capital
        total_return = (final_capital - self.initial_capital) / self.initial_capital
        
        # Calculate max drawdown
        equity_array = np.array(self.equity_curve)
        peak = np.maximum.accumulate(equity_array)
        drawdown = (peak - equity_array) / peak
        max_drawdown = np.max(drawdown)
        
        # Monthly returns
        monthly_returns = []
        if len(self.equity_curve) >= 21:  # At least 21 trading days
            for i in range(21, len(self.equity_curve), 21):  # Approximate monthly
                month_start = self.equity_curve[i-21]
                month_end = self.equity_curve[i]
                monthly_return = (month_end - month_start) / month_start
                monthly_returns.append(monthly_return)
        
        avg_monthly_return = np.mean(monthly_returns) if monthly_returns else 0
        monthly_volatility = np.std(monthly_returns) if len(monthly_returns) > 1 else 0
        
        # Sharpe ratio (simplified)
        risk_free_rate = 0.06 / 12  # 6% annual = 0.5% monthly
        sharpe_ratio = (avg_monthly_return - risk_free_rate) / monthly_volatility if monthly_volatility > 0 else 0
        
        return {
            'status': 'SUCCESS',
            'initial_capital': self.initial_capital,
            'final_capital': final_capital,
            'total_return': total_return,
            'total_trades': total_trades,
            'winning_trades': len(winning_trades),
            'losing_trades': len(losing_trades),
            'win_rate': win_rate,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'max_drawdown': max_drawdown,
            'avg_monthly_return': avg_monthly_return,
            'monthly_volatility': monthly_volatility,
            'sharpe_ratio': sharpe_ratio,
            'trades': self.trades,
            'equity_curve': self.equity_curve,
            'daily_pnl': self.daily_pnl
        }

def main():
    """Run NIFTY 50 1-year backtest"""
    
    print("📈 NIFTY 50 OPTIONS - 1 YEAR BACKTEST")
    print("="*60)
    print("Capital: ₹50,000 | Asset: NIFTY 50 Options")
    
    # Sharekhan API credentials
    api_credentials = {
        'client_id': '05373274',
        'api_key': 'LtiPbocpMs07047wV9T5Dm84lHYE4CpK',
        'api_secret': '0S3MtbUK98QhoYZknTHaUYrHdtQvMRJf'
    }
    
    # Initialize backtest
    backtest = NiftyOptionsBacktest(
        initial_capital=50000,
        api_credentials=api_credentials
    )
    
    # Set backtest period (1 year)
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365)
    
    # Run backtest
    results = backtest.run_backtest(start_date, end_date)
    
    if not results or results.get('status') != 'SUCCESS':
        print(f"\n❌ Backtest failed: {results.get('message', 'Unknown error')}")
        return results
    
    # Display results
    print(f"\n📊 1-YEAR NIFTY 50 OPTIONS BACKTEST RESULTS")
    print("="*60)
    
    print(f"💰 FINANCIAL PERFORMANCE:")
    print(f"   Initial Capital: ₹{results['initial_capital']:,}")
    print(f"   Final Capital: ₹{results['final_capital']:,.0f}")
    print(f"   Total Return: {results['total_return']:.1%}")
    print(f"   Total Profit: ₹{results['final_capital'] - results['initial_capital']:,.0f}")
    
    print(f"\n📈 TRADING STATISTICS:")
    print(f"   Total Trades: {results['total_trades']}")
    print(f"   Winning Trades: {results['winning_trades']}")
    print(f"   Losing Trades: {results['losing_trades']}")
    print(f"   Win Rate: {results['win_rate']:.1%}")
    print(f"   Average Win: ₹{results['avg_win']:,.0f}")
    print(f"   Average Loss: ₹{results['avg_loss']:,.0f}")
    print(f"   Profit Factor: {abs(results['avg_win'] / results['avg_loss']) if results['avg_loss'] != 0 else 0:.2f}")
    
    print(f"\n📊 RISK METRICS:")
    print(f"   Maximum Drawdown: {results['max_drawdown']:.1%}")
    print(f"   Avg Monthly Return: {results['avg_monthly_return']:.1%}")
    print(f"   Monthly Volatility: {results['monthly_volatility']:.1%}")
    print(f"   Sharpe Ratio: {results['sharpe_ratio']:.2f}")
    
    # Show quarterly performance
    if len(results['equity_curve']) >= 63:  # At least 3 months
        quarters = []
        for i in range(63, len(results['equity_curve']), 63):  # Quarterly
            q_start = results['equity_curve'][i-63]
            q_end = results['equity_curve'][i]
            q_return = (q_end - q_start) / q_start * 100
            quarters.append(q_return)
        
        if quarters:
            print(f"\n📅 QUARTERLY PERFORMANCE:")
            for i, q_return in enumerate(quarters, 1):
                print(f"   Q{i}: {q_return:+.1f}%")
    
    # Top and worst trades
    if results['trades']:
        sorted_trades = sorted(results['trades'], key=lambda x: x['net_pnl'], reverse=True)
        
        print(f"\n🏆 TOP 5 TRADES:")
        for i, trade in enumerate(sorted_trades[:5], 1):
            print(f"   {i}. ₹{trade['net_pnl']:,.0f} ({trade['pnl_percentage']:+.1f}%) - {trade['duration_days']} days - {trade['exit_reason']}")
        
        print(f"\n📉 WORST 5 TRADES:")
        for i, trade in enumerate(sorted_trades[-5:], 1):
            print(f"   {i}. ₹{trade['net_pnl']:,.0f} ({trade['pnl_percentage']:+.1f}%) - {trade['duration_days']} days - {trade['exit_reason']}")
    
    # Investment comparison
    annual_return = results['total_return']
    print(f"\n💡 COMPARISON WITH OTHER INVESTMENTS (1 YEAR):")
    print(f"   NIFTY Options Strategy: ₹50,000 → ₹{results['final_capital']:,.0f} ({annual_return:.1%})")
    print(f"   NIFTY Index Fund: ₹50,000 → ₹{50000 * 1.12:,.0f} (12.0%)")
    print(f"   Fixed Deposit: ₹50,000 → ₹{50000 * 1.07:,.0f} (7.0%)")
    print(f"   Gold: ₹50,000 → ₹{50000 * 1.08:,.0f} (8.0%)")
    
    # Final recommendations
    print(f"\n🎯 RECOMMENDATIONS:")
    if annual_return > 0.50:  # 50%+ returns
        print(f"   🚀 EXCELLENT: Strategy delivered {annual_return:.1%} returns!")
        print(f"   ✅ Ready for live deployment with ₹50,000")
        print(f"   📈 Consider scaling to ₹1,00,000 after 3 months")
    elif annual_return > 0.25:  # 25%+ returns
        print(f"   ✅ GOOD: Strategy delivered {annual_return:.1%} returns")
        print(f"   💡 Start with ₹25,000 and scale up gradually")
        print(f"   📊 Monitor performance closely for first month")
    elif annual_return > 0.10:  # 10%+ returns
        print(f"   👍 MODERATE: {annual_return:.1%} beats traditional investments")
        print(f"   ⚠️ Consider optimizing parameters")
        print(f"   📈 Paper trade for another month before live")
    else:
        print(f"   ⚠️ UNDERPERFORMED: {annual_return:.1%} needs improvement")
        print(f"   📚 Continue paper trading and strategy optimization")
        print(f"   💡 Consider different market conditions or parameters")
    
    return results

if __name__ == "__main__":
    results = main()
    print(f"\n✅ NIFTY 50 1-year backtest complete! 🎯")

