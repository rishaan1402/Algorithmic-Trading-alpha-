# Advanced Trading Strategy Suite

A comprehensive quantitative trading system featuring multiple strategies including parallel channel analysis, options trading, multi-timeframe analysis, and Indian market integration. This project includes backtesting frameworks, live trading capabilities, and extensive performance analysis tools.

## 🚀 Features

### Core Strategies
- **Parallel Channel Strategy**: Dynamic channel construction using rolling linear regression on highs and lows
- **Options Enhanced Strategy**: Advanced options trading with volatility analysis and risk management
- **Multi-Timeframe Strategy**: Simultaneous analysis across multiple timeframes for better entry/exit signals
- **Indian Market Integration**: Specialized strategies for NSE stocks and Nifty options

### Trading Capabilities
- **Multi-Asset Support**: Stocks (AAPL, MSFT, Indian stocks), Cryptocurrencies (BTC-USD, ETH-USD), and Options
- **Live Trading Integration**: Sharekhan API integration for live paper trading and real-time execution
- **Backtesting Framework**: Comprehensive historical analysis with detailed performance metrics
- **Risk Management**: Configurable stop-loss, take-profit, and position sizing

### Analysis & Visualization
- **Performance Analytics**: Total return, win rate, Sharpe ratio, maximum drawdown
- **Trade Visualization**: Interactive charts with price action, channels, and trade markers
- **Multi-Year Analysis**: Extensive backtesting on 1-5 year historical data
- **Options Performance**: Detailed options strategy analysis with Greeks consideration

### Technical Features
- **Configurable Parameters**: Adjustable window sizes, thresholds, and risk parameters
- **Multiple Brokers**: Support for various brokers including Sharekhan integration
- **QuantConnect Integration**: Ready-to-deploy strategies for QuantConnect platform
- **Comprehensive Logging**: Detailed trade logs and performance tracking

## Strategy Logic

### Channel Construction
1. **Rolling Window**: Uses a configurable window (default: 60 periods) relative to the chart timeframe
2. **Local Extrema Detection**: Identifies local highs and lows within each window
3. **Linear Regression**: Fits separate regression lines to highs (resistance) and lows (support)
4. **Dynamic Projection**: Projects channels forward to current price levels

### Trade Execution
- **Long Entry**: When price approaches within threshold distance of the lower channel boundary
- **Short Entry**: When price approaches within threshold distance of the upper channel boundary
- **Take Profit**: Exit at +10% (configurable)
- **Stop Loss**: Exit at -8% (configurable)

## 📦 Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/advanced-trading-strategy-suite.git
   cd advanced-trading-strategy-suite
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **For Backtrader strategies** (optional):
   ```bash
   pip install -r requirements_backtrader.txt
   ```

## 🎯 Quick Start

### 1. Parallel Channel Strategy
```python
python run_strategy.py
```

### 2. Options Enhanced Strategy
```python
python run_options_enhanced.py
```

### 3. Multi-Timeframe Strategy
```python
python run_multi_timeframe.py
```

### 4. Indian Market Testing
```python
python run_indian_market_tests.py
```

### 5. Sharekhan Live Trading
```python
python sharekhan_live_test.py
```

## 📚 Detailed Usage

### Parallel Channel Strategy

```python
from parallel_channel_strategy import ParallelChannelStrategy

# Initialize strategy with default parameters
strategy = ParallelChannelStrategy(
    window_size=60,           # Rolling window size
    threshold_distance=0.02,  # 2% from channel boundary
    take_profit=0.10,         # 10% take profit
    stop_loss=0.08            # 8% stop loss
)

# Load data for a stock
data = strategy.load_data("AAPL", period="5y", interval="1d")

# Run backtest
results = strategy.backtest(data)

# Display results
strategy.print_results(results)

# Create visualization
strategy.plot_results(data, results)

# Save trade log
strategy.save_trades_to_csv("aapl_trades.csv")
```

### Parameter Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| `window_size` | 60 | Rolling window for channel calculation |
| `threshold_distance` | 0.02 | Distance from channel boundary to trigger entry (2%) |
| `take_profit` | 0.10 | Take profit percentage (10%) |
| `stop_loss` | 0.08 | Stop loss percentage (8%) |
| `capital_allocation` | 1.0 | Capital allocation per trade (100%) |

### Data Sources

The strategy uses **Yahoo Finance** (`yfinance`) for data loading:

- **Stocks**: AAPL, MSFT, GOOGL, TSLA, etc.
- **Cryptocurrencies**: BTC-USD, ETH-USD, ADA-USD, etc.
- **Timeframes**: 1m, 5m, 15m, 1h, 1d, 1wk, 1mo
- **Periods**: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max

### Example: Stock Trading

```python
# Test on Apple stock with 5 years of daily data
strategy = ParallelChannelStrategy()
aapl_data = strategy.load_data("AAPL", period="5y", interval="1d")
results = strategy.backtest(aapl_data)
strategy.plot_results(aapl_data, results)
```

### Example: Crypto Trading

