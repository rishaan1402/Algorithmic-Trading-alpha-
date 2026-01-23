#!/usr/bin/env python3
"""
Run OptionsEnhancedStrategy with REAL option prices from Kite Connect.

This script demonstrates:
1. Fetching historical option data for backtesting
2. Using real option prices instead of synthetic Black-Scholes estimates
3. Running paper trading with live option quotes
"""

import argparse
from datetime import datetime, timedelta
from dotenv import load_dotenv

from data_providers import KiteDataProvider, KiteInstrumentConfig
from kite_client import KiteClient
from kite_options import load_nfo_instruments
from options_enhanced_strategy import OptionsEnhancedStrategy
from real_kite_options_provider import RealKiteOptionsProvider, OptionKey


def run_backtest_with_real_options(
    ticker: str,
    exchange: str,
    instrument_type: str,
    instruments_cache: str,
    nfo_cache: str,
    initial_capital: float,
    start_date: datetime,
    end_date: datetime,
):
    """
    Run a backtest using real historical option prices.
    """
    print(f"\n{'='*80}")
    print("BACKTEST WITH REAL OPTION PRICES")
    print(f"{'='*80}\n")
    
    load_dotenv()
    
    # Initialize Kite client
    try:
        kite_client = KiteClient.from_env()
        profile = kite_client.get_profile()
        print(f"✓ Authenticated as: {profile['user_name']}")
    except Exception as e:
        print(f"\n❌ Authentication failed: {e}")
        print("\n" + "="*80)
        print("TO FIX: You need to regenerate your Kite access token")
        print("="*80)
        print("\nSteps:")
        print("1. Run: python kite_auth_cli.py")
        print("2. Open the URL in your browser and login to Kite")
        print("3. Copy the 'request_token' from the redirect URL")
        print("4. Run: python update_kite_token.py <request_token>")
        print("\nOr manually:")
        print("1. python kite_auth_cli.py --request-token <your_token>")
        print("2. Copy the access token and add to .env: KITE_ACCESS_TOKEN=<token>")
        print("\n" + "="*80)
        raise
    
    # Setup data providers
    instrument_config = KiteInstrumentConfig(
        exchange=exchange,
        instrument_type=instrument_type,
        cache_path=instruments_cache,
    )
    data_provider = KiteDataProvider(kite_client, instrument_config)
    
    # Initialize real options provider
    options_provider = RealKiteOptionsProvider(kite_client.kite)
    
    # Load NFO instruments
    nfo_df = load_nfo_instruments(kite_client, cache_path=nfo_cache)
    options_provider.load_nfo_instruments(nfo_df)
    print(f"✓ Loaded {len(nfo_df)} NFO instruments")
    
    # Load historical candles for a REAL NIFTY contract (ATM weekly CE)
    print("\n📊 Loading historical option data...")

    # Map display ticker to NFO underlying name
    if ticker.upper().startswith("NIFTY"):
        underlying_name = "NIFTY"
    elif ticker.upper().startswith("BANKNIFTY"):
        underlying_name = "BANKNIFTY"
    else:
        underlying_name = ticker.upper()

    # Filter NFO instruments for this underlying
    nifty_opts = nfo_df[
        (nfo_df["name"] == underlying_name)
        & (nfo_df["instrument_type"].isin(["CE", "PE"]))
    ]

    if nifty_opts.empty:
        print(f"  No NFO options found for underlying '{underlying_name}'. Skipping option load.")
        option_key = None
    else:
        # Choose the first expiry >= start_date
        # Expiry in instruments file is usually a string; convert to date for comparison
        import pandas as pd
        expiry_dates = pd.to_datetime(nifty_opts["expiry"]).dt.date
        future_expiries = sorted(
            {e for e in expiry_dates if e >= start_date.date()}
        )
        if not future_expiries:
            print("  No suitable expiries in NFO for this backtest window. Skipping option load.")
            option_key = None
        else:
            expiry = future_expiries[0]

            # Get approximate ATM strike from underlying close near start_date
            spot_df = data_provider.get_ohlcv(
                ticker,
                start=start_date,
                end=start_date + timedelta(days=1),
                interval="1d",
            )
            if spot_df.empty:
                print("  Could not get underlying price for ATM selection. Skipping option load.")
                option_key = None
            else:
                spot = float(spot_df["Close"].iloc[-1])
                strikes = sorted(
                    {float(s) for s in nifty_opts[nifty_opts["expiry"] == expiry]["strike"]}
                )
                if not strikes:
                    print("  No strikes found for chosen expiry. Skipping option load.")
                    option_key = None
                else:
                    atm_strike = min(strikes, key=lambda s: abs(s - spot))

                    option_key = OptionKey(
                        underlying=underlying_name,
                        expiry=str(expiry),  # YYYY-MM-DD
                        strike=atm_strike,
                        option_type="CE",  # ATM call
                    )

                    print(f"  Loading data for: {option_key}")
                    try:
                        options_provider.load_historical_candles(
                            option_key,
                            start=start_date,
                            end=end_date,
                            interval="15minute",
                        )
                    except Exception as e:
                        print(f"  Warning: Could not load historical data: {e}")
                        option_key = None
    
    # Initialize strategy with real options provider
    strategy = OptionsEnhancedStrategy(
        ticker=ticker,
        initial_capital=initial_capital,
        data_provider=data_provider,
        data_source="kite",
        options_provider=options_provider  # THIS is the key line!
    )
    
    print(f"\n🚀 Running backtest for {ticker}...")
    print(f"   Period: {start_date.date()} to {end_date.date()}")
    print(f"   Capital: ₹{initial_capital:,.0f}")
    
    # Run the backtest
    strategy.load_multi_timeframe_data(ticker)
    strategy.backtest(ticker)
    
    # Print results
    print(f"\n{'='*80}")
    print("BACKTEST RESULTS (REAL OPTION PRICES)")
    print(f"{'='*80}\n")
    strategy.print_options_results()
    
    return strategy


