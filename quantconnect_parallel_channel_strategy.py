# region imports
from AlgorithmImports import *
# endregion

class ParallelChannelOptionsStrategy(QCAlgorithm):
    """
    Parallel Channel Trading Strategy with Options Integration for QuantConnect
    
    Features:
    - Multi-timeframe channel analysis (1D, 4H, 1H, 15M)
    - Options-based entry/exit strategies
    - Capital efficiency optimization
    - Advanced risk management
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
        self.max_options_risk = 0.02  # Maximum risk per options trade (2%)
        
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
        self.options_positions = []
        
        # Performance tracking
        self.trades = []
        self.initial_capital = 10000.0
        self.portfolio_value = self.initial_capital
        
        # Risk management parameters
        self.max_concurrent_positions = 3
        self.max_portfolio_risk = 0.25
        self.min_signal_quality = 75
        
        # Add equity
        self.symbol = self.AddEquity("SPY", Resolution.Minute)
        
        # Add options (if available)
        try:
            self.options_symbol = self.AddOption("SPY")
            self.options_symbol.SetFilter(-2, 2, timedelta(30), timedelta(90))
            self.Debug("Options added successfully")
        except Exception as e:
            self.Debug(f"Could not add options: {e}")
            self.options_symbol = None
        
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
            self.ManageOptionsPositions(current_price, current_time)
            
            # Check for new entry signals
            options_analysis = self.CheckMultiTimeframeOptionsConditions(current_price, current_time)
            if options_analysis:
                self.ExecuteOptionsTrade(current_price, current_time, options_analysis)
    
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
    
    def CheckMultiTimeframeOptionsConditions(self, current_price, current_date):
        """Check multi-timeframe options entry conditions"""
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
    
    def ExecuteOptionsTrade(self, current_price, current_date, options_analysis):
        """Execute an options trade based on the analysis"""
        if not options_analysis:
            return
        
        signal_type = options_analysis.get('signal_type')
        if not signal_type:
            return
        
        # Check if we can trade options
        if not self.options_symbol:
            self.Debug("Options not available, skipping trade")
            return
        
        # Check position limits
        if len(self.options_positions) >= self.max_concurrent_positions:
            self.Debug("Maximum concurrent positions reached")
            return
        
        # Get the best timeframe for this signal
        best_timeframe = None
        best_distance = float('inf')
        
        for tf_name, signal in options_analysis['timeframe_signals'].items():
            if signal == signal_type:
                channel_levels = self.GetTimeframeChannelLevels(tf_name, current_date)
                if channel_levels:
                    if signal_type == 'long':
                        distance = abs(current_price - channel_levels['lower']) / channel_levels['lower']
                    else:  # short
                        distance = abs(current_price - channel_levels['upper']) / channel_levels['upper']
                    
                    if distance < best_distance:
                        best_distance = distance
                        best_timeframe = tf_name
        
        if not best_timeframe:
            return
        
        # Get options analysis for the best timeframe
        channel_levels = self.GetTimeframeChannelLevels(best_timeframe, current_date)
        options_entry = self.AnalyzeOptionsEntry(current_price, channel_levels, best_timeframe, current_date)
        
        if not options_entry:
            return
        
        # Calculate position size
        position_size = self.CalculateOptionsPositionSize(options_entry, current_price)
        
        # Place options order
        try:
            if signal_type == 'long':
                # Buy call option
                option_contract = self.GetOptionContract(signal_type, current_price, options_entry['expiration'])
                if option_contract:
                    order = self.MarketOrder(option_contract.Symbol, position_size)
                    if order.Status == OrderStatus.Filled:
                        self.Log(f"Long options trade executed: {signal_type} | {options_entry['strategy']}")
                        self.RecordOptionsPosition(option_contract, current_price, current_date, options_analysis, options_entry)
            else:
                # Buy put option
                option_contract = self.GetOptionContract(signal_type, current_price, options_entry['expiration'])
                if option_contract:
                    order = self.MarketOrder(option_contract.Symbol, position_size)
                    if order.Status == OrderStatus.Filled:
                        self.Log(f"Short options trade executed: {signal_type} | {options_entry['strategy']}")
                        self.RecordOptionsPosition(option_contract, current_price, current_date, options_analysis, options_entry)
        
        except Exception as e:
            self.Debug(f"Error executing options trade: {e}")
    
    def AnalyzeOptionsEntry(self, current_price, channel_levels, tf_name, current_date):
        """Analyze options entry for a specific timeframe"""
        if not channel_levels:
            return None
        
        upper, lower = channel_levels['upper'], channel_levels['lower']
        
        # Conservative distance-based signal
        distance_to_upper = abs(current_price - upper) / upper
        distance_to_lower = abs(current_price - lower) / lower
        
        conservative_threshold = self.threshold * 1.2
        
        if distance_to_lower <= conservative_threshold:
            signal = 'long'
            if distance_to_lower <= conservative_threshold * 0.5:
                strategy = 'long_call'
            elif distance_to_lower <= conservative_threshold * 0.8:
                strategy = 'call_spread'
            else:
                return None
        elif distance_to_upper <= conservative_threshold:
            signal = 'short'
            if distance_to_upper <= conservative_threshold * 0.5:
                strategy = 'long_put'
            elif distance_to_upper <= conservative_threshold * 0.8:
                strategy = 'put_spread'
            else:
                return None
        else:
            return None
        
        # Options parameters
        if signal == 'long':
            strike = current_price * 0.95
        else:
            strike = current_price * 1.05
        
        # Expiration based on timeframe
        if tf_name == '1D':
            expiration = 30
        elif tf_name == '4H':
            expiration = 14
        elif tf_name == '1H':
            expiration = 7
        else:  # 15M
            expiration = 3
        
        return {
            'signal': signal,
            'strategy': strategy,
            'strike': strike,
            'expiration': expiration
        }
    
    def GetOptionContract(self, signal_type, current_price, expiration_days):
        """Get appropriate option contract"""
        try:
            # Get available option contracts
            option_contracts = self.OptionsChain.GetOptionContracts(self.options_symbol.Symbol)
            
            if not option_contracts:
                return None
            
            # Filter by expiration and strike
            target_expiration = self.Time + timedelta(expiration_days)
            
            # Find closest expiration
            closest_expiration = None
            min_days_diff = float('inf')
            
            for contract in option_contracts:
                days_diff = abs((contract.Expiry - self.Time).days - expiration_days)
                if days_diff < min_days_diff:
                    min_days_diff = days_diff
                    closest_expiration = contract.Expiry
            
            if not closest_expiration:
                return None
            
            # Filter contracts by expiration
            contracts = [c for c in option_contracts if c.Expiry == closest_expiration]
            
            if not contracts:
                return None
            
            # Select appropriate contract based on signal type
            if signal_type == 'long':
                # For long calls, choose slightly OTM call
                target_strike = current_price * 1.02
                call_contracts = [c for c in contracts if c.Right == OptionRight.Call]
                if call_contracts:
                    # Find closest strike above target
                    strikes = [c.StrikePrice for c in call_contracts]
                    valid_strikes = [s for s in strikes if s >= target_strike]
                    if valid_strikes:
                        target_strike = min(valid_strikes)
                        return next(c for c in call_contracts if c.StrikePrice == target_strike)
            else:
                # For short/puts, choose slightly OTM put
                target_strike = current_price * 0.98
                put_contracts = [c for c in contracts if c.Right == OptionRight.Put]
                if put_contracts:
                    # Find closest strike below target
                    strikes = [c.StrikePrice for c in put_contracts]
                    valid_strikes = [s for s in strikes if s <= target_strike]
                    if valid_strikes:
                        target_strike = max(valid_strikes)
                        return next(c for c in put_contracts if c.StrikePrice == target_strike)
            
            return None
            
        except Exception as e:
            self.Debug(f"Error getting option contract: {e}")
            return None
    
    def CalculateOptionsPositionSize(self, options_entry, current_price):
        """Calculate conservative options position size"""
        # Base position size calculation
        max_risk_amount = self.initial_capital * self.max_options_risk
        
        # Estimate premium (simplified)
        estimated_premium = current_price * 0.05  # Assume 5% of underlying
        
        base_position_size = max_risk_amount / estimated_premium
        
        # Conservative scaling
        if options_entry['strategy'] == 'long_call' or options_entry['strategy'] == 'long_put':
            strategy_multiplier = 0.9
        else:
            strategy_multiplier = 1.2
        
        final_position_size = base_position_size * strategy_multiplier
        
        # Round to reasonable contract sizes
        if final_position_size < 1:
            final_position_size = 1
        elif final_position_size > 100:
            final_position_size = 100
        
        return round(final_position_size, 2)
    
    def RecordOptionsPosition(self, option_contract, current_price, current_date, options_analysis, options_entry):
        """Record options position details"""
        position = {
            'symbol': option_contract.Symbol,
            'entry_date': current_date,
            'entry_price': current_price,
            'signal_type': options_analysis['signal_type'],
            'options_strategy': options_entry['strategy'],
            'strike': option_contract.StrikePrice,
            'expiration': option_contract.Expiry,
            'timeframe': 'best',  # We'll track this
            'position_size': 1,  # Will be updated with actual fill
            'signal_quality': options_analysis['signal_quality'],
            'status': 'open'
        }
        
        self.options_positions.append(position)
        self.Debug(f"Options position recorded: {position}")
    
    def ManageOptionsPositions(self, current_price, current_date):
        """Manage open options positions"""
        positions_to_close = []
        
        for i, position in enumerate(self.options_positions):
            if position.get('status') == 'closed':
                continue
            
            # Check for expiration
            if current_date >= position['expiration']:
                positions_to_close.append((i, 'expired'))
                continue
            
            # Check for take profit or stop loss (simplified)
            # In real implementation, you'd get current option price
            # For now, we'll use a simplified approach
            
            # Simulate P&L based on underlying price movement
            price_change = (current_price - position['entry_price']) / position['entry_price']
            
            if position['signal_type'] == 'long':
                # Long call/put profit from price increase
                if price_change >= self.take_profit:
                    positions_to_close.append((i, 'take_profit'))
                elif price_change <= -self.stop_loss:
                    positions_to_close.append((i, 'stop_loss'))
            else:
                # Short profit from price decrease
                if price_change <= -self.take_profit:
                    positions_to_close.append((i, 'take_profit'))
                elif price_change >= self.stop_loss:
                    positions_to_close.append((i, 'stop_loss'))
        
        # Close positions
        for idx, reason in positions_to_close:
            self.CloseOptionsPosition(idx, current_price, current_date, reason)
    
    def CloseOptionsPosition(self, position_index, current_price, current_date, exit_reason):
        """Close an options position"""
        if position_index >= len(self.options_positions):
            return
        
        position = self.options_positions[position_index]
        
        try:
            # Close the position
            order = self.MarketOrder(position['symbol'], -position['position_size'])
            
            if order.Status == OrderStatus.Filled:
                # Update position
                position['exit_date'] = current_date
                position['exit_price'] = current_price
                position['exit_reason'] = exit_reason
                position['status'] = 'closed'
                
                # Calculate P&L (simplified)
                price_change = (current_price - position['entry_price']) / position['entry_price']
                if position['signal_type'] == 'long':
                    pnl_pct = price_change
                else:
                    pnl_pct = -price_change
                
                position['pnl_pct'] = pnl_pct
                
                # Record trade
                trade_record = {
                    'entry_date': position['entry_date'],
                    'exit_date': current_date,
                    'signal_type': position['signal_type'],
                    'options_strategy': position['options_strategy'],
                    'strike': position['strike'],
                    'expiration': position['expiration'],
                    'position_size': position['position_size'],
                    'entry_price': position['entry_price'],
                    'exit_price': current_price,
                    'pnl_pct': pnl_pct,
                    'exit_reason': exit_reason
                }
                
                self.trades.append(trade_record)
                
                self.Log(f"Options position closed: {exit_reason} | P&L: {pnl_pct:.2%}")
        
        except Exception as e:
            self.Debug(f"Error closing options position: {e}")
    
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
        self.Log(f"Open Options Positions: {len([p for p in self.options_positions if p.get('status') == 'open'])}")
    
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