```python
# Test on Bitcoin with 3 years of daily data
strategy = ParallelChannelStrategy()
btc_data = strategy.load_data("BTC-USD", period="3y", interval="1d")
results = strategy.backtest(btc_data)
strategy.plot_results(btc_data, results)
```

## Outputs

### Performance Metrics
- **Total Return**: Overall strategy performance
- **Win Rate**: Percentage of profitable trades
- **Average Trade Return**: Mean return per trade
- **Maximum Drawdown**: Largest peak-to-trough decline
- **Trade Count**: Total number of trades executed

### Trade Log
Detailed CSV export containing:
- Entry/exit dates and prices
- Position type (long/short)
- PnL and percentage return
- Trade outcome (win/loss)

### Visualizations
1. **Price Chart**: Shows price action with parallel channels and trade markers
2. **Portfolio Value**: Tracks portfolio performance over time
3. **Trade Markers**: Entry (triangles) and exit (circles) points

## Advanced Usage

### Custom Parameter Optimization

```python
# Test different parameter combinations
for window in [30, 60, 90]:
    for threshold in [0.01, 0.02, 0.03]:
        strategy = ParallelChannelStrategy(
            window_size=window,
            threshold_distance=threshold
        )
        results = strategy.backtest(data)
        print(f"Window: {window}, Threshold: {threshold}, Return: {results['total_return']:.2%}")
```

### Multi-Timeframe Analysis

```python
# Compare different timeframes
timeframes = ["1d", "1h", "15m"]
for tf in timeframes:
    data = strategy.load_data("AAPL", period="1y", interval=tf)
    results = strategy.backtest(data)
    print(f"{tf} timeframe - Return: {results['total_return']:.2%}")
```

## Technical Details

### Channel Calculation Algorithm
1. **Extrema Detection**: Uses rolling window to find local highs and lows
2. **Regression Fitting**: Applies linear regression to high and low points separately
3. **Forward Projection**: Projects regression lines to current time for real-time levels

### Trade Management
- **Position Sizing**: Configurable capital allocation per trade
- **Risk Management**: Fixed stop-loss and take-profit levels
- **Exit Logic**: Automatic exit on TP/SL or channel break

### Performance Optimization
- **Efficient Data Processing**: Optimized for multi-year historical data
- **Memory Management**: Minimal memory footprint for large datasets
- **Fast Execution**: Suitable for local PC deployment

## 📁 Project Structure

```
advanced-trading-strategy-suite/
├── 📊 Core Strategies/
│   ├── parallel_channel_strategy.py          # Main parallel channel strategy
│   ├── options_enhanced_strategy.py          # Options trading strategy
│   ├── multi_timeframe_strategy.py           # Multi-timeframe analysis
│   └── aggressive_options_strategy.py        # High-risk options strategy
├── 🔗 Broker Integration/
│   ├── sharekhan_live_options_trading.py     # Sharekhan API integration
│   ├── sharekhan_live_test.py               # Live trading tests
│   └── indian_market_integration.py         # Indian market specific
├── 📈 Backtesting & Analysis/
│   ├── comprehensive_demo.py                 # Complete demo
│   ├── analyze_options_performance.py       # Performance analysis
│   └── three_year_compound_backtest.py      # Long-term backtesting
├── 🚀 Run Scripts/
│   ├── run_strategy.py                       # Run parallel channel
│   ├── run_options_enhanced.py              # Run options strategy
│   ├── run_multi_timeframe.py               # Run multi-timeframe
│   └── run_indian_market_tests.py           # Run Indian market tests
├── 📊 Performance Reports/
│   ├── *.md files                           # Detailed performance analysis
│   └── *.csv files                          # Trade logs and results
└── ⚙️ Configuration/
    ├── requirements.txt                      # Main dependencies
    ├── requirements_backtrader.txt          # Backtrader dependencies
    └── config.py                            # Configuration settings
```

## 🔧 Requirements

- **Python**: 3.9 or higher
- **Core Dependencies**: pandas, numpy, scikit-learn, yfinance, matplotlib
- **Trading Dependencies**: backtrader, zipline (optional)
- **API Integration**: requests, websocket-client
- **System**: Windows, macOS, or Linux
- **Memory**: Minimum 4GB RAM (8GB+ recommended for large datasets)
- **Internet**: Required for live data and API connections

## Limitations

- **Historical Data Only**: Designed for backtesting, not live trading
- **Single Asset**: One asset per strategy instance
- **Fixed Parameters**: No adaptive parameter optimization
- **Market Conditions**: Performance varies with market volatility and trends

## Future Enhancements

- **Multi-Asset Portfolio**: Support for multiple assets simultaneously
- **Dynamic Parameters**: Adaptive threshold and window sizing
- **Real-Time Trading**: Live market data integration
- **Advanced Analytics**: Sharpe ratio, Sortino ratio, and other metrics
- **Machine Learning**: ML-based parameter optimization

## License

This project is provided as-is for educational and research purposes. Use at your own risk in live trading environments.

## Disclaimer

This software is for educational purposes only. Past performance does not guarantee future results. Trading involves risk and may result in financial loss. Always conduct thorough testing before using any strategy with real capital.
