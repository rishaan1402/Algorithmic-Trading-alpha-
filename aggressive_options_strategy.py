#!/usr/bin/env python3
"""
AGGRESSIVE Options-Enhanced Multi-Timeframe Parallel Channel Trading Strategy

This ultra-aggressive version maximizes trading opportunities through:
- Lower signal thresholds for more frequent trades
- Higher leverage and risk tolerance
- Shorter reaction times and tighter channel detection
- Enhanced volatility-based position sizing
- Advanced technical indicators integration
"""

import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from sklearn.linear_model import LinearRegression
import warnings
warnings.filterwarnings('ignore')

class AggressiveOptionsStrategy:
    """
    ULTRA-AGGRESSIVE Multi-Timeframe Strategy with Maximum Trading Frequency
    
    Key Aggressive Features:
    - Ultra-low signal thresholds (0.5% vs 2% normal)
    - Maximum leverage utilization
    - Micro-timeframe analysis (5M, 15M, 1H, 4H)
    - Volatility-amplified position sizing
    - Breakout momentum capture
    - High-frequency options strategies
    """
    
    def __init__(self, ticker, threshold=0.005, take_profit=0.06, stop_loss=0.04, 
                 confirmations=1, options_strategy='ultra_aggressive', max_options_risk=0.15,
                 initial_capital=10000.0):
        """
        Initialize the AGGRESSIVE Options Strategy with maximum trading parameters.
        
        AGGRESSIVE PARAMETERS:
            threshold (float): ULTRA-LOW 0.5% channel proximity (vs 2% normal)
            take_profit (float): QUICK 6% profit targets (vs 10% normal)
            stop_loss (float): TIGHT 4% stop losses (vs 8% normal)
            confirmations (int): SINGLE timeframe confirmation (vs 2+ normal)
            max_options_risk (float): HIGH 15% risk per trade (vs 2% normal)
        """
        self.ticker = ticker
        self.threshold = threshold
        self.take_profit = take_profit
        self.stop_loss = stop_loss
        self.confirmations = confirmations
        self.options_strategy = options_strategy
        self.max_options_risk = max_options_risk
        
        # AGGRESSIVE: Allow up to 15% risk per trade
        if self.max_options_risk < 0 or self.max_options_risk > 0.20:
            raise ValueError("Max options risk must be between 0 and 20% for aggressive trading")
        
        # ULTRA-AGGRESSIVE: Micro-timeframe configuration for maximum opportunities
        self.timeframes = {
            '5M': {'period': '5d', 'interval': '5m', 'window': 20},    # NEW: 5-minute for scalping
            '15M': {'period': '1mo', 'interval': '15m', 'window': 25}, # Enhanced 15M (valid yfinance period)
            '1H': {'period': '1mo', 'interval': '1h', 'window': 30},   # Shortened 1H
            '4H': {'period': '3mo', 'interval': '4h', 'window': 35},   # Shortened 4H
        }
        
        # Data storage
        self.timeframe_data = {}
        self.timeframe_channels = {}
        
        # Options data storage
        self.options_chain = {}
        self.options_positions = []
        
        # Performance tracking
        self.trades = []
        self.initial_capital = initial_capital
        self.portfolio_value = self.initial_capital
        self.portfolio_history = []
        
        # ULTRA-AGGRESSIVE trading parameters
        self.aggressive_mode = True                    # MAXIMUM AGGRESSION
        self.max_concurrent_positions = 8             # UP FROM 3 to 8
        self.position_scaling = True                   # Dynamic scaling
        self.volatility_multiplier = 2.5              # UP FROM 1.2 to 2.5
        
        # AGGRESSIVE risk management (higher risk tolerance)
        self.max_daily_loss = 0.12                    # UP FROM 5% to 12%
        self.max_weekly_loss = 0.30                   # UP FROM 15% to 30%
        self.max_portfolio_risk = 0.50                # UP FROM 25% to 50%
        self.min_signal_quality = 35                  # DOWN FROM 75 to 35
        
        # ADVANCED technical indicators for aggressive entry/exit
        self.indicators = {
            'rsi_period': 10,                          # Faster RSI (vs 14)
            'macd_fast': 8,                           # Faster MACD (vs 12)
            'macd_slow': 17,                          # Faster MACD (vs 26)
            'bb_period': 15,                          # Faster Bollinger (vs 20)
            'cci_period': 10,                         # Faster CCI (vs 20)
            'atr_period': 10,                         # Faster ATR (vs 14)
        }
        
        # Options-specific aggressive metrics
        self.options_metrics = {
            'total_options_trades': 0,
            'winning_options_trades': 0,
            'losing_options_trades': 0,
            'options_win_rate': 0.0,
            'total_options_pnl': 0.0,
            'max_options_drawdown': 0.0,
            'avg_options_return': 0.0,
            'capital_efficiency_ratio': 0.0,
            'volatility_adjusted_return': 0.0,
            'max_consecutive_wins': 0,
            'max_consecutive_losses': 0,
            'profit_factor': 0.0,
            'sharpe_ratio': 0.0,
            'calmar_ratio': 0.0
        }
        
        print(f"🚀 AGGRESSIVE Options Strategy Initialized:")
        print(f"   Ultra-Low Threshold: {self.threshold:.1%}")
        print(f"   Quick Take Profit: {self.take_profit:.1%}")
        print(f"   Tight Stop Loss: {self.stop_loss:.1%}")
        print(f"   Max Risk per Trade: {self.max_options_risk:.1%}")
        print(f"   Max Concurrent Positions: {self.max_concurrent_positions}")
        print(f"   Volatility Multiplier: {self.volatility_multiplier}x")
        print(f"   Min Signal Quality: {self.min_signal_quality}")
    
    def add_technical_indicators(self, df):
        """
        Add COMPREHENSIVE technical indicators for aggressive signal generation.
        
        DETAILED INDICATOR EXPLANATIONS:
        """
        
        # 1. PARALLEL CHANNELS - Core Strategy Foundation
        """
        PARALLEL CHANNELS:
        - Definition: Two parallel trendlines that contain price action
        - Upper Channel: Connects recent highs (resistance level)
        - Lower Channel: Connects recent lows (support level)
        - Trading Logic: Buy near lower channel, sell near upper channel
        - Breakouts: Signal potential trend changes and momentum plays
        - Aggressive Use: Tighter channels (0.5% vs 2%) catch micro-movements
        """
        
        # 2. RSI (Relative Strength Index) - Momentum Oscillator
        """
        RSI (Relative Strength Index):
        - Definition: Momentum oscillator measuring speed/change of price movements
        - Scale: 0-100, where >70 = overbought, <30 = oversold
        - Formula: RSI = 100 - (100 / (1 + RS)), where RS = Average Gain / Average Loss
        - Aggressive Setting: 10-period (vs 14) for faster signals
        - Trading Signals: 
          * RSI > 80: Strong overbought (short opportunity)
          * RSI < 20: Strong oversold (long opportunity)
          * RSI divergence: Price vs RSI direction conflicts (reversal signal)
        """
        rsi_period = self.indicators['rsi_period']
        delta = df['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=rsi_period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=rsi_period).mean()
        rs = gain / loss
        df['RSI'] = 100 - (100 / (1 + rs))
        
        # 3. MACD (Moving Average Convergence Divergence) - Trend Following
        """
        MACD (Moving Average Convergence Divergence):
        - Definition: Trend-following momentum indicator
        - Components:
          * MACD Line: 12-period EMA - 26-period EMA (aggressive: 8-17)
          * Signal Line: 9-period EMA of MACD line
          * Histogram: MACD Line - Signal Line
        - Trading Signals:
          * MACD > Signal: Bullish momentum (long opportunity)
          * MACD < Signal: Bearish momentum (short opportunity)
          * MACD crosses zero: Trend change confirmation
          * Histogram expansion: Momentum acceleration
        """
        macd_fast = self.indicators['macd_fast']
        macd_slow = self.indicators['macd_slow']
        exp1 = df['Close'].ewm(span=macd_fast).mean()
        exp2 = df['Close'].ewm(span=macd_slow).mean()
        df['MACD'] = exp1 - exp2
        df['MACD_Signal'] = df['MACD'].ewm(span=9).mean()
        df['MACD_Histogram'] = df['MACD'] - df['MACD_Signal']
        
        # 4. BOLLINGER BANDS - Volatility Indicator
        """
        BOLLINGER BANDS:
        - Definition: Volatility bands around a moving average
        - Components:
          * Middle Band: 20-period SMA (aggressive: 15-period)
          * Upper Band: Middle + (2 * Standard Deviation)
          * Lower Band: Middle - (2 * Standard Deviation)
        - Trading Logic:
          * Price near upper band: Potential overbought (short signal)
          * Price near lower band: Potential oversold (long signal)
          * Band squeeze: Low volatility, potential breakout coming
          * Band expansion: High volatility, trend continuation
        - Aggressive Use: Faster periods catch volatility changes quicker
        """
        bb_period = self.indicators['bb_period']
        df['BB_Middle'] = df['Close'].rolling(window=bb_period).mean()
        bb_std = df['Close'].rolling(window=bb_period).std()
        df['BB_Upper'] = df['BB_Middle'] + (bb_std * 2)
        df['BB_Lower'] = df['BB_Middle'] - (bb_std * 2)
        df['BB_Width'] = (df['BB_Upper'] - df['BB_Lower']) / df['BB_Middle']
        df['BB_Position'] = (df['Close'] - df['BB_Lower']) / (df['BB_Upper'] - df['BB_Lower'])
        
        # 5. CCI (Commodity Channel Index) - Cyclical Indicator
        """
        CCI (Commodity Channel Index):
        - Definition: Measures deviation from statistical average
        - Formula: CCI = (Typical Price - SMA) / (0.015 * Mean Deviation)
        - Typical Price = (High + Low + Close) / 3
        - Scale: Typically -200 to +200, but can exceed
        - Trading Signals:
          * CCI > +100: Overbought condition (potential short)
          * CCI < -100: Oversold condition (potential long)
          * CCI > +200: Very strong uptrend
          * CCI < -200: Very strong downtrend
        - Aggressive Use: 10-period (vs 20) for faster cyclical detection
        """
        cci_period = self.indicators['cci_period']
        typical_price = (df['High'] + df['Low'] + df['Close']) / 3
        sma_tp = typical_price.rolling(window=cci_period).mean()
        mean_deviation = typical_price.rolling(window=cci_period).apply(
            lambda x: np.mean(np.abs(x - x.mean()))
        )
        df['CCI'] = (typical_price - sma_tp) / (0.015 * mean_deviation)
        
        # 6. ATR (Average True Range) - Volatility Measure
        """
        ATR (Average True Range):
        - Definition: Measures market volatility
        - True Range = Max of:
          * Current High - Current Low
          * |Current High - Previous Close|
          * |Current Low - Previous Close|
        - ATR = Average of True Range over N periods
        - Trading Use:
          * High ATR: High volatility (wider stops, bigger targets)
          * Low ATR: Low volatility (tighter stops, smaller targets)
          * ATR breakouts: Volatility expansion signals
        - Position Sizing: Higher ATR = smaller position size
        """
        atr_period = self.indicators['atr_period']
        high_low = df['High'] - df['Low']
        high_close_prev = np.abs(df['High'] - df['Close'].shift())
        low_close_prev = np.abs(df['Low'] - df['Close'].shift())
        true_range = np.maximum(high_low, np.maximum(high_close_prev, low_close_prev))
        df['ATR'] = true_range.rolling(window=atr_period).mean()
        df['ATR_Percent'] = df['ATR'] / df['Close']
        
        # 7. VOLUME-BASED INDICATORS - Confirmation Signals
        """
        VOLUME INDICATORS:
        - Volume SMA: Average volume over period
        - Volume Ratio: Current volume vs average volume
        - Price Volume Trend (PVT): Accumulation/distribution
        - Trading Logic:
          * High volume + price move = Strong signal confirmation
          * Low volume + price move = Weak signal (potential reversal)
          * Volume breakouts often precede price breakouts
        """
        df['Volume_SMA'] = df['Volume'].rolling(window=20).mean()
        df['Volume_Ratio'] = df['Volume'] / df['Volume_SMA']
        df['PVT'] = ((df['Close'] - df['Close'].shift()) / df['Close'].shift() * df['Volume']).cumsum()
        
        # 8. MOMENTUM INDICATORS - Trend Strength
        """
        MOMENTUM INDICATORS:
        - Rate of Change (ROC): Price change over N periods
        - Price Momentum: Current price vs N periods ago
        - Acceleration: Change in momentum
        - Trading Signals:
          * Positive momentum: Uptrend strength
          * Negative momentum: Downtrend strength
          * Momentum divergence: Trend weakness
        """
        df['ROC_5'] = ((df['Close'] - df['Close'].shift(5)) / df['Close'].shift(5)) * 100
        df['ROC_10'] = ((df['Close'] - df['Close'].shift(10)) / df['Close'].shift(10)) * 100
        df['Momentum'] = df['Close'] - df['Close'].shift(10)
        
        return df
    
    def calculate_aggressive_signal_quality(self, df, timeframe):
        """
        Calculate ULTRA-AGGRESSIVE signal quality with multiple confirmations.
        
        SIGNAL QUALITY COMPONENTS:
        1. Channel Position (40% weight): How close to channel boundaries
        2. Momentum Alignment (25% weight): RSI, MACD, ROC alignment
        3. Volatility Context (20% weight): ATR, Bollinger Band width
        4. Volume Confirmation (15% weight): Volume vs average
        """
        
        if len(df) < 20:
            return 0
        
        latest = df.iloc[-1]
        signal_quality = 0
        
        # 1. CHANNEL POSITION QUALITY (40% weight)
        try:
            # Calculate channel boundaries
            highs = df['High'].rolling(window=20).max()
            lows = df['Low'].rolling(window=20).min()
            channel_width = highs - lows
            price_position = (latest['Close'] - lows.iloc[-1]) / channel_width.iloc[-1]
            
            # Quality based on proximity to boundaries
            if price_position <= 0.1:  # Near lower channel (buy signal)
                channel_quality = 90 + (0.1 - price_position) * 100
            elif price_position >= 0.9:  # Near upper channel (sell signal)
                channel_quality = 90 + (price_position - 0.9) * 100
            else:
                channel_quality = 20  # Middle of channel = lower quality
                
            signal_quality += channel_quality * 0.40
        except:
            signal_quality += 20 * 0.40
        
        # 2. MOMENTUM ALIGNMENT QUALITY (25% weight)
        momentum_score = 0
        momentum_count = 0
        
        # RSI momentum
        if 'RSI' in df.columns and not pd.isna(latest['RSI']):
            if latest['RSI'] <= 25:  # Oversold = bullish
                momentum_score += 85
            elif latest['RSI'] >= 75:  # Overbought = bearish
                momentum_score += 85
            else:
                momentum_score += 30
            momentum_count += 1
        
        # MACD momentum
        if 'MACD' in df.columns and not pd.isna(latest['MACD']):
            if latest['MACD'] > latest['MACD_Signal']:
                momentum_score += 70
            else:
                momentum_score += 40
            momentum_count += 1
        
        # ROC momentum
        if 'ROC_5' in df.columns and not pd.isna(latest['ROC_5']):
            if abs(latest['ROC_5']) > 2:  # Strong momentum
                momentum_score += 80
            else:
                momentum_score += 40
            momentum_count += 1
        
        if momentum_count > 0:
            signal_quality += (momentum_score / momentum_count) * 0.25
        else:
            signal_quality += 40 * 0.25
        
        # 3. VOLATILITY CONTEXT QUALITY (20% weight)
        volatility_score = 50
        
        if 'ATR_Percent' in df.columns and not pd.isna(latest['ATR_Percent']):
            # Higher volatility = better for options
            if latest['ATR_Percent'] > 0.03:  # >3% daily volatility
                volatility_score = 85
            elif latest['ATR_Percent'] > 0.02:  # >2% daily volatility
                volatility_score = 70
            else:
                volatility_score = 45
        
        signal_quality += volatility_score * 0.20
        
        # 4. VOLUME CONFIRMATION QUALITY (15% weight)
        volume_score = 50
        
        if 'Volume_Ratio' in df.columns and not pd.isna(latest['Volume_Ratio']):
            if latest['Volume_Ratio'] > 1.5:  # 50% above average volume
                volume_score = 85
            elif latest['Volume_Ratio'] > 1.2:  # 20% above average volume
                volume_score = 70
            else:
                volume_score = 40
        
        signal_quality += volume_score * 0.15
        
        # AGGRESSIVE BONUS: Add volatility and momentum bonuses
        if 'ATR_Percent' in df.columns and latest['ATR_Percent'] > 0.04:
            signal_quality += 10  # High volatility bonus
        
        if 'Volume_Ratio' in df.columns and latest['Volume_Ratio'] > 2.0:
            signal_quality += 15  # High volume bonus
        
        # Ensure signal quality is between 0-100
        return max(0, min(100, signal_quality))
    
    def find_parallel_channels(self, df, timeframe):
        """
        ULTRA-AGGRESSIVE parallel channel detection with micro-precision.
        
        CHANNEL DETECTION METHODOLOGY:
        1. Identify local highs/lows using rolling windows
        2. Fit linear regression lines through extremes
        3. Create parallel channels with statistical validation
        4. Detect breakouts and channel violations
        5. Calculate support/resistance strength
        """
        
        if len(df) < self.timeframes[timeframe]['window']:
            return None
        
        window = self.timeframes[timeframe]['window']
        
        # Find local extremes with aggressive sensitivity
        highs = df['High'].rolling(window=5, center=True).max()
        lows = df['Low'].rolling(window=5, center=True).min()
        
        # Identify peak/trough points
        high_peaks = df[df['High'] == highs]['High']
        low_troughs = df[df['Low'] == lows]['Low']
        
        if len(high_peaks) < 3 or len(low_troughs) < 3:
            return None
        
        try:
            # Fit trend lines through recent extremes
            recent_highs = high_peaks.tail(10)  # Last 10 peaks
            recent_lows = low_troughs.tail(10)  # Last 10 troughs
            
            # Linear regression for trend lines
            high_x = np.arange(len(recent_highs))
            low_x = np.arange(len(recent_lows))
            
            high_slope, high_intercept = np.polyfit(high_x, recent_highs.values, 1)
            low_slope, low_intercept = np.polyfit(low_x, recent_lows.values, 1)
            
            # Current channel levels
            current_upper = high_slope * len(recent_highs) + high_intercept
            current_lower = low_slope * len(recent_lows) + low_intercept
            
            # Channel width and validation
            channel_width = current_upper - current_lower
            if channel_width <= 0:
                return None
            
            return {
                'upper_level': current_upper,
                'lower_level': current_lower,
                'upper_slope': high_slope,
                'lower_slope': low_slope,
                'channel_width': channel_width,
                'strength': min(len(recent_highs), len(recent_lows))
            }
            
        except Exception as e:
            return None
    
    def load_multi_timeframe_data(self, ticker):
        """Load data for all aggressive timeframes with enhanced error handling."""
        
        print(f"\n📊 Loading AGGRESSIVE multi-timeframe data for {ticker}...")
        
        for timeframe, config in self.timeframes.items():
            try:
                print(f"   Loading {timeframe} data ({config['period']}, {config['interval']})...")
                
                # Download data with retry logic
                max_retries = 3
                for attempt in range(max_retries):
                    try:
                        data = yf.download(
                            ticker,
                            period=config['period'],
                            interval=config['interval'],
                            progress=False
                        )
                        # Normalize multi-index columns (yfinance now returns Price/Ticker MultiIndex)
                        if isinstance(data.columns, pd.MultiIndex):
                            if 'Ticker' in data.columns.names:
                                data = data.xs(ticker, level='Ticker', axis=1)
                            else:
                                data.columns = data.columns.droplevel(-1)
                        
                        if not data.empty:
                            break
                    except Exception as e:
                        if attempt == max_retries - 1:
                            raise e
                        print(f"     Retry {attempt + 1}/{max_retries}...")
                
                if data.empty:
                    print(f"   ❌ No data available for {timeframe}")
                    continue
                
                # Add technical indicators
                data = self.add_technical_indicators(data)
                
                # Find parallel channels
                channels = self.find_parallel_channels(data, timeframe)
                
                # Store data and channels
                self.timeframe_data[timeframe] = data
                if channels:
                    self.timeframe_channels[timeframe] = channels
                    print(f"   ✅ {timeframe}: {len(data)} bars, channels detected")
                else:
                    print(f"   ✅ {timeframe}: {len(data)} bars, no channels")
                
            except Exception as e:
                print(f"   ❌ Error loading {timeframe} data: {e}")
                continue
        
        print(f"✅ Loaded data for {len(self.timeframe_data)} timeframes")
        print(f"✅ Detected channels in {len(self.timeframe_channels)} timeframes")
    
    def check_aggressive_entry_conditions(self, current_price):
        """
        ULTRA-AGGRESSIVE entry condition checking with multiple confirmations.
        
        ENTRY LOGIC:
        1. Price within threshold distance of channel boundaries
        2. Technical indicators alignment
        3. Volume confirmation
        4. Volatility context
        5. Risk management validation
        """
        
        signals = []
        
        for timeframe in self.timeframe_data:
            try:
                df = self.timeframe_data[timeframe]
                if len(df) == 0:
                    continue
                
                channels = self.timeframe_channels.get(timeframe)
                if not channels:
                    continue
                
                # Calculate signal quality
                signal_quality = self.calculate_aggressive_signal_quality(df, timeframe)
                
                if signal_quality < self.min_signal_quality:
                    continue
                
                # Check channel proximity
                upper_level = channels['upper_level']
                lower_level = channels['lower_level']
                
                # AGGRESSIVE: Ultra-tight thresholds
                upper_threshold = upper_level * (1 - self.threshold)
                lower_threshold = lower_level * (1 + self.threshold)
                
                signal_type = None
                
                # Long signal (near lower channel)
                if current_price <= lower_threshold:
                    signal_type = 'LONG'
                
                # Short signal (near upper channel)
                elif current_price >= upper_threshold:
                    signal_type = 'SHORT'
                
                if signal_type:
                    signals.append({
                        'timeframe': timeframe,
                        'signal_type': signal_type,
                        'signal_quality': signal_quality,
                        'entry_price': current_price,
                        'upper_level': upper_level,
                        'lower_level': lower_level,
                        'channel_strength': channels['strength']
                    })
                    
            except Exception as e:
                continue
        
        return signals
    
    def execute_aggressive_options_trade(self, signal, current_time):
        """
        Execute ULTRA-AGGRESSIVE options trades with maximum leverage.
        
        AGGRESSIVE EXECUTION:
        1. Higher position sizes (up to 15% risk per trade)
        2. Shorter expiration periods for higher premiums
        3. Closer strike prices for higher probability
        4. Dynamic position sizing based on volatility
        """
        
        try:
            signal_type = signal['signal_type']
            entry_price = signal['entry_price']
            signal_quality = signal['signal_quality']
            timeframe = signal['timeframe']
            
            # AGGRESSIVE position sizing
            base_risk = self.max_options_risk
            
            # Scale position size based on signal quality
            quality_multiplier = signal_quality / 100
            position_risk = base_risk * quality_multiplier * self.volatility_multiplier
            position_risk = min(position_risk, 0.20)  # Cap at 20%
            
            # Calculate position size
            position_value = self.portfolio_value * position_risk
            
            # Options parameters based on timeframe
            if timeframe == '5M':
                expiration_days = 1  # Same day expiration
                strike_offset = 0.01  # 1% OTM
            elif timeframe == '15M':
                expiration_days = 2  # Next day
                strike_offset = 0.015  # 1.5% OTM
            elif timeframe == '1H':
                expiration_days = 7  # Weekly
                strike_offset = 0.02  # 2% OTM
            else:  # 4H
                expiration_days = 14  # Bi-weekly
                strike_offset = 0.025  # 2.5% OTM
            
            # Calculate strike prices
            if signal_type == 'LONG':
                strike_price = entry_price * (1 - strike_offset)
                option_type = 'call'
                strategy = 'long_call'
            else:  # SHORT
                strike_price = entry_price * (1 + strike_offset)
                option_type = 'put'
                strategy = 'long_put'
            
            # Estimate option premium (simplified)
            time_value = expiration_days / 365
            volatility = 0.30  # Assume 30% volatility
            premium_estimate = entry_price * 0.05 * np.sqrt(time_value) * volatility
            premium_estimate = max(premium_estimate, 0.01)  # Minimum $0.01
            
            # Calculate contracts
            contracts = int(position_value / (premium_estimate * 100))
            contracts = max(1, min(contracts, 1000))  # 1-1000 contracts
            
            # Record the options position
            options_position = {
                'entry_date': current_time,
                'entry_price': entry_price,
                'signal_type': signal_type,
                'signal_quality': signal_quality,
                'options_strategy': strategy,
                'option_type': option_type,
                'strike': strike_price,
                'expiration': f"{expiration_days}d",
                'contracts': contracts,
                'premium': premium_estimate,
                'total_cost': premium_estimate * contracts * 100,
                'timeframe': timeframe,
                'status': 'open',
                'position_size': position_value
            }
            
            self.options_positions.append(options_position)
            self.options_metrics['total_options_trades'] += 1
            
            print(f"  Options {signal_type} trade executed:")
            print(f"    Strategy: {strategy}")
            print(f"    Strike: ${strike_price:.2f}")
            print(f"    Expiration: {expiration_days}d")
            print(f"    Timeframe: {timeframe}")
            print(f"    Position Size: {position_value:.2f}")
            print(f"    Signal Quality: {signal_quality}")
            print(f"    Entry Premium: ${premium_estimate:.2f}")
            
            return True
            
        except Exception as e:
            print(f"  ❌ Error executing options trade: {e}")
            return False
    
    def manage_aggressive_positions(self, current_price, current_time):
        """
        AGGRESSIVE position management with tight stops and quick profits.
        """
        
        positions_to_close = []
        
        for i, position in enumerate(self.options_positions):
            if position['status'] != 'open':
                continue
            
            try:
                # Calculate days held
                days_held = (current_time - position['entry_date']).days
                
                # Parse expiration
                expiration_days = int(position['expiration'].replace('d', ''))
                
                # Simulate options P&L with aggressive parameters
                entry_price = position['entry_price']
                signal_type = position['signal_type']
                option_type = position['option_type']
                
                # Price movement simulation
                price_change = (current_price - entry_price) / entry_price
                
                # Options P&L calculation (simplified)
                if option_type == 'call':
                    if price_change > 0:
                        # In-the-money call
                        options_multiplier = min(5.0, 1 + price_change * 10)
                        pnl_pct = price_change * options_multiplier
                    else:
                        # Out-of-the-money call (time decay)
                        time_decay = days_held / expiration_days
                        pnl_pct = -0.95 * time_decay  # Up to 95% loss
                else:  # put
                    if price_change < 0:
                        # In-the-money put
                        options_multiplier = min(5.0, 1 + abs(price_change) * 10)
                        pnl_pct = abs(price_change) * options_multiplier
                    else:
                        # Out-of-the-money put (time decay)
                        time_decay = days_held / expiration_days
                        pnl_pct = -0.95 * time_decay  # Up to 95% loss
                
                # Apply AGGRESSIVE exit rules
                exit_reason = None
                
                # QUICK take profit (6% vs 10% normal)
                if pnl_pct >= self.take_profit:
                    exit_reason = 'take_profit'
                
                # TIGHT stop loss (4% vs 8% normal)
                elif pnl_pct <= -self.stop_loss:
                    exit_reason = 'stop_loss'
                
                # Expiration management
                elif days_held >= expiration_days:
                    exit_reason = 'expiration'
                
                if exit_reason:
                    positions_to_close.append((i, exit_reason, pnl_pct))
                
            except Exception as e:
                continue
        
        # Close positions
        for idx, reason, pnl_pct in positions_to_close:
            self.close_aggressive_position(idx, current_price, current_time, reason, pnl_pct)
    
    def close_aggressive_position(self, position_idx, current_price, current_time, exit_reason, pnl_pct):
        """Close an aggressive options position with detailed tracking."""
        
        try:
            position = self.options_positions[position_idx]
            
            # Calculate P&L
            total_cost = position['total_cost']
            pnl_amount = total_cost * pnl_pct
            
            # Update position
            position['exit_date'] = current_time
            position['exit_price'] = current_price
            position['exit_reason'] = exit_reason
            position['status'] = 'closed'
            position['pnl_pct'] = pnl_pct
            position['pnl_amount'] = pnl_amount
            
            # Update metrics
            if pnl_pct > 0:
                self.options_metrics['winning_options_trades'] += 1
            else:
                self.options_metrics['losing_options_trades'] += 1
            
            self.options_metrics['total_options_pnl'] += pnl_amount
            
            # Update portfolio value
            self.portfolio_value += pnl_amount
            
            print(f"  Options position closed: {exit_reason}")
            print(f"    P&L: ${pnl_amount:.2f} ({pnl_pct:.2%})")
            print(f"    Strategy: {position['options_strategy']}")
            print(f"    Timeframe: {position['timeframe']}")
            
        except Exception as e:
            print(f"  ❌ Error closing position: {e}")
    
    def backtest(self, ticker):
        """
        Run ULTRA-AGGRESSIVE backtest with maximum trading frequency.
        """
        
        print(f"\n🚀 Starting ULTRA-AGGRESSIVE backtest for {ticker}...")
        print(f"Parameters: {self.threshold:.1%} threshold, {self.take_profit:.1%} TP, {self.stop_loss:.1%} SL")
        
        if not self.timeframe_data:
            print("❌ No data loaded for backtesting")
            return {}
        
        # Use shortest timeframe for execution
        primary_timeframe = '5M' if '5M' in self.timeframe_data else list(self.timeframe_data.keys())[0]
        primary_data = self.timeframe_data[primary_timeframe]
        
        print(f"Primary execution timeframe: {primary_timeframe}")
        print(f"Backtesting {len(primary_data)} bars...")
        
        # Backtest loop
        for i in range(50, len(primary_data)):  # Start after 50 bars for indicators
            try:
                current_time = primary_data.index[i]
                current_price = primary_data.iloc[i]['Close']
                
                # Check for new entry opportunities
                if len(self.options_positions) < self.max_concurrent_positions:
                    signals = self.check_aggressive_entry_conditions(current_price)
                    
                    for signal in signals[:3]:  # Max 3 new positions per bar
                        if len(self.options_positions) >= self.max_concurrent_positions:
                            break
                        self.execute_aggressive_options_trade(signal, current_time)
                
                # Manage existing positions
                if self.options_positions:
                    self.manage_aggressive_positions(current_price, current_time)
                
                # Update portfolio history
                self.portfolio_history.append({
                    'date': current_time,
                    'portfolio_value': self.portfolio_value,
                    'price': current_price
                })
                
            except Exception as e:
                continue
        
        # Calculate final metrics
        self.calculate_final_metrics()
        
        print(f"\nAggressive backtest completed. Total options trades: {self.options_metrics['total_options_trades']}")
        
        return self.options_metrics
    
    def calculate_final_metrics(self):
        """Calculate comprehensive performance metrics."""
        
        try:
            total_trades = self.options_metrics['total_options_trades']
            winning_trades = self.options_metrics['winning_options_trades']
            
            if total_trades > 0:
                self.options_metrics['options_win_rate'] = winning_trades / total_trades
                
                # Calculate other metrics
                total_pnl = self.options_metrics['total_options_pnl']
                portfolio_return = (self.portfolio_value - self.initial_capital) / self.initial_capital
                
                self.options_metrics['portfolio_return'] = portfolio_return
                self.options_metrics['total_options_pnl'] = total_pnl
                
                # Capital efficiency
                if self.initial_capital > 0:
                    self.options_metrics['capital_efficiency_ratio'] = abs(total_pnl) / self.initial_capital
                
                # Drawdown calculation
                if self.portfolio_history:
                    portfolio_values = [p['portfolio_value'] for p in self.portfolio_history]
                    peak = max(portfolio_values)
                    trough = min(portfolio_values)
                    self.options_metrics['max_options_drawdown'] = (peak - trough) / peak if peak > 0 else 0
                
        except Exception as e:
            print(f"Error calculating metrics: {e}")
    
    def print_options_results(self):
        """Print comprehensive aggressive strategy results."""
        
        print("\n" + "="*80)
        print("ULTRA-AGGRESSIVE OPTIONS STRATEGY - BACKTEST RESULTS")
        print("="*80)
        
        # Portfolio Performance
        print("Portfolio Performance:")
        print(f"  Initial Capital: ${self.initial_capital:,.2f}")
        print(f"  Final Portfolio Value: ${self.portfolio_value:,.2f}")
        total_return = (self.portfolio_value - self.initial_capital) / self.initial_capital * 100
        print(f"  Total Return: {total_return:.2f}%")
        print(f"  Absolute P&L: ${self.portfolio_value - self.initial_capital:,.2f}")
        
        # Options Trading Metrics
        print(f"\nOptions Trading Metrics:")
        print(f"  Total Options Trades: {self.options_metrics['total_options_trades']}")
        print(f"  Win Rate: {self.options_metrics['options_win_rate']:.2%}")
        
        winning_trades = self.options_metrics['winning_options_trades']
        losing_trades = self.options_metrics['total_options_trades'] - winning_trades
        
        print(f"  Winning Trades: {winning_trades}")
        print(f"  Losing Trades: {losing_trades}")
        print(f"  Total Options P&L: ${self.options_metrics['total_options_pnl']:,.2f}")
        
        # Calculate average win/loss
        if self.options_positions:
            closed_positions = [p for p in self.options_positions if p['status'] == 'closed']
            if closed_positions:
                winning_positions = [p for p in closed_positions if p.get('pnl_amount', 0) > 0]
                losing_positions = [p for p in closed_positions if p.get('pnl_amount', 0) <= 0]
                
                if winning_positions:
                    avg_win = sum(p['pnl_amount'] for p in winning_positions) / len(winning_positions)
                    print(f"  Average Win: ${avg_win:.2f}")
                
                if losing_positions:
                    avg_loss = sum(p['pnl_amount'] for p in losing_positions) / len(losing_positions)
                    print(f"  Average Loss: ${avg_loss:.2f}")
        
        # Print individual trades
        print(f"\nTrade Details:")
        closed_trades = [p for p in self.options_positions if p['status'] == 'closed']
        
        for i, trade in enumerate(closed_trades[:20], 1):  # Show first 20 trades
            signal_type = trade['signal_type']
            strategy = trade['options_strategy']
            entry_date = trade['entry_date'].strftime("%Y-%m-%d %H:%M")
            exit_date = trade['exit_date'].strftime("%Y-%m-%d %H:%M")
            entry_premium = trade['premium']
            exit_premium = entry_premium * (1 + trade['pnl_pct'])
            pnl_amount = trade['pnl_amount']
            pnl_pct = trade['pnl_pct'] * 100
            exit_reason = trade['exit_reason']
            timeframe = trade['timeframe']
            
            print(f"  Trade {i}: {signal_type} | {strategy}")
            print(f"    Entry: {entry_date} @ ${entry_premium:.2f}")
            print(f"    Exit: {exit_date} @ ${exit_premium:.2f}")
            print(f"    P&L: ${pnl_amount:.2f} ({pnl_pct:.2f}%) | {exit_reason}")
            print(f"    Timeframe: {timeframe}")
            print()
        
        if len(closed_trades) > 20:
            print(f"  ... and {len(closed_trades) - 20} more trades")
    
    def save_options_trades_to_csv(self, filename):
        """Save all options trades to CSV file."""
        
        try:
            if not self.options_positions:
                print("No options trades to save")
                return
            
            # Convert positions to DataFrame
            trades_data = []
            
            for trade in self.options_positions:
                if trade['status'] == 'closed':
                    trades_data.append({
                        'Entry Date': trade['entry_date'].strftime("%Y-%m-%d %H:%M:%S"),
                        'Exit Date': trade['exit_date'].strftime("%Y-%m-%d %H:%M:%S"),
                        'Signal Type': trade['signal_type'],
                        'Options Strategy': trade['options_strategy'],
                        'Option Type': trade['option_type'],
                        'Strike Price': trade['strike'],
                        'Expiration': trade['expiration'],
                        'Contracts': trade['contracts'],
                        'Entry Premium': trade['premium'],
                        'Total Cost': trade['total_cost'],
                        'P&L Amount': trade['pnl_amount'],
                        'P&L Percent': trade['pnl_pct'],
                        'Exit Reason': trade['exit_reason'],
                        'Timeframe': trade['timeframe'],
                        'Signal Quality': trade['signal_quality'],
                        'Entry Price': trade['entry_price'],
                        'Exit Price': trade['exit_price']
                    })
            
            if trades_data:
                df = pd.DataFrame(trades_data)
                df.to_csv(filename, index=False)
                print(f"Options trades saved to {filename}")
            else:
                print("No closed trades to save")
                
        except Exception as e:
            print(f"Error saving trades: {e}")

# Example usage and testing
if __name__ == "__main__":
    print("🚀 ULTRA-AGGRESSIVE Options Strategy Module Loaded")
    print("Ready for maximum trading frequency and profitability!")

