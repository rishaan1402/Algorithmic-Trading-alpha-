# region imports
from AlgorithmImports import *
# endregion

class SimpleParallelChannelStrategy(QCAlgorithm):
    """
    Simple Parallel Channel Trading Strategy for QuantConnect
    
    Features:
    - Multi-timeframe channel analysis (1D, 4H, 1H, 15M)
    - Equity trading based on channel proximity
    - Conservative risk management
    - Multi-timeframe signal confirmation
    """
    
    def Initialize(self):
        """Initialize the algorithm"""
        
        # Set start and end dates
        self.SetStartDate(2022, 1, 1)
        self.SetEndDate(2024, 1, 1)
        
        # Set cash
        self.SetCash(10000)
        
        # Strategy parameters
        self.threshold = 0.02  # Channel proximity threshold (2%)
        self.take_profit = 0.10  # Take profit percentage (10%)
        self.stop_loss = 0.08  # Stop loss percentage (8%)
        self.confirmations = 2  # Minimum timeframe confirmations required
        self.max_position_size = 0.1  # Maximum position size (10% of portfolio)
        
        # Multi-timeframe configuration
        self.timeframes = {
            '1D': {'period': 60, 'resolution': Resolution.Daily},
            '4H': {'period': 45, 'resolution': Resolution.Hour},
            '1H': {'period': 40, 'resolution': Resolution.Hour},
            '15M': {'period': 30, 'resolution': Resolution.Minute}
        }
        
        # Data storage
        self.timeframe_data = {}
        self.timeframe_channels = {}
        self.positions = []
        
        # Performance tracking
        self.trades = []
        self.initial_capital = 10000.0
        
        # Risk management parameters
        self.max_concurrent_positions = 3
        self.max_portfolio_risk = 0.25
        self.min_signal_quality = 75
        
        # Add equity
        self.symbol = self.AddEquity("SPY", Resolution.Minute)
        
        # Schedule events
        self.Schedule.On(self.DateRules.EveryDay("SPY"), 
                        self.TimeRules.At(9, 30), 
                        self.DailyAnalysis)
        
        # Warm up
        self.SetWarmUp(100)
        
        self.Debug("Strategy initialized successfully")
    
    def OnData(self, data):
        """Main data handler"""
        if self.IsWarmingUp:
            return
        
        # Update timeframe data
        self.UpdateTimeframeData()
        
        # Calculate channels if not done
        if not self.timeframe_channels:
            self.CalculateAllTimeframeChannels()
        
        # Check for trading opportunities
        if self.symbol.Symbol in data:
            current_price = data[self.symbol.Symbol].Price
            current_time = self.Time
            
            # Manage existing positions
            self.ManagePositions(current_price, current_time)
            
            # Check for new entry signals
            signal_analysis = self.CheckMultiTimeframeConditions(current_price, current_time)
            if signal_analysis:
                self.ExecuteTrade(current_price, current_time, signal_analysis)
    
    def UpdateTimeframeData(self):
        """Update data for all timeframes"""
        for tf_name, config in self.timeframes.items():
            # Get historical data
            history = self.History(self.symbol.Symbol, config['period'], config['resolution'])
            
            if not history.empty:
                # Convert to OHLCV format
                ohlcv = history[['open', 'high', 'low', 'close', 'volume']]
                ohlcv.columns = ['Open', 'High', 'Low', 'Close', 'Volume']
                
                self.timeframe_data[tf_name] = ohlcv
    
    def CalculateAllTimeframeChannels(self):
        """Calculate parallel channels for all timeframes"""
        self.Debug("Calculating parallel channels...")
        
        for tf_name in self.timeframes.keys():
            if tf_name in self.timeframe_data:
                if self.FitTimeframeChannels(tf_name):
                    self.Debug(f"{tf_name} channels calculated successfully")
                else:
                    self.Debug(f"Failed to calculate {tf_name} channels")
    
    def FitTimeframeChannels(self, tf_name):
        """Fit parallel channels for a specific timeframe"""
        if tf_name not in self.timeframe_data:
            return False
        
        data = self.timeframe_data[tf_name]
        
        if len(data) < 20:
            return False
        
        try:
            # Find local extrema
            highs = self.FindLocalExtrema(data, 'High', 'max', window=8)
            lows = self.FindLocalExtrema(data, 'Low', 'min', window=8)
            
            if len(highs) < 2 or len(lows) < 2:
                return False
            
            # Use time index for regression
            time_units = np.arange(len(highs)).reshape(-1, 1)
            low_time_units = np.arange(len(lows)).reshape(-1, 1)
            
            # Fit regression lines
            high_slope, high_intercept = np.polyfit(time_units.flatten(), highs.values, 1)
            low_slope, low_intercept = np.polyfit(low_time_units.flatten(), lows.values, 1)
            
            # Store channel parameters
            self.timeframe_channels[tf_name] = {
                'upper_slope': high_slope,
                'upper_intercept': high_intercept,
                'lower_slope': low_slope,
                'lower_intercept': low_intercept,
                'start_date': data.index[0]
            }
            
            return True
            
        except Exception as e:
            self.Debug(f"Error fitting channels for {tf_name}: {e}")
            return False
    
    def FindLocalExtrema(self, data, column, extrema_type, window=10):
        """Find local extrema in price data"""
        if extrema_type == 'max':
            extrema = data[column].rolling(window=window, center=True).max()
            mask = (data[column] == extrema) & (data[column] > data[column].shift(1)) & (data[column] > data[column].shift(-1))
        else:
            extrema = data[column].rolling(window=window, center=True).min()
            mask = (data[column] == extrema) & (data[column] < data[column].shift(1)) & (data[column] < data[column].shift(-1))
        
        return data[column][mask].dropna()
    
    def GetTimeframeChannelLevels(self, tf_name, current_date):
        """Get channel levels for a specific timeframe at a given date"""
        if tf_name not in self.timeframe_channels:
            return None
        
        data = self.timeframe_data[tf_name]
        channels = self.timeframe_channels[tf_name]
        
        # Find the closest data point to current_date
        try:
            # Convert current_date to pandas timestamp if needed
            if hasattr(current_date, 'to_pydatetime'):
                current_date = current_date.to_pydatetime()
            
            # Find closest index
            time_diff = abs(data.index - current_date)
            current_idx = time_diff.argmin()
            
            # Calculate time since start
            time_since_start = current_idx
            
            # Calculate channel levels
            upper_slope = channels['upper_slope']
            upper_intercept = channels['upper_intercept']
            lower_slope = channels['lower_slope']
            lower_intercept = channels['lower_intercept']
            
            upper_level = upper_slope * time_since_start + upper_intercept
            lower_level = lower_slope * time_since_start + lower_intercept
            
            return {'upper': upper_level, 'lower': lower_level}
            
        except Exception as e:
            self.Debug(f"Error getting channel levels: {e}")
            return None
    
    def CheckMultiTimeframeConditions(self, current_price, current_date):
        """Check multi-timeframe entry conditions"""
        timeframe_signals = {}
        signal_qualities = {}
        
        # Get channel levels for all timeframes
        for tf_name in self.timeframes:
            channel_levels = self.GetTimeframeChannelLevels(tf_name, current_date)
            if channel_levels is None:
                continue
            
            upper, lower = channel_levels['upper'], channel_levels['lower']
            
            # Calculate distance to nearest channel boundary
            distance_to_upper = abs(current_price - upper) / upper
            distance_to_lower = abs(current_price - lower) / lower
            
            # Conservative thresholds
            conservative_threshold = self.threshold * 1.0
            
            # Determine signal based on proximity to channels
            if distance_to_lower <= conservative_threshold:
                timeframe_signals[tf_name] = 'long'
                base_quality = 80
                quality_variation = np.random.randint(-5, 6)
                signal_qualities[tf_name] = max(75, min(90, base_quality + quality_variation))
            elif distance_to_upper <= conservative_threshold:
                timeframe_signals[tf_name] = 'short'
                base_quality = 80
                quality_variation = np.random.randint(-5, 6)
                signal_qualities[tf_name] = max(75, min(90, base_quality + quality_variation))
            else:
                timeframe_signals[tf_name] = None
                signal_qualities[tf_name] = 0
        
        # Count signals
        long_signals = sum(1 for signal in timeframe_signals.values() if signal == 'long')
        short_signals = sum(1 for signal in timeframe_signals.values() if signal == 'short')
        
        # Require confirmations
        min_confirmations = max(2, self.confirmations)
        
        if long_signals >= min_confirmations:
            signal_type = 'long'
            long_qualities = [q for tf, q in signal_qualities.items() 
                            if timeframe_signals.get(tf) == 'long' and q >= self.min_signal_quality]
            if len(long_qualities) < min_confirmations:
                return None
            signal_quality = np.mean(long_qualities)
        elif short_signals >= min_confirmations:
            signal_type = 'short'
            short_qualities = [q for tf, q in signal_qualities.items() 
                             if timeframe_signals.get(tf) == 'short' and q >= self.min_signal_quality]
            if len(short_qualities) < min_confirmations:
                return None
            signal_quality = np.mean(short_qualities)
        else:
            return None
        
        # Add minimal randomness
        final_quality = signal_quality + np.random.randint(-2, 3)
        final_quality = max(75, min(95, final_quality))
        
        return {
            'signal_type': signal_type,
            'signal_quality': final_quality,
            'timeframe_signals': timeframe_signals,
            'signal_qualities': signal_qualities,
            'long_count': long_signals,
            'short_count': short_signals
        }
    
    def ExecuteTrade(self, current_price, current_date, signal_analysis):
        """Execute a trade based on the analysis"""
        if not signal_analysis:
            return
        
        signal_type = signal_analysis.get('signal_type')
        if not signal_type:
            return
        
        # Check position limits
        if len(self.positions) >= self.max_concurrent_positions:
            self.Debug("Maximum concurrent positions reached")
            return
        
        # Check if we already have a position
        if self.Portfolio[self.symbol.Symbol].Quantity != 0:
            self.Debug("Already have a position, skipping trade")
            return
        
        # Calculate position size
        position_size = self.CalculatePositionSize(signal_analysis, current_price)
        
        # Place order
        try:
            if signal_type == 'long':
                # Buy equity
                order = self.MarketOrder(self.symbol.Symbol, position_size)
                if order.Status == OrderStatus.Filled:
                    self.Log(f"Long trade executed: {signal_type}")
                    self.RecordPosition(current_price, current_date, signal_analysis, 'long')
            else:
                # Short equity
                order = self.MarketOrder(self.symbol.Symbol, -position_size)
                if order.Status == OrderStatus.Filled:
                    self.Log(f"Short trade executed: {signal_type}")
                    self.RecordPosition(current_price, current_date, signal_analysis, 'short')
        
        except Exception as e:
            self.Debug(f"Error executing trade: {e}")
    
    def CalculatePositionSize(self, signal_analysis, current_price):
        """Calculate position size based on risk management"""
        # Base position size calculation
        max_risk_amount = self.Portfolio.TotalPortfolioValue * self.max_position_size
        
        # Calculate shares to buy
        shares = int(max_risk_amount / current_price)
        
        # Ensure minimum position size
        if shares < 1:
            shares = 1
        
        return shares
    
    def RecordPosition(self, current_price, current_date, signal_analysis, signal_type):
        """Record position details"""
        position = {
            'symbol': self.symbol.Symbol,
            'entry_date': current_date,
            'entry_price': current_price,
            'signal_type': signal_type,
            'signal_quality': signal_analysis['signal_quality'],
            'status': 'open'
        }
        
        self.positions.append(position)
        self.Debug(f"Position recorded: {position}")
    
    def ManagePositions(self, current_price, current_date):
        """Manage open positions"""
        if self.Portfolio[self.symbol.Symbol].Quantity == 0:
            return
        
        # Get current position
        current_quantity = self.Portfolio[self.symbol.Symbol].Quantity
        entry_price = self.Portfolio[self.symbol.Symbol].AveragePrice
        
        # Calculate P&L
        if current_quantity > 0:  # Long position
            pnl_pct = (current_price - entry_price) / entry_price
        else:  # Short position
            pnl_pct = (entry_price - current_price) / entry_price
        
        # Check take profit
        if pnl_pct >= self.take_profit:
            self.ClosePosition("take_profit", current_price, current_date, pnl_pct)
            return
        
        # Check stop loss
        if pnl_pct <= -self.stop_loss:
            self.ClosePosition("stop_loss", current_price, current_date, pnl_pct)
            return
    
    def ClosePosition(self, exit_reason, current_price, current_date, pnl_pct):
        """Close the current position"""
        try:
            # Close the position
            if self.Portfolio[self.symbol.Symbol].Quantity > 0:
                order = self.MarketOrder(self.symbol.Symbol, -self.Portfolio[self.symbol.Symbol].Quantity)
            else:
                order = self.MarketOrder(self.symbol.Symbol, abs(self.Portfolio[self.symbol.Symbol].Quantity))
            
            if order.Status == OrderStatus.Filled:
                # Update position record
                if self.positions:
                    position = self.positions[-1]
                    position['exit_date'] = current_date
                    position['exit_price'] = current_price
                    position['exit_reason'] = exit_reason
                    position['status'] = 'closed'
                    position['pnl_pct'] = pnl_pct
                
                # Record trade
                trade_record = {
                    'entry_date': self.positions[-1]['entry_date'] if self.positions else current_date,
                    'exit_date': current_date,
                    'signal_type': self.positions[-1]['signal_type'] if self.positions else 'unknown',
                    'entry_price': self.positions[-1]['entry_price'] if self.positions else current_price,
                    'exit_price': current_price,
                    'pnl_pct': pnl_pct,
                    'exit_reason': exit_reason
                }
                
                self.trades.append(trade_record)
                
                self.Log(f"Position closed: {exit_reason} | P&L: {pnl_pct:.2%}")
        
        except Exception as e:
            self.Debug(f"Error closing position: {e}")
    
    def DailyAnalysis(self):
        """Daily analysis and reporting"""
        if self.timeframe_channels:
            self.Log("Daily Channel Analysis:")
            for tf_name in self.timeframe_channels.keys():
                channel_levels = self.GetTimeframeChannelLevels(tf_name, self.Time)
                if channel_levels:
                    current_price = self.Securities[self.symbol.Symbol].Price
                    upper, lower = channel_levels['upper'], channel_levels['lower']
                    
                    position = "Inside Channel" if lower <= current_price <= upper else "Outside Channel"
                    nearest = "Upper Channel" if abs(current_price - upper) < abs(current_price - lower) else "Lower Channel"
                    distance = min(abs(current_price - upper), abs(current_price - lower)) / current_price
                    
                    self.Log(f"  {tf_name}: {position} | Upper: ${upper:.2f} | Lower: ${lower:.2f} | Nearest: {nearest} ({distance:.2%})")
        
        # Log portfolio status
        self.Log(f"Portfolio Value: ${self.Portfolio.TotalPortfolioValue:.2f}")
        self.Log(f"Cash: ${self.Portfolio.Cash:.2f}")
        self.Log(f"SPY Quantity: {self.Portfolio[self.symbol.Symbol].Quantity}")
        self.Log(f"SPY Average Price: ${self.Portfolio[self.symbol.Symbol].AveragePrice:.2f}")
    
    def OnEndOfAlgorithm(self):
        """Called at the end of the algorithm"""
        self.Log("Algorithm completed!")
        self.Log(f"Total trades executed: {len(self.trades)}")
        
        if self.trades:
            winning_trades = [t for t in self.trades if t['pnl_pct'] > 0]
            win_rate = len(winning_trades) / len(self.trades) * 100
            self.Log(f"Win rate: {win_rate:.2f}%")
            
            total_pnl = sum(t['pnl_pct'] for t in self.trades)
            self.Log(f"Total P&L: {total_pnl:.2%}")
            
            # Calculate final portfolio return
            final_return = (self.Portfolio.TotalPortfolioValue - self.initial_capital) / self.initial_capital * 100
            self.Log(f"Final Portfolio Return: {final_return:.2f}%")
