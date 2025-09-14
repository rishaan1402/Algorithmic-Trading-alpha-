#!/usr/bin/env python3
"""
ULTRA-AGGRESSIVE Crypto & Forex Strategy

Adapts the successful options strategy for cryptocurrency and forex markets
with enhanced volatility handling and 24/7 trading capabilities.
"""

import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

class CryptoForexStrategy:
    """
    ULTRA-AGGRESSIVE Strategy for Crypto & Forex Markets
    
    Key Adaptations for Crypto/Forex:
    - 24/7 market handling
    - Higher volatility parameters
    - No options (spot trading focus)
    - Leverage-based position sizing
    - Cross-market correlation analysis
    """
    
    def __init__(self, asset_type='crypto', leverage=5.0, threshold=0.008):
        """
        Initialize Crypto/Forex Strategy
        
        Args:
            asset_type (str): 'crypto' or 'forex'
            leverage (float): Trading leverage (1-100x)
            threshold (float): Ultra-low threshold for 24/7 markets
        """
        self.asset_type = asset_type
        self.leverage = leverage
        self.threshold = threshold
        
        # 24/7 Market Configuration
        self.market_config = {
            'trading_hours': '24/7' if asset_type == 'crypto' else '24/5',
            'volatility_multiplier': 3.0 if asset_type == 'crypto' else 2.0,
            'max_leverage': 100 if asset_type == 'crypto' else 50,
            'min_position_hold': '15m',  # Minimum holding period
            'max_position_hold': '4h'    # Maximum holding period for aggressive
        }
        
        # Crypto Assets (High Volatility)
        self.crypto_assets = {
            'BTC-USD': {'symbol': 'BTC-USD', 'volatility': 'EXTREME', 'liquidity': 'EXCELLENT'},
            'ETH-USD': {'symbol': 'ETH-USD', 'volatility': 'VERY_HIGH', 'liquidity': 'EXCELLENT'},
            'BNB-USD': {'symbol': 'BNB-USD', 'volatility': 'HIGH', 'liquidity': 'GOOD'},
            'ADA-USD': {'symbol': 'ADA-USD', 'volatility': 'VERY_HIGH', 'liquidity': 'GOOD'},
            'SOL-USD': {'symbol': 'SOL-USD', 'volatility': 'EXTREME', 'liquidity': 'GOOD'},
            'DOGE-USD': {'symbol': 'DOGE-USD', 'volatility': 'EXTREME', 'liquidity': 'FAIR'},
            'MATIC-USD': {'symbol': 'MATIC-USD', 'volatility': 'HIGH', 'liquidity': 'GOOD'},
            'DOT-USD': {'symbol': 'DOT-USD', 'volatility': 'HIGH', 'liquidity': 'FAIR'}
        }
        
        # Forex Pairs (24/5 Trading)
        self.forex_pairs = {
            'EURUSD=X': {'symbol': 'EURUSD=X', 'volatility': 'MEDIUM', 'liquidity': 'EXCELLENT'},
            'GBPUSD=X': {'symbol': 'GBPUSD=X', 'volatility': 'HIGH', 'liquidity': 'EXCELLENT'},
            'USDJPY=X': {'symbol': 'USDJPY=X', 'volatility': 'MEDIUM', 'liquidity': 'EXCELLENT'},
            'USDCHF=X': {'symbol': 'USDCHF=X', 'volatility': 'MEDIUM', 'liquidity': 'GOOD'},
            'AUDUSD=X': {'symbol': 'AUDUSD=X', 'volatility': 'HIGH', 'liquidity': 'GOOD'},
            'USDCAD=X': {'symbol': 'USDCAD=X', 'volatility': 'MEDIUM', 'liquidity': 'GOOD'},
            'NZDUSD=X': {'symbol': 'NZDUSD=X', 'volatility': 'HIGH', 'liquidity': 'FAIR'},
            'EURGBP=X': {'symbol': 'EURGBP=X', 'volatility': 'MEDIUM', 'liquidity': 'GOOD'}
        }
        
        # Performance tracking
        self.trades = []
        self.initial_capital = 10000.0
        self.portfolio_value = self.initial_capital
        self.open_positions = []
        
        # AGGRESSIVE parameters for 24/7 markets
        self.aggressive_params = {
            'take_profit': 0.03,          # 3% quick profits (vs 5% stocks)
            'stop_loss': 0.02,            # 2% tight stops (vs 3% stocks)
            'max_concurrent_positions': 10, # More positions for 24/7
            'position_size_pct': 0.15,    # 15% per position with leverage
            'volatility_threshold': 0.05,  # 5% volatility trigger
            'momentum_threshold': 0.02,    # 2% momentum trigger
            'breakout_threshold': 0.025    # 2.5% breakout trigger
        }
        
        print(f"🚀 {asset_type.upper()} ULTRA-AGGRESSIVE Strategy Initialized")
        print(f"   Market Type: {self.market_config['trading_hours']}")
        print(f"   Leverage: {self.leverage}x")
        print(f"   Threshold: {self.threshold:.1%}")
        print(f"   Volatility Multiplier: {self.market_config['volatility_multiplier']}x")
    
    def load_crypto_data(self, symbol, period='6mo', interval='1h'):
        """Load cryptocurrency data with 24/7 handling"""
        
        print(f"📊 Loading {symbol} crypto data...")
        
        try:
            # Download crypto data
            data = yf.download(symbol, period=period, interval=interval, progress=False)
            
            if data.empty:
                print(f"❌ No data for {symbol}")
                return None
            
            # Flatten columns if needed
            if isinstance(data.columns, pd.MultiIndex):
                data.columns = [col[0] for col in data.columns]
            
            # Add crypto-specific indicators
            data = self.add_crypto_indicators(data)
            
            print(f"✅ Loaded {len(data)} bars for {symbol}")
            print(f"   Price Range: ${data['Low'].min():.2f} - ${data['High'].max():.2f}")
            print(f"   24/7 Trading: Continuous data")
            
            return data
            
        except Exception as e:
            print(f"❌ Error loading {symbol}: {e}")
            return None
    
    def load_forex_data(self, symbol, period='6mo', interval='1h'):
        """Load forex data with session handling"""
        
        print(f"📊 Loading {symbol} forex data...")
        
        try:
            # Download forex data
            data = yf.download(symbol, period=period, interval=interval, progress=False)
            
            if data.empty:
                print(f"❌ No data for {symbol}")
                return None
            
            # Flatten columns if needed
            if isinstance(data.columns, pd.MultiIndex):
                data.columns = [col[0] for col in data.columns]
            
            # Add forex-specific indicators
            data = self.add_forex_indicators(data)
            
            # Filter trading hours (24/5 - exclude weekends)
            data = data[data.index.weekday < 5]  # Monday=0, Sunday=6
            
            print(f"✅ Loaded {len(data)} bars for {symbol}")
            print(f"   Price Range: {data['Low'].min():.5f} - {data['High'].max():.5f}")
            print(f"   24/5 Trading: Weekdays only")
            
            return data
            
        except Exception as e:
            print(f"❌ Error loading {symbol}: {e}")
            return None
    
    def add_crypto_indicators(self, df):
        """Add crypto-specific technical indicators"""
        
        # Fast-moving indicators for high volatility
        df['SMA_10'] = df['Close'].rolling(window=10).mean()
        df['SMA_20'] = df['Close'].rolling(window=20).mean()
        df['EMA_12'] = df['Close'].ewm(span=12).mean()
        df['EMA_26'] = df['Close'].ewm(span=26).mean()
        
        # Volatility indicators
        df['ATR'] = self.calculate_atr(df, period=14)
        df['Volatility'] = df['Close'].pct_change().rolling(window=24).std()
        
        # Momentum indicators
        df['RSI'] = self.calculate_rsi(df['Close'], period=14)
        df['MACD'] = df['EMA_12'] - df['EMA_26']
        df['MACD_Signal'] = df['MACD'].ewm(span=9).mean()
        
        # Volume indicators (crypto-specific)
        df['Volume_SMA'] = df['Volume'].rolling(window=20).mean()
        df['Volume_Ratio'] = df['Volume'] / df['Volume_SMA']
        
        # Bollinger Bands
        bb_period = 20
        df['BB_Middle'] = df['Close'].rolling(window=bb_period).mean()
        bb_std = df['Close'].rolling(window=bb_period).std()
        df['BB_Upper'] = df['BB_Middle'] + (bb_std * 2)
        df['BB_Lower'] = df['BB_Middle'] - (bb_std * 2)
        
        return df
    
    def add_forex_indicators(self, df):
        """Add forex-specific technical indicators"""
        
        # Forex-optimized indicators
        df['SMA_20'] = df['Close'].rolling(window=20).mean()
        df['SMA_50'] = df['Close'].rolling(window=50).mean()
        df['EMA_12'] = df['Close'].ewm(span=12).mean()
        df['EMA_26'] = df['Close'].ewm(span=26).mean()
        
        # Currency-specific volatility
        df['ATR'] = self.calculate_atr(df, period=14)
        df['True_Range_Pct'] = df['ATR'] / df['Close']
        
        # Momentum for currency pairs
        df['RSI'] = self.calculate_rsi(df['Close'], period=14)
        df['MACD'] = df['EMA_12'] - df['EMA_26']
        df['MACD_Signal'] = df['MACD'].ewm(span=9).mean()
        
        # Support/Resistance levels
        df['Resistance'] = df['High'].rolling(window=20).max()
        df['Support'] = df['Low'].rolling(window=20).min()
        
        return df
    
    def calculate_atr(self, df, period=14):
        """Calculate Average True Range"""
        high_low = df['High'] - df['Low']
        high_close_prev = np.abs(df['High'] - df['Close'].shift())
        low_close_prev = np.abs(df['Low'] - df['Close'].shift())
        
        true_range = np.maximum(high_low, np.maximum(high_close_prev, low_close_prev))
        atr = true_range.rolling(window=period).mean()
        
        return atr
    
    def calculate_rsi(self, prices, period=14):
        """Calculate RSI"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    def find_crypto_signals(self, df):
        """Find trading signals for crypto markets"""
        
        if len(df) < 50:
            return []
        
        signals = []
        latest = df.iloc[-1]
        
        # CRYPTO SIGNAL 1: Volatility Breakout
        if latest['Volatility'] > df['Volatility'].rolling(50).mean().iloc[-1] * 2:
            if latest['Close'] > latest['SMA_20']:
                signals.append({
                    'type': 'LONG',
                    'reason': 'volatility_breakout_bullish',
                    'strength': 85,
                    'entry_price': latest['Close'],
                    'target': latest['Close'] * 1.03,  # 3% target
                    'stop': latest['Close'] * 0.98     # 2% stop
                })
            else:
                signals.append({
                    'type': 'SHORT', 
                    'reason': 'volatility_breakout_bearish',
                    'strength': 85,
                    'entry_price': latest['Close'],
                    'target': latest['Close'] * 0.97,  # 3% target
                    'stop': latest['Close'] * 1.02     # 2% stop
                })
        
        # CRYPTO SIGNAL 2: RSI Extreme + Volume
        if latest['RSI'] < 25 and latest['Volume_Ratio'] > 1.5:
            signals.append({
                'type': 'LONG',
                'reason': 'rsi_oversold_volume',
                'strength': 80,
                'entry_price': latest['Close'],
                'target': latest['Close'] * 1.04,  # 4% target
                'stop': latest['Close'] * 0.98     # 2% stop
            })
        elif latest['RSI'] > 75 and latest['Volume_Ratio'] > 1.5:
            signals.append({
                'type': 'SHORT',
                'reason': 'rsi_overbought_volume', 
                'strength': 80,
                'entry_price': latest['Close'],
                'target': latest['Close'] * 0.96,  # 4% target
                'stop': latest['Close'] * 1.02     # 2% stop
            })
        
        # CRYPTO SIGNAL 3: MACD + Bollinger
        if latest['MACD'] > latest['MACD_Signal'] and latest['Close'] < latest['BB_Lower']:
            signals.append({
                'type': 'LONG',
                'reason': 'macd_bullish_bb_oversold',
                'strength': 75,
                'entry_price': latest['Close'],
                'target': latest['Close'] * 1.035, # 3.5% target
                'stop': latest['Close'] * 0.985    # 1.5% stop
            })
        
        return signals
    
    def find_forex_signals(self, df):
        """Find trading signals for forex markets"""
        
        if len(df) < 50:
            return []
        
        signals = []
        latest = df.iloc[-1]
        
        # FOREX SIGNAL 1: Support/Resistance Breakout
        resistance_level = latest['Resistance']
        support_level = latest['Support']
        
        if latest['Close'] > resistance_level * 1.001:  # 0.1% breakout
            signals.append({
                'type': 'LONG',
                'reason': 'resistance_breakout',
                'strength': 85,
                'entry_price': latest['Close'],
                'target': latest['Close'] * 1.002,  # 0.2% target (forex moves smaller)
                'stop': latest['Close'] * 0.9985    # 0.15% stop
            })
        elif latest['Close'] < support_level * 0.999:  # 0.1% breakdown
            signals.append({
                'type': 'SHORT',
                'reason': 'support_breakdown',
                'strength': 85,
                'entry_price': latest['Close'],
                'target': latest['Close'] * 0.998,  # 0.2% target
                'stop': latest['Close'] * 1.0015    # 0.15% stop
            })
        
        # FOREX SIGNAL 2: Moving Average Crossover
        if latest['EMA_12'] > latest['EMA_26'] and df['EMA_12'].iloc[-2] <= df['EMA_26'].iloc[-2]:
            signals.append({
                'type': 'LONG',
                'reason': 'ema_bullish_crossover',
                'strength': 75,
                'entry_price': latest['Close'],
                'target': latest['Close'] * 1.0015, # 0.15% target
                'stop': latest['Close'] * 0.999     # 0.1% stop
            })
        elif latest['EMA_12'] < latest['EMA_26'] and df['EMA_12'].iloc[-2] >= df['EMA_26'].iloc[-2]:
            signals.append({
                'type': 'SHORT',
                'reason': 'ema_bearish_crossover',
                'strength': 75,
                'entry_price': latest['Close'],
                'target': latest['Close'] * 0.9985, # 0.15% target
                'stop': latest['Close'] * 1.001     # 0.1% stop
            })
        
        # FOREX SIGNAL 3: RSI + MACD Confluence
        if latest['RSI'] < 30 and latest['MACD'] > latest['MACD_Signal']:
            signals.append({
                'type': 'LONG',
                'reason': 'rsi_macd_bullish',
                'strength': 80,
                'entry_price': latest['Close'],
                'target': latest['Close'] * 1.0025, # 0.25% target
                'stop': latest['Close'] * 0.9985    # 0.15% stop
            })
        
        return signals
    
    def execute_trade(self, signal, current_time, asset_symbol):
        """Execute trade with leverage"""
        
        try:
            # Calculate position size with leverage
            base_position_size = self.portfolio_value * self.aggressive_params['position_size_pct']
            leveraged_position_size = base_position_size * self.leverage
            
            # Calculate units
            entry_price = signal['entry_price']
            units = leveraged_position_size / entry_price
            
            # Create position record
            position = {
                'entry_date': current_time,
                'asset': asset_symbol,
                'type': signal['type'],
                'reason': signal['reason'],
                'entry_price': entry_price,
                'target_price': signal['target'],
                'stop_price': signal['stop'],
                'units': units,
                'leverage': self.leverage,
                'position_size': leveraged_position_size,
                'signal_strength': signal['strength'],
                'status': 'open'
            }
            
            self.open_positions.append(position)
            
            print(f"  {signal['type']} trade executed:")
            print(f"    Asset: {asset_symbol}")
            print(f"    Reason: {signal['reason']}")
            print(f"    Entry: ${entry_price:.6f}")
            print(f"    Target: ${signal['target']:.6f}")
            print(f"    Stop: ${signal['stop']:.6f}")
            print(f"    Leverage: {self.leverage}x")
            print(f"    Position Size: ${leveraged_position_size:,.2f}")
            
            return True
            
        except Exception as e:
            print(f"❌ Error executing trade: {e}")
            return False
    
    def manage_positions(self, current_price, current_time):
        """Manage open positions with tight controls"""
        
        positions_to_close = []
        
        for i, position in enumerate(self.open_positions):
            if position['status'] != 'open':
                continue
            
            try:
                entry_price = position['entry_price']
                target_price = position['target_price']
                stop_price = position['stop_price']
                position_type = position['type']
                
                # Calculate P&L
                if position_type == 'LONG':
                    pnl_pct = (current_price - entry_price) / entry_price
                else:  # SHORT
                    pnl_pct = (entry_price - current_price) / entry_price
                
                # Apply leverage to P&L
                leveraged_pnl_pct = pnl_pct * self.leverage
                
                # Check exit conditions
                exit_reason = None
                
                # Take profit
                if position_type == 'LONG' and current_price >= target_price:
                    exit_reason = 'take_profit'
                elif position_type == 'SHORT' and current_price <= target_price:
                    exit_reason = 'take_profit'
                
                # Stop loss
                elif position_type == 'LONG' and current_price <= stop_price:
                    exit_reason = 'stop_loss'
                elif position_type == 'SHORT' and current_price >= stop_price:
                    exit_reason = 'stop_loss'
                
                # Time-based exit (4 hours max for aggressive)
                elif (current_time - position['entry_date']).total_seconds() > 4 * 3600:
                    exit_reason = 'time_exit'
                
                if exit_reason:
                    positions_to_close.append((i, exit_reason, leveraged_pnl_pct, current_price))
                
            except Exception as e:
                continue
        
        # Close positions
        for idx, reason, pnl_pct, exit_price in positions_to_close:
            self.close_position(idx, exit_price, current_time, reason, pnl_pct)
    
    def close_position(self, position_idx, exit_price, exit_time, exit_reason, pnl_pct):
        """Close position and record trade"""
        
        try:
            position = self.open_positions[position_idx]
            
            # Calculate P&L amount
            position_size = position['position_size']
            pnl_amount = position_size * pnl_pct
            
            # Update portfolio
            self.portfolio_value += pnl_amount
            
            # Record trade
            trade_record = {
                'entry_date': position['entry_date'],
                'exit_date': exit_time,
                'asset': position['asset'],
                'type': position['type'],
                'reason': position['reason'],
                'entry_price': position['entry_price'],
                'exit_price': exit_price,
                'target_price': position['target_price'],
                'stop_price': position['stop_price'],
                'units': position['units'],
                'leverage': position['leverage'],
                'position_size': position_size,
                'pnl_pct': pnl_pct,
                'pnl_amount': pnl_amount,
                'exit_reason': exit_reason,
                'signal_strength': position['signal_strength'],
                'holding_hours': (exit_time - position['entry_date']).total_seconds() / 3600
            }
            
            self.trades.append(trade_record)
            
            # Update position status
            position['status'] = 'closed'
            position['exit_date'] = exit_time
            position['exit_price'] = exit_price
            position['exit_reason'] = exit_reason
            position['pnl_amount'] = pnl_amount
            
            print(f"  Position closed: {exit_reason}")
            print(f"    P&L: ${pnl_amount:,.2f} ({pnl_pct:.2%})")
            print(f"    Holding: {trade_record['holding_hours']:.1f} hours")
            
        except Exception as e:
            print(f"❌ Error closing position: {e}")
    
    def backtest_asset(self, symbol, data):
        """Run backtest on single asset"""
        
        print(f"\n🚀 Backtesting {symbol}...")
        print(f"   Data points: {len(data)}")
        print(f"   Asset type: {self.asset_type}")
        
        # Reset for this asset
        self.trades = []
        self.open_positions = []
        self.portfolio_value = self.initial_capital
        
        # Run backtest
        for i in range(50, len(data)):  # Start after 50 bars for indicators
            try:
                current_time = data.index[i]
                current_price = data.iloc[i]['Close']
                
                # Find signals
                if self.asset_type == 'crypto':
                    signals = self.find_crypto_signals(data.iloc[:i+1])
                else:  # forex
                    signals = self.find_forex_signals(data.iloc[:i+1])
                
                # Execute new trades
                for signal in signals[:2]:  # Max 2 new per bar
                    if len(self.open_positions) < self.aggressive_params['max_concurrent_positions']:
                        self.execute_trade(signal, current_time, symbol)
                
                # Manage existing positions
                if self.open_positions:
                    self.manage_positions(current_price, current_time)
                
            except Exception as e:
                continue
        
        # Close remaining positions
        for position in self.open_positions:
            if position['status'] == 'open':
                position['status'] = 'closed'
                position['exit_reason'] = 'backtest_end'
        
        # Calculate results
        total_trades = len(self.trades)
        winning_trades = len([t for t in self.trades if t['pnl_amount'] > 0])
        total_pnl = sum(t['pnl_amount'] for t in self.trades)
        win_rate = winning_trades / total_trades if total_trades > 0 else 0
        
        result = {
            'symbol': symbol,
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'win_rate': win_rate,
            'total_pnl': total_pnl,
            'final_portfolio': self.portfolio_value,
            'total_return': (self.portfolio_value - self.initial_capital) / self.initial_capital,
            'trades': self.trades.copy()
        }
        
        print(f"✅ {symbol} Results:")
        print(f"   Total Trades: {total_trades}")
        print(f"   Win Rate: {win_rate:.1%}")
        print(f"   Total P&L: ${total_pnl:,.2f}")
        print(f"   Portfolio Return: {result['total_return']:.1%}")
        
        return result
    
    def test_crypto_markets(self, symbols=None):
        """Test strategy on multiple crypto assets"""
        
        if symbols is None:
            symbols = ['BTC-USD', 'ETH-USD', 'SOL-USD', 'ADA-USD']
        
        print(f"\n🔥 CRYPTO MARKET TESTING")
        print("="*50)
        print(f"Testing {len(symbols)} cryptocurrencies with 24/7 aggressive strategy")
        
        results = {}
        
        for symbol in symbols:
            try:
                # Load data
                data = self.load_crypto_data(symbol, period='3mo', interval='1h')
                
                if data is None:
                    continue
                
                # Run backtest
                result = self.backtest_asset(symbol, data)
                results[symbol] = result
                
            except Exception as e:
                print(f"❌ Error testing {symbol}: {e}")
                continue
        
        return results
    
    def test_forex_markets(self, symbols=None):
        """Test strategy on multiple forex pairs"""
        
        if symbols is None:
            symbols = ['EURUSD=X', 'GBPUSD=X', 'USDJPY=X', 'AUDUSD=X']
        
        print(f"\n💱 FOREX MARKET TESTING")
        print("="*50)
        print(f"Testing {len(symbols)} forex pairs with 24/5 aggressive strategy")
        
        results = {}
        
        for symbol in symbols:
            try:
                # Load data
                data = self.load_forex_data(symbol, period='6mo', interval='1h')
                
                if data is None:
                    continue
                
                # Run backtest
                result = self.backtest_asset(symbol, data)
                results[symbol] = result
                
            except Exception as e:
                print(f"❌ Error testing {symbol}: {e}")
                continue
        
        return results
    
    def print_comprehensive_results(self, crypto_results, forex_results):
        """Print comprehensive results for both markets"""
        
        print(f"\n📊 COMPREHENSIVE CRYPTO & FOREX RESULTS")
        print("="*70)
        
        # Crypto summary
        if crypto_results:
            print(f"\n🔥 CRYPTOCURRENCY RESULTS:")
            print("-"*40)
            
            total_crypto_trades = sum(r['total_trades'] for r in crypto_results.values())
            total_crypto_pnl = sum(r['total_pnl'] for r in crypto_results.values())
            avg_crypto_win_rate = np.mean([r['win_rate'] for r in crypto_results.values()])
            
            print(f"Total Crypto Trades: {total_crypto_trades}")
            print(f"Average Win Rate: {avg_crypto_win_rate:.1%}")
            print(f"Total Crypto P&L: ${total_crypto_pnl:,.2f}")
            
            for symbol, result in crypto_results.items():
                print(f"  {symbol}: {result['total_trades']} trades, "
                      f"{result['win_rate']:.1%} WR, ${result['total_pnl']:,.0f} P&L")
        
        # Forex summary
        if forex_results:
            print(f"\n💱 FOREX RESULTS:")
            print("-"*40)
            
            total_forex_trades = sum(r['total_trades'] for r in forex_results.values())
            total_forex_pnl = sum(r['total_pnl'] for r in forex_results.values())
            avg_forex_win_rate = np.mean([r['win_rate'] for r in forex_results.values()])
            
            print(f"Total Forex Trades: {total_forex_trades}")
            print(f"Average Win Rate: {avg_forex_win_rate:.1%}")
            print(f"Total Forex P&L: ${total_forex_pnl:,.2f}")
            
            for symbol, result in forex_results.items():
                print(f"  {symbol}: {result['total_trades']} trades, "
                      f"{result['win_rate']:.1%} WR, ${result['total_pnl']:,.0f} P&L")
        
        # Combined summary
        total_trades = total_crypto_trades + total_forex_trades
        total_pnl = total_crypto_pnl + total_forex_pnl
        
        print(f"\n🎯 COMBINED RESULTS:")
        print(f"   Total Trades: {total_trades}")
        print(f"   Total P&L: ${total_pnl:,.2f}")
        print(f"   Portfolio Growth: {total_pnl/self.initial_capital:.1%}")

def main():
    """Main testing function for crypto and forex"""
    
    print("🌍 CRYPTO & FOREX STRATEGY TESTING")
    print("="*60)
    
    # Test Crypto Markets
    crypto_strategy = CryptoForexStrategy(asset_type='crypto', leverage=10.0, threshold=0.01)
    crypto_results = crypto_strategy.test_crypto_markets()
    
    # Test Forex Markets  
    forex_strategy = CryptoForexStrategy(asset_type='forex', leverage=20.0, threshold=0.001)
    forex_results = forex_strategy.test_forex_markets()
    
    # Print comprehensive results
    crypto_strategy.print_comprehensive_results(crypto_results, forex_results)
    
    print(f"\n✅ CRYPTO & FOREX TESTING COMPLETED!")
    
    return crypto_results, forex_results

if __name__ == "__main__":
    crypto_results, forex_results = main()

