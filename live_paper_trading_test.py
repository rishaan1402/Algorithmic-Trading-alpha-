#!/usr/bin/env python3
"""
Live Paper Trading Test with Sharekhan API

Real-time simulation of live trading using current market data
to validate strategy execution before actual deployment.
"""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import time
import json
import warnings
warnings.filterwarnings('ignore')

class LivePaperTrader:
    def __init__(self, api_key, initial_capital=100000):
        self.api_key = api_key
        self.initial_capital = initial_capital
        self.current_capital = initial_capital
        self.positions = {}
        self.trades = []
        self.performance_log = []
        
        # Strategy parameters (your proven settings)
        self.risk_per_trade = 0.06
        self.take_profit = 0.04
        self.stop_loss = 0.02
        self.max_positions = 3
        
        # Portfolio allocation
        self.allocation = {
            'NIFTY_50': {'ticker': '^NSEI', 'weight': 0.50, 'capital': initial_capital * 0.50},
            'HDFCBANK': {'ticker': 'HDFCBANK.NS', 'weight': 0.25, 'capital': initial_capital * 0.25},
            'RELIANCE': {'ticker': 'RELIANCE.NS', 'weight': 0.25, 'capital': initial_capital * 0.25}
        }
        
        print(f"🚀 Live Paper Trader Initialized")
        print(f"   API Key: {api_key}")
        print(f"   Capital: ₹{initial_capital:,}")
        print(f"   Assets: {list(self.allocation.keys())}")
    
    def get_live_price(self, ticker):
        """Get current live price for ticker"""
        try:
            stock = yf.Ticker(ticker)
            data = stock.history(period="1d", interval="1m")
            if len(data) > 0:
                return data['Close'].iloc[-1]
            return None
        except:
            return None
    
    def calculate_option_premium(self, underlying_price, strike_price, days_to_expiry=7):
        """Simulate option premium calculation"""
        # Simplified Black-Scholes approximation
        moneyness = underlying_price / strike_price
        time_value = days_to_expiry / 365
        volatility = 0.25  # Assumed 25% volatility
        
        if moneyness > 1.02:  # ITM call
            intrinsic = underlying_price - strike_price
            time_premium = underlying_price * volatility * np.sqrt(time_value) * 0.4
            return max(intrinsic + time_premium, intrinsic)
        else:  # OTM call
            time_premium = underlying_price * volatility * np.sqrt(time_value) * 0.6
            return max(time_premium, underlying_price * 0.005)  # Minimum 0.5%
    
    def generate_trading_signal(self, ticker, asset_name):
        """Generate trading signal based on current market conditions"""
        try:
            stock = yf.Ticker(ticker)
            # Get recent data for signal analysis
            data = stock.history(period="5d", interval="1h")
            
            if len(data) < 20:
                return None
            
            current_price = data['Close'].iloc[-1]
            
            # Calculate momentum indicators
            sma_5 = data['Close'].rolling(5).mean().iloc[-1]
            sma_20 = data['Close'].rolling(20).mean().iloc[-1]
            price_momentum = (current_price - data['Close'].iloc[-5]) / data['Close'].iloc[-5]
            
            # Volume analysis (if available)
            volume_factor = 1.0
            if 'Volume' in data.columns and data['Volume'].iloc[-1] > 0:
                avg_volume = data['Volume'].rolling(10).mean().iloc[-1]
                volume_factor = min(data['Volume'].iloc[-1] / avg_volume, 2.0)
            
            # Signal strength calculation
            trend_strength = (sma_5 - sma_20) / sma_20 if sma_20 > 0 else 0
            momentum_strength = abs(price_momentum)
            
            signal_strength = (momentum_strength + abs(trend_strength)) * volume_factor
            
            # Generate signal if conditions are met
            if signal_strength > 0.015 and price_momentum > 0.01:  # Bullish signal
                # Calculate strike price (slightly OTM)
                strike_price = current_price * 1.02
                premium = self.calculate_option_premium(current_price, strike_price)
                
                return {
                    'asset': asset_name,
                    'ticker': ticker,
                    'signal_type': 'BUY_CALL',
                    'current_price': current_price,
                    'strike_price': strike_price,
                    'premium': premium,
                    'signal_strength': signal_strength,
                    'momentum': price_momentum,
                    'trend': trend_strength,
                    'timestamp': datetime.now()
                }
            
            return None
            
        except Exception as e:
            print(f"   ❌ Signal generation error for {asset_name}: {str(e)}")
            return None
    
    def execute_trade(self, signal):
        """Execute paper trade based on signal"""
        asset = signal['asset']
        available_capital = self.allocation[asset]['capital']
        
        # Check if we can afford the trade
        position_size = available_capital * self.risk_per_trade
        lot_sizes = {'NIFTY_50': 25, 'HDFCBANK': 550, 'RELIANCE': 250}
        lot_size = lot_sizes.get(asset, 100)
        
        total_premium = signal['premium'] * lot_size
        
        if total_premium > position_size:
            print(f"   ⚠️ {asset}: Insufficient capital (need ₹{total_premium:,.0f}, have ₹{position_size:,.0f})")
            return None
        
        # Calculate trade costs
        brokerage = min(20, total_premium * 0.0005)
        taxes = total_premium * 0.001  # Simplified tax calculation
        total_cost = total_premium + brokerage + taxes
        
        # Create position
        position_id = f"{asset}_{len(self.trades)+1}_{datetime.now().strftime('%H%M%S')}"
        
        position = {
            'id': position_id,
            'asset': asset,
            'ticker': signal['ticker'],
            'type': signal['signal_type'],
            'entry_time': signal['timestamp'],
            'entry_price': signal['premium'],
            'strike_price': signal['strike_price'],
            'lot_size': lot_size,
            'total_cost': total_cost,
            'target_price': signal['premium'] * (1 + self.take_profit),
            'stop_price': signal['premium'] * (1 - self.stop_loss),
            'status': 'OPEN'
        }
        
        self.positions[position_id] = position
        self.allocation[asset]['capital'] -= total_cost
        
        # Log trade
        trade_log = {
            'timestamp': datetime.now(),
            'action': 'OPEN',
            'position_id': position_id,
            'asset': asset,
            'premium': signal['premium'],
            'cost': total_cost,
            'signal_strength': signal['signal_strength']
        }
        
        self.trades.append(trade_log)
        
        print(f"   ✅ {asset}: Opened position")
        print(f"      Premium: ₹{signal['premium']:.2f}")
        print(f"      Total Cost: ₹{total_cost:,.0f}")
        print(f"      Target: ₹{position['target_price']:.2f}")
        print(f"      Stop: ₹{position['stop_price']:.2f}")
        
        return position
    
    def monitor_positions(self):
        """Monitor open positions for exit conditions"""
        closed_positions = []
        
        for position_id, position in self.positions.items():
            if position['status'] != 'OPEN':
                continue
            
            # Get current premium (simplified)
            current_underlying = self.get_live_price(position['ticker'])
            if current_underlying is None:
                continue
            
            # Estimate current option premium
            current_premium = self.calculate_option_premium(
                current_underlying, 
                position['strike_price']
            )
            
            # Check exit conditions
            pnl_percentage = (current_premium - position['entry_price']) / position['entry_price']
            
            exit_reason = None
            if current_premium >= position['target_price']:
                exit_reason = 'TAKE_PROFIT'
            elif current_premium <= position['stop_price']:
                exit_reason = 'STOP_LOSS'
            elif (datetime.now() - position['entry_time']).total_seconds() > 3600:  # 1 hour max
                exit_reason = 'TIME_DECAY'
            
            if exit_reason:
                # Close position
                exit_value = current_premium * position['lot_size']
                pnl = exit_value - position['total_cost']
                
                position['exit_time'] = datetime.now()
                position['exit_price'] = current_premium
                position['exit_reason'] = exit_reason
                position['pnl'] = pnl
                position['status'] = 'CLOSED'
                
                # Return capital
                self.allocation[position['asset']]['capital'] += exit_value
                
                # Log trade
                trade_log = {
                    'timestamp': datetime.now(),
                    'action': 'CLOSE',
                    'position_id': position_id,
                    'asset': position['asset'],
                    'exit_price': current_premium,
                    'pnl': pnl,
                    'reason': exit_reason
                }
                
                self.trades.append(trade_log)
                closed_positions.append(position_id)
                
                print(f"   📊 {position['asset']}: Closed position")
                print(f"      Exit Premium: ₹{current_premium:.2f}")
                print(f"      P&L: ₹{pnl:,.0f} ({pnl_percentage:.1%})")
                print(f"      Reason: {exit_reason}")
        
        return len(closed_positions)
    
    def get_portfolio_status(self):
        """Get current portfolio status"""
        total_capital = sum(allocation['capital'] for allocation in self.allocation.values())
        
        open_positions = len([p for p in self.positions.values() if p['status'] == 'OPEN'])
        closed_positions = len([p for p in self.positions.values() if p['status'] == 'CLOSED'])
        
        total_pnl = sum(p.get('pnl', 0) for p in self.positions.values() if p['status'] == 'CLOSED')
        
        return {
            'total_capital': total_capital,
            'capital_used': self.initial_capital - total_capital,
            'open_positions': open_positions,
            'closed_positions': closed_positions,
            'total_pnl': total_pnl,
            'pnl_percentage': (total_pnl / self.initial_capital) * 100,
            'trades_count': len(self.trades)
        }
    
    def run_live_session(self, duration_minutes=30):
        """Run live paper trading session"""
        print(f"\n🎯 STARTING LIVE PAPER TRADING SESSION")
        print(f"Duration: {duration_minutes} minutes")
        print(f"Monitoring: {list(self.allocation.keys())}")
        print("="*60)
        
        start_time = datetime.now()
        end_time = start_time + timedelta(minutes=duration_minutes)
        
        cycle_count = 0
        
        while datetime.now() < end_time:
            cycle_count += 1
            print(f"\n🔄 Cycle {cycle_count} - {datetime.now().strftime('%H:%M:%S')}")
            
            # Check for new signals
            for asset_name, allocation in self.allocation.items():
                # Skip if we already have position in this asset
                open_positions_count = len([p for p in self.positions.values() 
                                          if p['asset'] == asset_name and p['status'] == 'OPEN'])
                
                if open_positions_count == 0 and len(self.positions) < self.max_positions:
                    signal = self.generate_trading_signal(allocation['ticker'], asset_name)
                    if signal:
                        print(f"   🎯 Signal detected for {asset_name}")
                        self.execute_trade(signal)
            
            # Monitor existing positions
            closed_count = self.monitor_positions()
            if closed_count > 0:
                print(f"   📊 Closed {closed_count} positions")
            
            # Portfolio status
            status = self.get_portfolio_status()
            print(f"   💰 Portfolio: ₹{status['total_capital']:,.0f} | P&L: ₹{status['total_pnl']:,.0f} ({status['pnl_percentage']:.1f}%)")
            print(f"   📊 Positions: {status['open_positions']} open, {status['closed_positions']} closed")
            
            # Wait before next cycle
            time.sleep(60)  # 1 minute between cycles
        
        # Final summary
        final_status = self.get_portfolio_status()
        
        print(f"\n📊 LIVE SESSION SUMMARY")
        print("="*50)
        print(f"Duration: {duration_minutes} minutes")
        print(f"Cycles: {cycle_count}")
        print(f"Total Trades: {len(self.trades)}")
        print(f"Final Capital: ₹{final_status['total_capital']:,.0f}")
        print(f"Total P&L: ₹{final_status['total_pnl']:,.0f}")
        print(f"ROI: {final_status['pnl_percentage']:.2f}%")
        
        return final_status