def run_paper_trading_with_real_options(
    ticker: str,
    exchange: str,
    instrument_type: str,
    instruments_cache: str,
    nfo_cache: str,
    initial_capital: float,
):
    """
    Run paper trading using live option quotes from Kite.
    """
    print(f"\n{'='*80}")
    print("PAPER TRADING WITH REAL OPTION PRICES")
    print(f"{'='*80}\n")
    
    load_dotenv()
    
    # Initialize Kite client
    try:
        kite_client = KiteClient.from_env()
        profile = kite_client.get_profile()
        print(f"✓ Authenticated as: {profile['user_name']}")
    except Exception as e:
        print(f"\n❌ Authentication failed: {e}")
        print("\n" + "="*80)
        print("TO FIX: You need to regenerate your Kite access token")
        print("="*80)
        print("\nSteps:")
        print("1. Run: python kite_auth_cli.py")
        print("2. Open the URL in your browser and login to Kite")
        print("3. Copy the 'request_token' from the redirect URL")
        print("4. Run: python update_kite_token.py <request_token>")
        print("\nOr manually:")
        print("1. python kite_auth_cli.py --request-token <your_token>")
        print("2. Copy the access token and add to .env: KITE_ACCESS_TOKEN=<token>")
        print("\n" + "="*80)
        raise
    
    # Setup data providers
    instrument_config = KiteInstrumentConfig(
        exchange=exchange,
        instrument_type=instrument_type,
        cache_path=instruments_cache,
    )
    data_provider = KiteDataProvider(kite_client, instrument_config)
    
    # Initialize real options provider
    options_provider = RealKiteOptionsProvider(kite_client.kite)
    
    # Load NFO instruments
    nfo_df = load_nfo_instruments(kite_client, cache_path=nfo_cache)
    options_provider.load_nfo_instruments(nfo_df)
    print(f"✓ Loaded {len(nfo_df)} NFO instruments")
    
    # Initialize strategy with real options provider
    strategy = OptionsEnhancedStrategy(
        ticker=ticker,
        initial_capital=initial_capital,
        data_provider=data_provider,
        data_source="kite",
        options_provider=options_provider  # THIS enables real-time option pricing!
    )
    
    # For paper trading, use shorter 1D period to avoid Kite's 2000-day limit issues
    # Strategy can work with just 4H, 1H, and 15M if 1D fails
    strategy.timeframes['1D']['period'] = '365d'  # 1 year should be safe
    
    print(f"\n🚀 Starting paper trading for {ticker}...")
    print(f"   Capital: ₹{initial_capital:,.0f}")
    print(f"   Using REAL option LTP from Kite Connect")
    print(f"\n   Press Ctrl+C to stop\n")
    
    # Simple paper trading loop
    import time
    iteration = 0
    while True:
        iteration += 1
        print(f"\n{'─'*80}")
        print(f"Iteration {iteration} @ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        try:
            # Load fresh data
            strategy.load_multi_timeframe_data(ticker)
            if not strategy.calculate_all_timeframe_channels():
                print("⚠ Insufficient data for channel calculation")
                time.sleep(60)
                continue
            
            # Get current price
            ltp_info = kite_client.get_ltp_by_symbol(ticker, exchange=exchange)
            current_price = ltp_info.get("last_price")
            if current_price is None:
                print("⚠ LTP unavailable")
                time.sleep(60)
                continue
            
            print(f"💰 Current Price: ₹{current_price:,.2f}")
            
            current_date = datetime.now()
            
            # Manage existing positions
            strategy.manage_options_positions(current_price, current_date)
            
            # Check for new signals
            open_positions = [
                pos for pos in strategy.options_positions if pos.get("status") == "open"
            ]
            print(f"📊 Open Positions: {len(open_positions)}/{strategy.max_concurrent_positions}")
            
            if len(open_positions) < strategy.max_concurrent_positions:
                analysis = strategy.check_multi_timeframe_options_conditions(
                    current_price, current_date
                )
                if analysis:
                    signal_type = analysis.get('signal_type', 'unknown').upper()
                    signal_quality = analysis.get('signal_quality', 0)
                    confirmation_count = analysis.get('confirmation_count', 0)
                    is_lower_tf = analysis.get('is_lower_tf_signal', False)
                    lower_tf_count = analysis.get('lower_tf_count', 0)
                    upper_tf_count = analysis.get('upper_tf_count', 0)
                    
                    print(f"🔔 Signal detected: {signal_type}")
                    print(f"   Quality: {signal_quality:.1f}")
                    print(f"   Total Confirmations: {confirmation_count}")
                    print(f"   Lower TF (15M/1H): {lower_tf_count} | Upper TF (4H/1D): {upper_tf_count}")
                    if is_lower_tf:
                        print(f"   ⚡ Lower TF signal - executing immediately with smaller size")
                    if upper_tf_count > 0:
                        print(f"   📈 Upper TF signal - larger position size")
                    
                    strategy.execute_options_trade(current_price, current_date, analysis)
            
            # Display portfolio status
            print(f"\n💼 Portfolio Value: ₹{strategy.portfolio_value:,.2f}")
            print(f"   Total P&L: ₹{strategy.portfolio_value - initial_capital:,.2f} "
                  f"({(strategy.portfolio_value / initial_capital - 1) * 100:+.2f}%)")
            
        except KeyboardInterrupt:
            print("\n\n⏹ Stopping paper trading...")
            break
        except Exception as e:
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()
        
        time.sleep(60)  # Wait 60 seconds before next iteration
    
    # Final results
    print(f"\n{'='*80}")
    print("PAPER TRADING RESULTS")
    print(f"{'='*80}\n")
    strategy.print_options_results()
    
    return strategy


def main():
    parser = argparse.ArgumentParser(
        description="Run OptionsEnhancedStrategy with REAL option prices from Kite"
    )
    parser.add_argument("--mode", choices=["backtest", "paper"], default="backtest",
                        help="Mode: backtest (historical) or paper (live)")
    parser.add_argument("--ticker", type=str, default="NIFTY 50",
                        help="Underlying ticker (e.g., 'NIFTY 50')")
    parser.add_argument("--exchange", type=str, default="NSE", help="Exchange")
    parser.add_argument("--instrument-type", type=str, default="INDEX",
                        help="Instrument type")
    parser.add_argument("--instruments-cache", type=str, default="instruments_nse.csv",
                        help="Instruments cache file")
    parser.add_argument("--nfo-cache", type=str, default="instruments_nfo.csv",
                        help="NFO instruments cache file")
    parser.add_argument("--capital", type=float, default=100000.0,
                        help="Initial capital")
    parser.add_argument("--start-date", type=str, default=None,
                        help="Backtest start date (YYYY-MM-DD)")
    parser.add_argument("--end-date", type=str, default=None,
                        help="Backtest end date (YYYY-MM-DD)")
    
    args = parser.parse_args()
    
    if args.mode == "backtest":
        # Parse dates
        if args.start_date:
            start_date = datetime.strptime(args.start_date, "%Y-%m-%d")
        else:
            start_date = datetime.now() - timedelta(days=365)  # Default: 1 year ago
        
        if args.end_date:
            end_date = datetime.strptime(args.end_date, "%Y-%m-%d")
        else:
            end_date = datetime.now()
        
        run_backtest_with_real_options(
            ticker=args.ticker,
            exchange=args.exchange,
            instrument_type=args.instrument_type,
            instruments_cache=args.instruments_cache,
            nfo_cache=args.nfo_cache,
            initial_capital=args.capital,
            start_date=start_date,
            end_date=end_date,
        )
    else:  # paper trading
        run_paper_trading_with_real_options(
            ticker=args.ticker,
            exchange=args.exchange,
            instrument_type=args.instrument_type,
            instruments_cache=args.instruments_cache,
            nfo_cache=args.nfo_cache,
            initial_capital=args.capital,
        )


if __name__ == "__main__":
    raise SystemExit(main())
