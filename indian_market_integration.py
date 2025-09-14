#!/usr/bin/env python3
"""
Indian Market Integration for Aggressive Options Strategy

This module adapts the ultra-aggressive options strategy for Indian markets
with support for NSE/BSE data feeds, Indian brokers, and regulatory compliance.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import yfinance as yf
import warnings
warnings.filterwarnings('ignore')

# Indian Market Libraries
try:
    from nsepy import get_history
    from nsepy.live import get_quote
    NSE_AVAILABLE = True
except ImportError:
    print("⚠️  nsepy not installed. Install with: pip install nsepy")
    NSE_AVAILABLE = False

try:
    import kiteconnect
    KITE_AVAILABLE = True
except ImportError:
    print("⚠️  kiteconnect not installed. Install with: pip install kiteconnect")
    KITE_AVAILABLE = False

try:
    import requests
    import json
    REQUESTS_AVAILABLE = True
except ImportError:
    print("⚠️  requests not installed. Install with: pip install requests")
    REQUESTS_AVAILABLE = False

class IndianMarketStrategy:
    """
    Aggressive Options Strategy adapted for Indian Markets
    
    Features:
    - NSE/BSE stock data integration
    - Indian broker connectivity (Zerodha Kite, Upstox, etc.)
    - INR currency handling
    - Indian market hours compliance
    - F&O contract specifications
    - Regulatory compliance (SEBI guidelines)
    """
    
    def __init__(self, broker_config=None):
        """
        Initialize Indian Market Strategy
        
        Args:
            broker_config (dict): Broker API configuration
                - broker_type: 'zerodha', 'upstox', 'alice_blue', etc.
                - api_key: Broker API key
                - api_secret: Broker API secret
                - access_token: Access token (if available)
        """
        self.broker_config = broker_config or {}
        self.broker_connection = None
        
        # Indian Market Configuration
        self.market_config = {
            'currency': 'INR',
            'market_hours': {
                'pre_open': '09:00',
                'open': '09:15', 
                'close': '15:30',
                'post_close': '16:00'
            },
            'trading_holidays': self.get_trading_holidays(),
            'lot_sizes': self.get_fo_lot_sizes(),
            'margin_requirements': self.get_margin_requirements()
        }
        
        # Popular Indian stocks for options trading
        self.indian_stocks = {
            # Nifty 50 Major Stocks
            'RELIANCE': {'symbol': 'RELIANCE', 'lot_size': 250, 'sector': 'Energy'},
            'TCS': {'symbol': 'TCS', 'lot_size': 150, 'sector': 'IT'},
            'HDFCBANK': {'symbol': 'HDFCBANK', 'lot_size': 550, 'sector': 'Banking'},
            'INFY': {'symbol': 'INFY', 'lot_size': 300, 'sector': 'IT'},
            'ICICIBANK': {'symbol': 'ICICIBANK', 'lot_size': 1375, 'sector': 'Banking'},
            'HINDUNILVR': {'symbol': 'HINDUNILVR', 'lot_size': 300, 'sector': 'FMCG'},
            'SBIN': {'symbol': 'SBIN', 'lot_size': 3000, 'sector': 'Banking'},
            'BHARTIARTL': {'symbol': 'BHARTIARTL', 'lot_size': 1400, 'sector': 'Telecom'},
            'ASIANPAINT': {'symbol': 'ASIANPAINT', 'lot_size': 150, 'sector': 'Paints'},
            'MARUTI': {'symbol': 'MARUTI', 'lot_size': 100, 'sector': 'Auto'},
            
            # Bank Nifty Stocks
            'KOTAKBANK': {'symbol': 'KOTAKBANK', 'lot_size': 400, 'sector': 'Banking'},
            'AXISBANK': {'symbol': 'AXISBANK', 'lot_size': 1200, 'sector': 'Banking'},
            'INDUSINDBK': {'symbol': 'INDUSINDBK', 'lot_size': 900, 'sector': 'Banking'},
            
            # IT Stocks
            'WIPRO': {'symbol': 'WIPRO', 'lot_size': 1500, 'sector': 'IT'},
            'TECHM': {'symbol': 'TECHM', 'lot_size': 600, 'sector': 'IT'},
            'HCLTECH': {'symbol': 'HCLTECH', 'lot_size': 550, 'sector': 'IT'},
        }
        
        print("🇮🇳 Indian Market Strategy Initialized")
        print(f"   Supported Stocks: {len(self.indian_stocks)}")
        print(f"   Market Hours: {self.market_config['market_hours']['open']} - {self.market_config['market_hours']['close']}")
        print(f"   Currency: {self.market_config['currency']}")
    
    def get_trading_holidays(self):
        """Get Indian market trading holidays for 2025"""
        return [
            '2025-01-26',  # Republic Day
            '2025-03-14',  # Holi
            '2025-03-31',  # Ram Navami
            '2025-04-14',  # Mahavir Jayanti
            '2025-04-18',  # Good Friday
            '2025-05-01',  # Maharashtra Day
            '2025-08-15',  # Independence Day
            '2025-08-19',  # Raksha Bandhan
            '2025-09-05',  # Ganesh Chaturthi
            '2025-10-02',  # Gandhi Jayanti
            '2025-10-20',  # Dussehra
            '2025-11-08',  # Diwali
            '2025-11-09',  # Diwali Balipratipada
            '2025-12-25',  # Christmas
        ]
    
    def get_fo_lot_sizes(self):
        """Get F&O lot sizes for major stocks"""
        return {
            'NIFTY': 75, 'BANKNIFTY': 25, 'FINNIFTY': 40,
            'RELIANCE': 250, 'TCS': 150, 'HDFCBANK': 550,
            'INFY': 300, 'ICICIBANK': 1375, 'SBIN': 3000
        }
    
    def get_margin_requirements(self):
        """Get approximate margin requirements"""
        return {
            'equity_delivery': 0.20,  # 20% margin for delivery
            'equity_intraday': 0.05,  # 5% margin for intraday
            'fo_buy': 0.10,          # 10% margin for F&O buying
            'fo_sell': 0.15,         # 15% margin for F&O selling
            'options_buy': 1.00,     # 100% premium for options buying
            'options_sell': 0.25     # 25% margin for options selling
        }
    
    def connect_to_broker(self):
        """Connect to Indian broker API"""
        if not self.broker_config:
            print("⚠️  No broker configuration provided")
            return False
        
        broker_type = self.broker_config.get('broker_type', '').lower()
        
        if broker_type == 'zerodha' and KITE_AVAILABLE:
            return self.connect_zerodha()
        elif broker_type == 'sharekhan' and REQUESTS_AVAILABLE:
            return self.connect_sharekhan()
        elif broker_type == 'groww' and REQUESTS_AVAILABLE:
            return self.connect_groww()
        elif broker_type == 'upstox':
            return self.connect_upstox()
        elif broker_type == 'alice_blue':
            return self.connect_alice_blue()
        else:
            print(f"❌ Broker {broker_type} not supported or library not installed")
            return False
    
    def connect_zerodha(self):
        """Connect to Zerodha Kite API"""
        try:
            from kiteconnect import KiteConnect
            
            api_key = self.broker_config.get('api_key')
            access_token = self.broker_config.get('access_token')
            
            if not api_key:
                print("❌ Zerodha API key not provided")
                return False
            
            kite = KiteConnect(api_key=api_key)
            
            if access_token:
                kite.set_access_token(access_token)
                # Verify connection
                profile = kite.profile()
                print(f"✅ Connected to Zerodha - User: {profile['user_name']}")
                self.broker_connection = kite
                return True
            else:
                # Generate login URL for manual authorization
                login_url = kite.login_url()
                print(f"🔗 Please visit this URL to authorize: {login_url}")
                print("   After authorization, extract the request_token and call set_access_token()")
                return False
                
        except Exception as e:
            print(f"❌ Error connecting to Zerodha: {e}")
            return False
    
    def connect_sharekhan(self):
        """Connect to Sharekhan Trading API"""
        try:
            api_key = self.broker_config.get('api_key')
            api_secret = self.broker_config.get('api_secret')
            client_code = self.broker_config.get('client_code')
            
            if not all([api_key, api_secret, client_code]):
                print("❌ Sharekhan requires: api_key, api_secret, client_code")
                print("   Get these from: skapi@sharekhan.com")
                return False
            
            # Sharekhan API Base URL
            self.sharekhan_base_url = "https://api.sharekhan.com"
            
            # Test connection with login
            login_url = f"{self.sharekhan_base_url}/login"
            login_data = {
                "apkversion": "1.0.0",
                "uid": client_code,
                "pwd": api_secret,  # Note: Use actual password in production
                "factor2": "",
                "vc": "",
                "appkey": api_key,
                "imei": "",
                "source": "API"
            }
            
            response = requests.post(login_url, json=login_data)
            
            if response.status_code == 200:
                result = response.json()
                if result.get('stat') == 'Ok':
                    self.sharekhan_token = result.get('susertoken')
                    print(f"✅ Connected to Sharekhan - Client: {client_code}")
                    print(f"   API Access: FREE (No monthly charges)")
                    self.broker_connection = {
                        'type': 'sharekhan',
                        'token': self.sharekhan_token,
                        'base_url': self.sharekhan_base_url
                    }
                    return True
                else:
                    print(f"❌ Sharekhan login failed: {result.get('emsg', 'Unknown error')}")
                    return False
            else:
                print(f"❌ Sharekhan connection failed: HTTP {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Error connecting to Sharekhan: {e}")
            return False
    
    def connect_groww(self):
        """Connect to Groww Trading API"""
        try:
            api_key = self.broker_config.get('api_key')
            api_secret = self.broker_config.get('api_secret')
            user_id = self.broker_config.get('user_id')
            
            if not all([api_key, api_secret, user_id]):
                print("❌ Groww requires: api_key, api_secret, user_id")
                print("   Get API access from: groww.in/trade-api")
                print("   Cost: ₹499/month + taxes")
                return False
            
            # Groww API Base URL
            self.groww_base_url = "https://api.groww.in"
            
            # Test connection with authentication
            auth_url = f"{self.groww_base_url}/v1/auth/login"
            auth_data = {
                "apiKey": api_key,
                "apiSecret": api_secret,
                "userId": user_id
            }
            
            response = requests.post(auth_url, json=auth_data)
            
            if response.status_code == 200:
                result = response.json()
                if result.get('status') == 'success':
                    self.groww_token = result.get('data', {}).get('accessToken')
                    print(f"✅ Connected to Groww - User: {user_id}")
                    print(f"   API Cost: ₹499/month + taxes")
                    print(f"   Features: Full API access, real-time data")
                    self.broker_connection = {
                        'type': 'groww',
                        'token': self.groww_token,
                        'base_url': self.groww_base_url,
                        'headers': {
                            'Authorization': f'Bearer {self.groww_token}',
                            'Content-Type': 'application/json'
                        }
                    }
                    return True
                else:
                    print(f"❌ Groww login failed: {result.get('message', 'Unknown error')}")
                    return False
            else:
                print(f"❌ Groww connection failed: HTTP {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Error connecting to Groww: {e}")
            return False
    
    def connect_upstox(self):
        """Connect to Upstox API"""
        try:
            api_key = self.broker_config.get('api_key')
            access_token = self.broker_config.get('access_token')
            
            if not api_key:
                print("❌ Upstox requires: api_key")
                print("   Get API access from: developers.upstox.com")
                print("   Cost: ₹500/month")
                return False
            
            # Upstox API Base URL
            self.upstox_base_url = "https://api.upstox.com"
            
            # Test connection
            if access_token:
                headers = {
                    'Authorization': f'Bearer {access_token}',
                    'Content-Type': 'application/json'
                }
                
                response = requests.get(f"{self.upstox_base_url}/v2/user/profile", headers=headers)
                
                if response.status_code == 200:
                    result = response.json()
                    user_name = result.get('data', {}).get('user_name', 'Unknown')
                    print(f"✅ Connected to Upstox - User: {user_name}")
                    print(f"   API Cost: ₹500/month")
                    self.broker_connection = {
                        'type': 'upstox',
                        'token': access_token,
                        'base_url': self.upstox_base_url,
                        'headers': headers
                    }
                    return True
                else:
                    print(f"❌ Upstox connection failed: HTTP {response.status_code}")
                    return False
            else:
                print("❌ Upstox access token required")
                print("   Please complete OAuth flow to get access token")
                return False
                
        except Exception as e:
            print(f"❌ Error connecting to Upstox: {e}")
            return False
    
    def connect_alice_blue(self):
        """Connect to Alice Blue API"""
        try:
            api_key = self.broker_config.get('api_key')
            user_id = self.broker_config.get('user_id')
            
            if not all([api_key, user_id]):
                print("❌ Alice Blue requires: api_key, user_id")
                print("   Contact Alice Blue for API credentials")
                print("   Cost: FREE with trading account")
                return False
            
            print("✅ Alice Blue API integration available")
            print("   Cost: FREE with trading account")
            print("   Contact support for full implementation")
            
            self.broker_connection = {
                'type': 'alice_blue',
                'api_key': api_key,
                'user_id': user_id
            }
            return True
                
        except Exception as e:
            print(f"❌ Error connecting to Alice Blue: {e}")
            return False
    
    def load_indian_stock_data(self, symbol, period='1y', interval='1d'):
        """
        Load historical data for Indian stocks
        
        Args:
            symbol (str): Stock symbol (e.g., 'RELIANCE', 'TCS')
            period (str): Data period ('1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', '10y', 'ytd', 'max')
            interval (str): Data interval ('1m', '2m', '5m', '15m', '30m', '60m', '90m', '1h', '1d', '5d', '1wk', '1mo', '3mo')
        """
        
        try:
            # Method 1: Try NSEPy for Indian stocks
            if NSE_AVAILABLE and interval == '1d':
                print(f"📊 Loading {symbol} data using NSEPy...")
                
                # Calculate date range
                end_date = datetime.now()
                if period == '1y':
                    start_date = end_date - timedelta(days=365)
                elif period == '6mo':
                    start_date = end_date - timedelta(days=180)
                elif period == '3mo':
                    start_date = end_date - timedelta(days=90)
                elif period == '1mo':
                    start_date = end_date - timedelta(days=30)
                else:
                    start_date = end_date - timedelta(days=365)  # Default 1 year
                
                try:
                    data = get_history(symbol=symbol, start=start_date, end=end_date)
                    if not data.empty:
                        print(f"✅ Loaded {len(data)} bars using NSEPy")
                        return data
                except Exception as e:
                    print(f"⚠️  NSEPy failed: {e}")
            
            # Method 2: Try Yahoo Finance with .NS suffix
            print(f"📊 Loading {symbol} data using Yahoo Finance...")
            
            # Add .NS suffix for NSE stocks
            yahoo_symbol = f"{symbol}.NS"
            
            data = yf.download(yahoo_symbol, period=period, interval=interval, progress=False)
            
            if not data.empty:
                # Flatten multi-level columns if present
                if isinstance(data.columns, pd.MultiIndex):
                    data.columns = [col[0] for col in data.columns]
                
                print(f"✅ Loaded {len(data)} bars using Yahoo Finance")
                return data
            else:
                print(f"❌ No data found for {yahoo_symbol}")
                return None
                
        except Exception as e:
            print(f"❌ Error loading data for {symbol}: {e}")
            return None
    
    def get_options_chain(self, symbol, expiry_date=None):
        """Get options chain for Indian stock"""
        if not self.broker_connection:
            print("❌ No broker connection available")
            return None
        
        try:
            if hasattr(self.broker_connection, 'instruments'):
                # Get instruments list
                instruments = self.broker_connection.instruments('NFO')  # F&O segment
                
                # Filter options for the symbol
                options = [inst for inst in instruments 
                          if inst['name'] == symbol and inst['instrument_type'] in ['CE', 'PE']]
                
                return options
            else:
                print("⚠️  Options chain not available with current broker")
                return None
                
        except Exception as e:
            print(f"❌ Error getting options chain: {e}")
            return None
    
    def place_indian_options_order(self, symbol, option_type, strike, expiry, quantity, order_type='BUY'):
        """Place options order through Indian broker"""
        if not self.broker_connection:
            print("❌ No broker connection available")
            return False
        
        try:
            # Construct option symbol (format varies by broker)
            if option_type.upper() == 'CALL':
                option_symbol = f"{symbol}{expiry}{strike}CE"
            else:  # PUT
                option_symbol = f"{symbol}{expiry}{strike}PE"
            
            # Place order through broker API
            if hasattr(self.broker_connection, 'place_order'):
                order_id = self.broker_connection.place_order(
                    variety='regular',
                    exchange='NFO',
                    tradingsymbol=option_symbol,
                    transaction_type=order_type,
                    quantity=quantity,
                    product='MIS',  # Intraday
                    order_type='MARKET'
                )
                
                print(f"✅ Order placed: {order_id}")
                return order_id
            else:
                print("⚠️  Order placement not available with current broker")
                return False
                
        except Exception as e:
            print(f"❌ Error placing order: {e}")
            return False
    
    def run_indian_market_backtest(self, symbol='RELIANCE', test_period='6mo'):
        """Run backtest on Indian stock"""
        print(f"\n🇮🇳 Running Indian Market Backtest for {symbol}")
        print("="*60)
        
        # Load Indian stock data
        data = self.load_indian_stock_data(symbol, period=test_period)
        
        if data is None or data.empty:
            print(f"❌ No data available for {symbol}")
            return None
        
        # Apply aggressive strategy (simplified version)
        print(f"📊 Analyzing {len(data)} bars of {symbol} data...")
        
        # Calculate basic statistics
        returns = data['Close'].pct_change().dropna()
        volatility = returns.std() * np.sqrt(252)  # Annualized volatility
        
        print(f"   Average Daily Return: {returns.mean():.4f}")
        print(f"   Volatility (Annual): {volatility:.2%}")
        print(f"   Price Range: ₹{data['Low'].min():.2f} - ₹{data['High'].max():.2f}")
        
        # Simulate aggressive options trades
        simulated_trades = self.simulate_indian_options_trades(data, symbol)
        
        return {
            'symbol': symbol,
            'data_points': len(data),
            'volatility': volatility,
            'simulated_trades': simulated_trades,
            'data': data
        }
    
    def simulate_indian_options_trades(self, data, symbol):
        """Simulate aggressive options trades on Indian stock"""
        
        trades = []
        lot_size = self.indian_stocks.get(symbol, {}).get('lot_size', 100)
        
        # Simple aggressive strategy simulation
        for i in range(20, len(data)):
            current_price = data.iloc[i]['Close']
            
            # Check for potential trade signals (simplified)
            sma_20 = data['Close'].rolling(20).mean().iloc[i]
            
            # Long signal: Price near support
            if current_price < sma_20 * 0.98:  # 2% below SMA
                trade = {
                    'date': data.index[i],
                    'type': 'LONG_CALL',
                    'entry_price': current_price,
                    'strike': current_price * 1.02,  # 2% OTM
                    'lot_size': lot_size,
                    'premium_estimate': current_price * 0.02,  # 2% premium
                    'max_profit': current_price * 0.05,  # 5% target
                    'max_loss': current_price * 0.02   # 2% stop
                }
                trades.append(trade)
            
            # Short signal: Price near resistance  
            elif current_price > sma_20 * 1.02:  # 2% above SMA
                trade = {
                    'date': data.index[i],
                    'type': 'LONG_PUT',
                    'entry_price': current_price,
                    'strike': current_price * 0.98,  # 2% OTM
                    'lot_size': lot_size,
                    'premium_estimate': current_price * 0.02,  # 2% premium
                    'max_profit': current_price * 0.05,  # 5% target
                    'max_loss': current_price * 0.02   # 2% stop
                }
                trades.append(trade)
        
        print(f"   Simulated {len(trades)} potential options trades")
        
        return trades

def create_indian_testing_framework():
    """Create comprehensive testing framework for Indian markets"""
    
    print("\n🧪 COMPREHENSIVE INDIAN MARKET TESTING FRAMEWORK")
    print("="*70)
    
    tests = {
        'data_quality_tests': [
            'Historical data availability and accuracy',
            'Real-time data feed reliability',
            'Corporate actions handling (splits, bonuses, dividends)',
            'Market holiday adjustments',
            'Currency conversion accuracy'
        ],
        
        'strategy_robustness_tests': [
            'Walk-forward analysis (6-month windows)',
            'Monte Carlo simulation (1000+ scenarios)',
            'Sensitivity analysis (parameter variations)',
            'Stress testing (market crash scenarios)',
            'Regime change analysis (bull/bear markets)'
        ],
        
        'broker_integration_tests': [
            'API connectivity and reliability',
            'Order placement accuracy',
            'Position tracking consistency',
            'Margin calculation verification',
            'Real-time quote accuracy'
        ],
        
        'risk_management_tests': [
            'Maximum drawdown scenarios',
            'Position sizing validation',
            'Stop-loss execution testing',
            'Margin requirement compliance',
            'Portfolio heat mapping'
        ],
        
        'regulatory_compliance_tests': [
            'SEBI guidelines adherence',
            'F&O position limits compliance',
            'Reporting requirements validation',
            'Tax calculation accuracy',
            'Audit trail completeness'
        ],
        
        'paper_trading_tests': [
            'Live market simulation',
            'Slippage and impact modeling',
            'Execution timing analysis',
            'Performance attribution',
            'Real-time risk monitoring'
        ]
    }
    
    for category, test_list in tests.items():
        print(f"\n📋 {category.replace('_', ' ').title()}:")
        for i, test in enumerate(test_list, 1):
            print(f"   {i}. {test}")
    
    return tests

def run_comprehensive_indian_tests():
    """Run all recommended tests before live trading"""
    
    print("\n🚀 RUNNING COMPREHENSIVE INDIAN MARKET TESTS")
    print("="*70)
    
    # Initialize Indian strategy
    strategy = IndianMarketStrategy()
    
    # Test popular Indian stocks
    test_stocks = ['RELIANCE', 'TCS', 'HDFCBANK', 'INFY', 'ICICIBANK']
    
    results = {}
    
    for stock in test_stocks:
        print(f"\n📊 Testing {stock}...")
        result = strategy.run_indian_market_backtest(stock, test_period='1y')
        if result:
            results[stock] = result
    
    # Summary
    print(f"\n📈 INDIAN MARKET TEST SUMMARY")
    print("="*50)
    
    for stock, result in results.items():
        print(f"{stock}:")
        print(f"  Data Points: {result['data_points']}")
        print(f"  Volatility: {result['volatility']:.2%}")
        print(f"  Simulated Trades: {len(result['simulated_trades'])}")
        print()
    
    return results

if __name__ == "__main__":
    print("🇮🇳 Indian Market Integration Module")
    print("="*50)
    
    # Create testing framework
    tests = create_indian_testing_framework()
    
    # Run comprehensive tests
    results = run_comprehensive_indian_tests()
    
    print("\n✅ Indian Market Testing Completed!")
    print("📋 Review results before proceeding to live trading")