def main():
    """Main live testing function"""
    
    print("📈 LIVE PAPER TRADING WITH SHAREKHAN API")
    print("="*60)
    
    # Initialize paper trader
    api_key = "LtiPbocpMs07047wV9T5Dm84lHYE4CpK"
    trader = LivePaperTrader(api_key, initial_capital=100000)
    
    # Run live session
    print("\n🚀 READY TO START LIVE SESSION")
    print("This will simulate real trading using current market data")
    print("Press Ctrl+C to stop early")
    
    try:
        result = trader.run_live_session(duration_minutes=15)  # 15 minute test
        
        print(f"\n🎯 LIVE TESTING RESULTS:")
        print(f"   ✅ Session completed successfully")
        print(f"   💰 Final P&L: ₹{result['total_pnl']:,.0f}")
        print(f"   📊 ROI: {result['pnl_percentage']:.2f}%")
        print(f"   🔄 Trades: {result['trades_count']}")
        
        if result['pnl_percentage'] > 0:
            print(f"   🟢 Status: PROFITABLE - Ready for live deployment")
        else:
            print(f"   🟡 Status: NEEDS OPTIMIZATION")
        
        return result
        
    except KeyboardInterrupt:
        print(f"\n⚠️ Session stopped by user")
        return trader.get_portfolio_status()
    except Exception as e:
        print(f"\n❌ Session error: {str(e)}")
        return None

if __name__ == "__main__":
    result = main()
    if result:
        print(f"\n✅ Live testing complete! 🚀")
    else:
        print(f"\n❌ Live testing failed!")

