"""
Configuration file for the Parallel Channel Trading Strategy

Modify these parameters to customize the strategy behavior
without changing the main implementation code.
"""

import os

# Strategy Parameters
STRATEGY_CONFIG = {
    # Rolling window size for channel calculation
    # Default: 60 (60 days for daily data, 60 hours for hourly data, etc.)
    'window_size': 60,
    
    # Distance from channel boundary to trigger entry (as decimal)
    # Default: 0.02 (2%)
    'threshold_distance': 0.02,
    
    # Take profit percentage (as decimal)
    # Default: 0.10 (10%)
    'take_profit': 0.10,
    
    # Stop loss percentage (as decimal)
    # Default: 0.08 (8%)
    'stop_loss': 0.08,
    
    # Capital allocation per trade (as decimal)
    # Default: 1.0 (100% of available capital)
    'capital_allocation': 1.0
}

# Data Loading Configuration
DATA_CONFIG = {
    # Default data period for backtesting
    'default_period': '5y',
    
    # Default data interval
    'default_interval': '1d',
    
    # Maximum data points to load (to prevent memory issues)
    'max_data_points': 5000,
    
    # Data sources (yfinance or kite)
    'data_source': 'yfinance'
}

# Kite Connect Configuration (read from environment)
KITE_CONFIG = {
    'api_key': os.getenv('KITE_API_KEY', ''),
    'api_secret': os.getenv('KITE_API_SECRET', ''),
    'redirect_url': os.getenv('KITE_REDIRECT_URL', ''),
    'access_token': os.getenv('KITE_ACCESS_TOKEN', ''),
    'exchange': os.getenv('KITE_EXCHANGE', 'NSE'),
}

# Backtesting Configuration
BACKTEST_CONFIG = {
    # Initial capital for backtesting
    'initial_capital': 10000,
    
    # Commission rate (as decimal)
    'commission_rate': 0.001,  # 0.1%
    
    # Slippage (as decimal)
    'slippage': 0.0005,  # 0.05%
    
    # Enable/disable commission and slippage
    'include_trading_costs': False
}

# Visualization Configuration
VISUALIZATION_CONFIG = {
    # Figure size for plots
    'figure_size': (15, 12),
    
    # Colors for different elements
    'colors': {
        'price': 'black',
        'upper_channel': 'red',
        'lower_channel': 'green',
        'long_entry': 'green',
        'short_entry': 'red',
        'profitable_exit': 'green',
        'loss_exit': 'red',
        'portfolio_value': 'blue'
    },
    
    # Marker sizes
    'marker_sizes': {
        'entry': 100,
        'exit': 80,
        'channel': 10
    },
    
    # Alpha values for transparency
    'alpha_values': {
        'price': 0.7,
        'channel': 0.3,
        'entry_exit': 0.8
    }
}

# Performance Metrics Configuration
METRICS_CONFIG = {
    # Risk-free rate for Sharpe ratio calculation (annual)
    'risk_free_rate': 0.02,  # 2%
    
    # Minimum number of trades for meaningful statistics
    'min_trades_for_stats': 10,
    
    # Confidence level for statistical tests
    'confidence_level': 0.95
}

# File Output Configuration
OUTPUT_CONFIG = {
    # Default output directory
    'output_directory': './output',
    
    # File naming conventions
    'file_patterns': {
        'trades': '{ticker}_{date}_trades.csv',
        'performance': '{ticker}_{date}_performance.json',
        'charts': '{ticker}_{date}_chart.png'
    },
    
    # CSV export options
    'csv_options': {
        'index': False,
        'date_format': '%Y-%m-%d %H:%M:%S'
    }
}

# Asset-Specific Configurations
ASSET_CONFIGS = {
    # Stock-specific settings
    'stocks': {
        'default_period': '10y',
        'default_interval': '1d',
        'min_window_size': 30,
        'max_window_size': 120
    },
    
    # Crypto-specific settings
    'crypto': {
        'default_period': '3y',
        'default_interval': '1d',
        'min_window_size': 20,
        'max_window_size': 90,
        'volatility_adjustment': 1.5  # Adjust thresholds for crypto volatility
    }
}

# Parameter Optimization Settings
OPTIMIZATION_CONFIG = {
    # Parameter ranges for optimization
    'parameter_ranges': {
        'window_size': [20, 30, 45, 60, 90, 120],
        'threshold_distance': [0.01, 0.015, 0.02, 0.025, 0.03],
        'take_profit': [0.05, 0.08, 0.10, 0.12, 0.15],
        'stop_loss': [0.04, 0.06, 0.08, 0.10, 0.12]
    },
    
    # Optimization objective
    'objective': 'sharpe_ratio',  # Options: 'total_return', 'sharpe_ratio', 'max_drawdown'
    
    # Number of optimization iterations
    'max_iterations': 100,
    
    # Cross-validation folds
    'cv_folds': 3
}

# Logging Configuration
LOGGING_CONFIG = {
    # Log level
    'level': 'INFO',  # Options: DEBUG, INFO, WARNING, ERROR, CRITICAL
    
    # Log format
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    
    # Log file
    'file': 'strategy.log',
    
    # Console output
    'console': True
}

def get_strategy_config():
    """Get the main strategy configuration"""
    return STRATEGY_CONFIG.copy()

def get_data_config():
    """Get the data loading configuration"""
    return DATA_CONFIG.copy()

def get_kite_config():
    """Get Kite Connect configuration from environment"""
    return KITE_CONFIG.copy()

def get_backtest_config():
    """Get the backtesting configuration"""
    return BACKTEST_CONFIG.copy()

def get_asset_config(asset_type):
    """Get asset-specific configuration"""
    if asset_type.lower() in ['crypto', 'cryptocurrency']:
        return ASSET_CONFIGS['crypto'].copy()
    else:
        return ASSET_CONFIGS['stocks'].copy()

def validate_config():
    """Validate configuration parameters"""
    errors = []
    
    # Validate strategy parameters
    if STRATEGY_CONFIG['window_size'] <= 0:
        errors.append("window_size must be positive")
    
    if not (0 < STRATEGY_CONFIG['threshold_distance'] < 1):
        errors.append("threshold_distance must be between 0 and 1")
    
    if not (0 < STRATEGY_CONFIG['take_profit'] < 1):
        errors.append("take_profit must be between 0 and 1")
    
    if not (0 < STRATEGY_CONFIG['stop_loss'] < 1):
        errors.append("stop_loss must be between 0 and 1")
    
    if not (0 < STRATEGY_CONFIG['capital_allocation'] <= 1):
        errors.append("capital_allocation must be between 0 and 1")
    
    # Validate backtest parameters
    if BACKTEST_CONFIG['initial_capital'] <= 0:
        errors.append("initial_capital must be positive")
    
    if BACKTEST_CONFIG['commission_rate'] < 0:
        errors.append("commission_rate cannot be negative")
    
    if BACKTEST_CONFIG['slippage'] < 0:
        errors.append("slippage cannot be negative")
    
    if errors:
        raise ValueError(f"Configuration validation failed: {'; '.join(errors)}")
    
    return True

# Validate configuration on import
try:
    validate_config()
except ValueError as e:
    print(f"Warning: Configuration validation failed: {e}")
    print("Please check your configuration parameters.")
