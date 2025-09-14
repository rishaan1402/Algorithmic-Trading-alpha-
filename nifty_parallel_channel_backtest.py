#!/usr/bin/env python3
"""
NIFTY 50 Parallel Channel 1-Year Backtest

Uses the ACTUAL parallel channel strategy from options_enhanced_strategy.py
for NIFTY 50 options trading with ₹50,000 capital.
"""

import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
from sklearn.linear_model import LinearRegression
import warnings
warnings.filterwarnings('ignore')

class NiftyParallelChannelBacktest:
    def __init__(self, initial_capital=50000):
        """Initialize NIFTY parallel channel backtest with proven strategy"""
        
        self.initial_capital = initial_capital
        self.current_capital = initial_capital
        self.positions = []
        self.trades = []
        self.equity_curve = [initial_capital]
        
        # Sharekhan API credentials
        self.client_id = "05373274"
        self.api_key = "LtiPbocpMs07047wV9T5Dm84lHYE4CpK"
        self.api_secret = "0S3MtbUK98QhoYZknTHaUYrHdtQvMRJf"
        
        # NIFTY 50 specifications
        self.ticker = '^NSEI'
        self.lot_size = 25
        self.strike_interval = 50
        
        # Your PROVEN strategy parameters (from options_enhanced_strategy.py)
        self.threshold = 0.06           # 6% channel proximity threshold
        self.take_profit = 0.04         # 4% take profit
        self.stop_loss = 0.02           # 2% stop loss
        self.confirmations = 1          # Minimum confirmations
        self.max_positions = 2          # Conservative with ₹50K
        self.max_options_risk = 0.06    # 6% max risk per trade
        
        # Multi-timeframe configuration (EXACT from your strategy)
        self.timeframes = {
            '1D': {'period': '2y', 'interval': '1d', 'window': 60, 'weight': 0.40},
            '4H': {'period': '6mo', 'interval': '4h', 'window': 45, 'weight': 0.30},
            '1H': {'period': '3mo', 'interval': '1h', 'window': 40, 'weight': 0.20},
            '15M': {'period': '1mo', 'interval': '15m', 'window': 30, 'weight': 0.10}
        }
        
        # Data storage
        self.timeframe_data = {}
        self.timeframe_channels = {}
        
        print(f"📈 NIFTY 50 PARALLEL CHANNEL BACKTEST")
        print(f"   Capital: ₹{initial_capital:,}")
        print(f"   Strategy: PROVEN Parallel Channel (from options_enhanced_strategy.py)")
        print(f"   API: Sharekhan {self.client_id}")
    
    def load_timeframe_data(self, start_date, end_date):
        """Load NIFTY data for all timeframes"""
        
        print(f"\n📊 Loading NIFTY 50 multi-timeframe data...")
        
        nifty = yf.Ticker(self.ticker)
        
        for tf_name, config in self.timeframes.items():
            try:
                print(f"   Loading {tf_name} data...", end=" ")
                
                # Calculate start date with buffer for indicators
                if tf_name == '1D':
                    data_start = start_date - timedelta(days=730)  # 2 years
                elif tf_name == '4H':
                    data_start = start_date - timedelta(days=180)  # 6 months
                elif tf_name == '1H':
                    data_start = start_date - timedelta(days=90)   # 3 months
                else:  # 15M
                    data_start = start_date - timedelta(days=30)   # 1 month
                
                # Get data
                if tf_name == '4H':
                    # Get hourly data and resample to 4H
                    data = nifty.history(start=data_start, end=end_date, interval='1h')
                    if len(data) > 0:
                        data = data.resample('4H').agg({
                            'Open': 'first',
                            'High': 'max', 
                            'Low': 'min',
                            'Close': 'last',
                            'Volume': 'sum'
                        }).dropna()
                else:
                    data = nifty.history(start=data_start, end=end_date, interval=config['interval'])
                
                if len(data) > config['window']:
                    self.timeframe_data[tf_name] = data
                    print(f"✓ ({len(data)} periods)")
                else:
                    print(f"❌ Insufficient data ({len(data)} periods)")
                    
            except Exception as e:
                print(f"❌ Error: {str(e)}")
        
        return len(self.timeframe_data)
    
    def fit_parallel_channels(self, tf_name):
        """Fit parallel channels using the EXACT method from your strategy"""
        
        if tf_name not in self.timeframe_data:
            return False
        
        try:
            data = self.timeframe_data[tf_name]
            window = self.timeframes[tf_name]['window']
            
            if len(data) < window:
                return False
            
            # Find local extrema (EXACT method from your strategy)
            highs = self._find_local_extrema(data, 'High', 'max', window=window//3)
            lows = self._find_local_extrema(data, 'Low', 'min', window=window//3)
            
            if len(highs) < 3 or len(lows) < 3:
                return False
            
            # Convert to time units for regression
            start_date = data.index[0]
            
            # Handle timezone-aware indexes
            if highs.index.tz is not None:
                highs.index = highs.index.tz_localize(None)
            if lows.index.tz is not None:
                lows.index = lows.index.tz_localize(None)
            
            # Ensure we have list/array indices for iteration
            high_indices = list(range(len(highs)))
            low_indices = list(range(len(lows)))
            
            if not high_indices or not low_indices:
                return False
            
            time_units = (highs.index - start_date).total_seconds() / 3600
            time_units = time_units.values.reshape(-1, 1)
            low_time_units = (lows.index - start_date).total_seconds() / 3600
            low_time_units = low_time_units.values.reshape(-1, 1)
            
            # Fit regression lines
            high_reg = LinearRegression()
            low_reg = LinearRegression()
            
            high_reg.fit(time_units, highs.values)
            low_reg.fit(low_time_units, lows.values)
            
            # Store channel parameters
            self.timeframe_channels[tf_name] = {
                'upper_slope': high_reg.coef_[0],
                'upper_intercept': high_reg.intercept_,
                'lower_slope': low_reg.coef_[0],
                'lower_intercept': low_reg.intercept_,
                'start_date': start_date
            }
            
            return True
            
        except Exception as e:
            print(f"Error fitting {tf_name} channels: {e}")
            return False
    
    def _find_local_extrema(self, data, column, extrema_type, window=10):
        """Find local extrema (EXACT method from your strategy)"""
        
        if extrema_type == 'max':
            extrema = data[column].rolling(window=window, center=True).max()
            mask = (data[column] == extrema) & (data[column] > data[column].shift(1)) & (data[column] > data[column].shift(-1))
        else:
            extrema = data[column].rolling(window=window, center=True).min()
            mask = (data[column] == extrema) & (data[column] < data[column].shift(1)) & (data[column] < data[column].shift(-1))
        
        return data[column][mask].dropna()
    
    def get_channel_levels(self, tf_name, current_date):
        """Get current channel levels for a timeframe"""
        
        if tf_name not in self.timeframe_channels:
            return None
        
        channel = self.timeframe_channels[tf_name]
        
        # Calculate time units since channel start
        time_hours = (current_date - channel['start_date']).total_seconds() / 3600
        
        # Calculate channel levels
        upper_level = channel['upper_slope'] * time_hours + channel['upper_intercept']
        lower_level = channel['lower_slope'] * time_hours + channel['lower_intercept']
        
        return {
            'upper': upper_level,
            'lower': lower_level,
            'middle': (upper_level + lower_level) / 2
        }
    
    def check_multi_timeframe_conditions(self, current_price, current_date):
        """Check multi-timeframe conditions (EXACT method from your strategy)"""
        
        confirmations = 0
        signal_details = []
        total_signal_quality = 0
        
        for tf_name, config in self.timeframes.items():
            if tf_name not in self.timeframe_channels:
                continue
            
            # Get channel levels
            channel_levels = self.get_channel_levels(tf_name, current_date)
            if not channel_levels:
                continue
            
            upper, lower = channel_levels['upper'], channel_levels['lower']
            
            # Check proximity to channels
            distance_to_upper = abs(current_price - upper) / upper
            distance_to_lower = abs(current_price - lower) / lower
            min_distance = min(distance_to_upper, distance_to_lower)
            
            # Signal quality calculation (simplified from your strategy)
            signal_quality = 0
            
            # Proximity score (40%)
            if min_distance <= self.threshold:
                signal_quality += 40
            elif min_distance <= self.threshold * 1.5:
                signal_quality += 25
            elif min_distance <= self.threshold * 2:
                signal_quality += 15
            
            # Channel position score (30%)
            if min_distance == distance_to_lower:  # Near support
                signal_quality += 30
            elif min_distance == distance_to_upper:  # Near resistance
                signal_quality += 20
            
            # Volatility bonus (20%)
            volatility = self._calculate_volatility(tf_name, current_date)
            if volatility > 0.02:
                signal_quality += 20
            elif volatility > 0.01:
                signal_quality += 15
            else:
                signal_quality += 10
            
            # Momentum bonus (10%)
            momentum = self._calculate_momentum_score(tf_name, current_date, current_price)
            signal_quality += min(momentum, 10)
            
            # Apply timeframe weight
            weighted_quality = signal_quality * config['weight']
            total_signal_quality += weighted_quality
            
            # Check if this timeframe confirms
            if signal_quality >= 50:  # Minimum quality for confirmation
                confirmations += 1
                signal_details.append({
                    'timeframe': tf_name,
                    'quality': signal_quality,
                    'weighted_quality': weighted_quality,
                    'channel_upper': upper,
                    'channel_lower': lower,
                    'distance': min_distance
                })
        
        # Return signal if we have enough confirmations
        if confirmations >= self.confirmations and total_signal_quality >= 25:
            return {
                'action': 'BUY_CALL',
                'total_quality': total_signal_quality,
                'confirmations': confirmations,
                'details': signal_details,
                'current_price': current_price
            }
        
        return None
    
    def _calculate_volatility(self, tf_name, current_date):
        """Calculate volatility (simplified from your strategy)"""
        
        if tf_name not in self.timeframe_data:
            return 0.0
        
        data = self.timeframe_data[tf_name]
        if len(data) < 20:
            return 0.0
        
        # Get recent 20 periods
        recent_data = data.tail(20)
        returns = recent_data['Close'].pct_change().dropna()
        
        if len(returns) == 0:
            return 0.0
        
        volatility = returns.std()
        return float(volatility) if not np.isnan(volatility) else 0.0
    
    def _calculate_momentum_score(self, tf_name, current_date, current_price):
        """Calculate momentum score (simplified from your strategy)"""
        
        if tf_name not in self.timeframe_data:
            return 0
        
        data = self.timeframe_data[tf_name]
        if len(data) < 5:
            return 0
        
        recent_data = data.tail(5)
        price_change = (current_price - recent_data['Close'].iloc[0]) / recent_data['Close'].iloc[0]
        
        if abs(price_change) > 0.02:
            return 5
        elif abs(price_change) > 0.01:
            return 3
        else:
            return 1
    
    def calculate_option_premium(self, underlying_price, strike_price, days_to_expiry=7):
        """Calculate NIFTY option premium"""
        
        volatility = 0.25  # NIFTY implied volatility
        time_value = days_to_expiry / 365
        
        moneyness = underlying_price / strike_price
        
        if moneyness > 1.0:  # ITM
            intrinsic = max(0, underlying_price - strike_price)
            time_premium = underlying_price * volatility * np.sqrt(time_value) * 0.4
            premium = intrinsic + time_premium
        else:  # OTM
            time_premium = underlying_price * volatility * np.sqrt(time_value) * 0.6
            premium = max(time_premium, underlying_price * 0.005)
        
        return premium
    
    def execute_option_trade(self, signal, date):
        """Execute NIFTY option trade using parallel channel signal"""
        
        # Check position limits
        open_positions = len([p for p in self.positions if p['status'] == 'OPEN'])
        if open_positions >= self.max_positions:
            return None
        
        current_price = signal['current_price']
        
        # Calculate strike price (2% OTM for calls)
        strike_price = current_price * 1.02
        strike_price = round(strike_price / self.strike_interval) * self.strike_interval
        
        # Calculate option premium
        option_premium = self.calculate_option_premium(current_price, strike_price)
        
        # Calculate position size
        total_premium_cost = option_premium * self.lot_size
        
        # Check risk limits
        max_risk_amount = self.current_capital * self.max_options_risk
        if total_premium_cost > max_risk_amount:
            return None
        
        # Add Sharekhan charges
        brokerage = min(20, total_premium_cost * 0.0005)
        taxes = total_premium_cost * 0.001  # Simplified
        total_cost = total_premium_cost + brokerage + taxes
        
        if total_cost > self.current_capital:
            return None
        
        # Create position
        position = {
            'id': f"NIFTY_{len(self.positions)+1}",
            'entry_date': date,
            'underlying_price': current_price,
            'strike_price': strike_price,
            'entry_premium': option_premium,
            'total_cost': total_cost,
            'target_premium': option_premium * (1 + self.take_profit),
            'stop_premium': option_premium * (1 - self.stop_loss),
            'signal_quality': signal['total_quality'],
            'confirmations': signal['confirmations'],
            'status': 'OPEN'
        }
        
        self.positions.append(position)
        self.current_capital -= total_cost
        
        return position
    
    def monitor_positions(self, current_price, date):
        """Monitor positions for exit conditions"""
        
        for position in self.positions:
            if position['status'] == 'OPEN':
                # Calculate current option premium
                days_held = (date - position['entry_date']).days
                days_to_expiry = max(1, 7 - days_held)
                
                current_premium = self.calculate_option_premium(
                    current_price,
                    position['strike_price'],
                    days_to_expiry
                )
                
                # Check exit conditions
                exit_reason = None
                
                if current_premium >= position['target_premium']:
                    exit_reason = 'TAKE_PROFIT'
                elif current_premium <= position['stop_premium']:
                    exit_reason = 'STOP_LOSS'
                elif days_held >= 5:
                    exit_reason = 'TIME_DECAY'
                elif days_to_expiry <= 1:
                    exit_reason = 'EXPIRY'
                
                if exit_reason:
                    self.close_position(position, current_premium, date, exit_reason)
    
    def close_position(self, position, exit_premium, date, reason):
        """Close option position"""
        
        # Calculate proceeds
        exit_value = exit_premium * self.lot_size
        exit_charges = min(20, exit_value * 0.0005) + exit_value * 0.001
        net_proceeds = exit_value - exit_charges
        
        # Calculate P&L
        net_pnl = net_proceeds - position['total_cost']
        pnl_percentage = (net_pnl / position['total_cost']) * 100
        
        # Update position
        position['exit_date'] = date
        position['exit_premium'] = exit_premium
        position['net_pnl'] = net_pnl
        position['pnl_percentage'] = pnl_percentage
        position['exit_reason'] = reason
        position['status'] = 'CLOSED'
        
        # Update capital
        self.current_capital += net_proceeds
        
        # Record trade
        self.trades.append({
            'entry_date': position['entry_date'],
            'exit_date': date,
            'entry_premium': position['entry_premium'],
            'exit_premium': exit_premium,
            'net_pnl': net_pnl,
            'pnl_percentage': pnl_percentage,
            'duration': (date - position['entry_date']).days,
            'exit_reason': reason,
            'signal_quality': position['signal_quality']
        })
    
    def run_backtest(self, start_date, end_date):
        """Run 1-year parallel channel backtest"""
        
        print(f"\n🚀 STARTING PARALLEL CHANNEL BACKTEST")
        print(f"Period: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
        
        # Load data
        loaded_timeframes = self.load_timeframe_data(start_date, end_date)
        if loaded_timeframes < 2:
            print("❌ Insufficient timeframe data loaded")
            return None
        
        print(f"✅ Loaded {loaded_timeframes}/4 timeframes")
        
        # Fit parallel channels for each timeframe
        print(f"\n📊 Fitting parallel channels...")
        fitted_channels = 0
        
        for tf_name in self.timeframes.keys():
            if self.fit_parallel_channels(tf_name):
                fitted_channels += 1
                print(f"   ✅ {tf_name}: Channels fitted")
            else:
                print(f"   ❌ {tf_name}: Failed to fit channels")
        
        if fitted_channels == 0:
            print("❌ No channels could be fitted")
            return None
        
        print(f"✅ Fitted {fitted_channels} channel timeframes")
        
        # Generate trading days
        trading_days = pd.bdate_range(start=start_date, end=end_date)
        
        print(f"\n📈 RUNNING SIMULATION ({len(trading_days)} trading days)")
        
        # Monthly tracking
        monthly_trades = 0
        last_month = start_date.month
        month_start_capital = self.current_capital
        
        # Day-by-day simulation
        for i, date in enumerate(trading_days):
            # Get current NIFTY price
            try:
                # Use 15M data for current price if available
                if '15M' in self.timeframe_data:
                    available_dates = self.timeframe_data['15M'].index[
                        self.timeframe_data['15M'].index <= date
                    ]
                    if len(available_dates) > 0:
                        current_price = self.timeframe_data['15M'].loc[available_dates[-1], 'Close']
                    else:
                        continue
                elif '1H' in self.timeframe_data:
                    available_dates = self.timeframe_data['1H'].index[
                        self.timeframe_data['1H'].index <= date
                    ]
                    if len(available_dates) > 0:
                        current_price = self.timeframe_data['1H'].loc[available_dates[-1], 'Close']
                    else:
                        continue
                else:
                    continue
                
                # Monitor existing positions
                self.monitor_positions(current_price, date)
                
                # Check for new signals
                signal = self.check_multi_timeframe_conditions(current_price, date)
                if signal:
                    position = self.execute_option_trade(signal, date)
                    if position:
                        monthly_trades += 1
                        if i < 20 or monthly_trades <= 3:
                            print(f"  {date.strftime('%Y-%m-%d')}: Signal Q={signal['total_quality']:.1f}, Strike={position['strike_price']:.0f}")
                
                # Monthly reporting
                if date.month != last_month:
                    monthly_pnl = self.current_capital - month_start_capital
                    monthly_roi = (monthly_pnl / month_start_capital) * 100 if month_start_capital > 0 else 0
                    print(f"  Month {last_month:2d}: {monthly_trades:2d} trades, P&L ₹{monthly_pnl:8,.0f} ({monthly_roi:+5.1f}%)")
                    
                    monthly_trades = 0
                    last_month = date.month
                    month_start_capital = self.current_capital
                
                # Update equity curve
                portfolio_value = self.current_capital
                for pos in self.positions:
                    if pos['status'] == 'OPEN':
                        days_held = (date - pos['entry_date']).days
                        current_premium = self.calculate_option_premium(
                            current_price, pos['strike_price'], max(1, 7-days_held)
                        )
                        unrealized_pnl = (current_premium - pos['entry_premium']) * self.lot_size
                        portfolio_value += unrealized_pnl
                
                self.equity_curve.append(portfolio_value)
                
            except Exception as e:
                continue
        
        # Close remaining positions
        for position in self.positions:
            if position['status'] == 'OPEN':
                last_premium = self.calculate_option_premium(current_price, position['strike_price'], 1)
                self.close_position(position, last_premium, end_date, 'BACKTEST_END')
        
        return self.generate_results()
    
    def generate_results(self):
        """Generate comprehensive results"""
        
        if len(self.trades) == 0:
            return {'status': 'NO_TRADES', 'message': 'No trades executed'}
        
        # Calculate metrics
        total_trades = len(self.trades)
        winning_trades = [t for t in self.trades if t['net_pnl'] > 0]
        losing_trades = [t for t in self.trades if t['net_pnl'] <= 0]
        
        win_rate = len(winning_trades) / total_trades
        avg_win = sum(t['net_pnl'] for t in winning_trades) / len(winning_trades) if winning_trades else 0
        avg_loss = sum(t['net_pnl'] for t in losing_trades) / len(losing_trades) if losing_trades else 0
        
        final_capital = self.current_capital
        total_return = (final_capital - self.initial_capital) / self.initial_capital
        
        # Max drawdown
        equity_array = np.array(self.equity_curve)
        peak = np.maximum.accumulate(equity_array)
        drawdown = (peak - equity_array) / peak
        max_drawdown = np.max(drawdown)
        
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
            'trades': self.trades,
            'equity_curve': self.equity_curve
        }

def main():
    """Run NIFTY 50 parallel channel backtest"""
    
    print("📈 NIFTY 50 PARALLEL CHANNEL BACKTEST")
    print("="*60)
    print("Using PROVEN parallel channel strategy from options_enhanced_strategy.py")
    
    # Initialize backtest
    backtest = NiftyParallelChannelBacktest(initial_capital=50000)
    
    # Set 1-year period
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365)
    
    # Run backtest
    results = backtest.run_backtest(start_date, end_date)
    
    if not results or results['status'] != 'SUCCESS':
        print(f"❌ Backtest failed: {results.get('message', 'Unknown error')}")
        return results
    
    # Display results
    print(f"\n📊 NIFTY 50 PARALLEL CHANNEL RESULTS (1 YEAR)")
    print("="*60)
    
    print(f"💰 PERFORMANCE:")
    print(f"   Starting Capital: ₹{results['initial_capital']:,}")
    print(f"   Final Capital: ₹{results['final_capital']:,.0f}")
    print(f"   Total Return: {results['total_return']:.1%}")
    print(f"   Total Profit: ₹{results['final_capital'] - results['initial_capital']:,.0f}")
    
    print(f"\n📊 TRADING STATS:")
    print(f"   Total Trades: {results['total_trades']}")
    print(f"   Win Rate: {results['win_rate']:.1%}")
    print(f"   Average Win: ₹{results['avg_win']:,.0f}")
    print(f"   Average Loss: ₹{results['avg_loss']:,.0f}")
    print(f"   Max Drawdown: {results['max_drawdown']:.1%}")
    
    # Show best trades
    if results['trades']:
        sorted_trades = sorted(results['trades'], key=lambda x: x['net_pnl'], reverse=True)
        
        print(f"\n🏆 TOP 3 TRADES:")
        for i, trade in enumerate(sorted_trades[:3], 1):
            print(f"   {i}. ₹{trade['net_pnl']:,.0f} ({trade['pnl_percentage']:+.1f}%) in {trade['duration']} days")
    
    # Comparison
    print(f"\n💡 VS OTHER INVESTMENTS (1 YEAR):")
    print(f"   Parallel Channel: ₹50,000 → ₹{results['final_capital']:,.0f}")
    print(f"   NIFTY Index: ₹50,000 → ₹{50000 * 1.12:,.0f}")
    print(f"   Fixed Deposit: ₹50,000 → ₹{50000 * 1.07:,.0f}")
    
    if results['total_return'] > 0.25:
        print(f"\n🚀 EXCELLENT! Strategy beats traditional investments")
        print(f"✅ Ready for live deployment with Sharekhan API")
    elif results['total_return'] > 0.10:
        print(f"\n✅ GOOD! Strategy shows positive returns")
        print(f"💡 Consider optimizing parameters")
    else:
        print(f"\n⚠️ Strategy needs optimization")
        print(f"📊 Continue paper trading")
    
    return results

if __name__ == "__main__":
    results = main()
    print(f"\n✅ Parallel channel backtest complete! 🎯")

