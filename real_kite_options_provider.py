#!/usr/bin/env python3
"""
Real Kite Options Provider - Fetches actual option prices from Kite Connect API
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Optional, Tuple

from kiteconnect import KiteConnect


@dataclass(frozen=True)
class OptionKey:
    """Unique identifier for an options contract"""
    underlying: str
    expiry: str  # YYYY-MM-DD
    strike: float
    option_type: str  # 'CE' or 'PE'
    
    def __str__(self):
        return f"{self.underlying}_{self.expiry}_{self.strike}_{self.option_type}"


class RealKiteOptionsProvider:
    """
    Provider for real options pricing data from Kite Connect.
    
    Supports both:
    - Live mode: Fetch LTP from Kite quote API
    - Backtest mode: Use pre-loaded historical option candles
    """
    
    def __init__(self, kite: KiteConnect):
        """
        Args:
            kite: Authenticated KiteConnect instance
        """
        self.kite = kite
        
        # For backtesting: Pre-loaded historical option prices
        # Key: (OptionKey, timestamp) -> premium (close price)
        self.historical: Dict[Tuple[OptionKey, datetime], float] = {}
        
        # Instrument token cache: OptionKey -> instrument_token
        self.instrument_tokens: Dict[OptionKey, int] = {}
        
        # NFO instruments dataframe (loaded once)
        self.nfo_instruments = None
    
    def load_nfo_instruments(self, nfo_df):
        """
        Load NFO instruments dataframe for contract lookups.
        
        Args:
            nfo_df: DataFrame with columns: tradingsymbol, instrument_token, strike, expiry, instrument_type
        """
        self.nfo_instruments = nfo_df
    
    def find_contract(self, option_key: OptionKey) -> Optional[dict]:
        """
        Find the NFO contract matching the given OptionKey.
        
        Returns:
            dict with tradingsymbol, instrument_token, etc., or None if not found
        """
        if self.nfo_instruments is None:
            return None
        
        df = self.nfo_instruments
        
        # Filter by underlying, strike, expiry, option_type
        matches = df[
            (df['name'] == option_key.underlying) &
            (df['strike'] == option_key.strike) &
            (df['expiry'].astype(str) == option_key.expiry) &
            (df['instrument_type'] == option_key.option_type)
        ]
        
        if matches.empty:
            return None
        
        return matches.iloc[0].to_dict()
    
    def get_instrument_token(self, option_key: OptionKey) -> Optional[int]:
        """
        Get the Kite instrument token for the given option contract.
        Uses cache to avoid repeated lookups.
        """
        if option_key in self.instrument_tokens:
            return self.instrument_tokens[option_key]
        
        contract = self.find_contract(option_key)
        if contract is None:
            return None
        
        token = int(contract['instrument_token'])
        self.instrument_tokens[option_key] = token
        return token
    
    def get_live_premium(self, option_key: OptionKey) -> Optional[float]:
        """
        Fetch live premium (LTP) for the given option contract.
        
        Args:
            option_key: The option contract identifier
            
        Returns:
            Current premium (LTP) or None if unavailable
        """
        token = self.get_instrument_token(option_key)
        if token is None:
            return None
        
        try:
            quote = self.kite.quote([f"NFO:{token}"])
            if not quote:
                return None
            
            # Extract LTP from quote
            data = quote.get(f"NFO:{token}", {})
            ltp = data.get("last_price")
            return float(ltp) if ltp is not None else None
        except Exception as e:
            print(f"Error fetching live premium for {option_key}: {e}")
            return None
    
    def get_historical_premium(self, option_key: OptionKey, timestamp: datetime) -> Optional[float]:
        """
        Get historical premium for the given option contract at a specific timestamp.
        
        Args:
            option_key: The option contract identifier
            timestamp: The datetime to lookup
            
        Returns:
            Historical premium or None if not available
        """
        return self.historical.get((option_key, timestamp))
    
    def load_historical_candles(
        self,
        option_key: OptionKey,
        start: datetime,
        end: datetime,
        interval: str = "15minute"
    ):
        """
        Fetch historical candles for an option contract and populate self.historical.
        
        Args:
            option_key: The option contract identifier
            start: Start date
            end: End date
            interval: Candle interval (e.g., '15minute', '1hour', 'day')
        """
        token = self.get_instrument_token(option_key)
        if token is None:
            print(f"Cannot find instrument token for {option_key}")
            return
        
        try:
            candles = self.kite.historical_data(
                instrument_token=token,
                from_date=start,
                to_date=end,
                interval=interval,
                continuous=False,
                oi=False
            )
            
            for candle in candles:
                ts = candle['date']
                close = candle['close']
                self.historical[(option_key, ts)] = close
            
            print(f"Loaded {len(candles)} candles for {option_key}")
        except Exception as e:
            print(f"Error loading historical candles for {option_key}: {e}")
    
    def estimate_premium(
        self,
        option_key: OptionKey,
        underlying_price: float,
        timestamp: Optional[datetime] = None,
        volatility: float = 0.25,
        days_to_expiry: int = 7,
    ) -> Optional[float]:
        """
        Get premium for an option contract **only from real market data**.
        
        Priority:
        1. If timestamp provided (backtest mode), use historical premium
        2. If no timestamp (live mode), fetch live premium
        
        No synthetic / model-based fallback is used here.
        
        Returns:
            Premium from historical or live data, or None if unavailable.
        """
        # Backtest mode: Use historical data
        if timestamp is not None:
            premium = self.get_historical_premium(option_key, timestamp)
            if premium is not None:
                return premium
        
        # Live mode: Fetch LTP
        else:
            premium = self.get_live_premium(option_key)
            if premium is not None:
                return premium
        
        # No real data available
        return None


# For compatibility with numpy operations
import numpy as np
