import os
from typing import Optional

import pandas as pd

from kite_client import KiteClient


def load_instruments(
    kite_client: KiteClient, exchange: Optional[str] = None, cache_path: Optional[str] = None
) -> pd.DataFrame:
    if cache_path and os.path.exists(cache_path):
        return pd.read_csv(cache_path)

    instruments = kite_client.instruments(exchange)
    df = pd.DataFrame(instruments)
    if cache_path:
        # If cache_path is just a filename like "instruments_nfo.csv",
        # os.path.dirname(cache_path) is "", and os.makedirs("") fails.
        # Only create directories when there is a non-empty directory component.
        cache_dir = os.path.dirname(cache_path)
        if cache_dir:
            os.makedirs(cache_dir, exist_ok=True)
        df.to_csv(cache_path, index=False)
    return df


def find_instrument_token(
    instruments_df: pd.DataFrame,
    tradingsymbol: str,
    exchange: str = "NSE",
    instrument_type: Optional[str] = None,
) -> int:
    """Find instrument token with flexible matching and helpful error messages."""
    df = instruments_df.copy()
    df = df[df["exchange"] == exchange]
    
    # Try exact match first
    exact_match = df[df["tradingsymbol"] == tradingsymbol]
    if instrument_type:
        exact_match = exact_match[exact_match["instrument_type"] == instrument_type]
    
    if not exact_match.empty:
        return int(exact_match.iloc[0]["instrument_token"])
    
    # If instrument_type was specified and failed, try without it
    if instrument_type:
        exact_match_no_type = df[df["tradingsymbol"] == tradingsymbol]
        if not exact_match_no_type.empty:
            # Found it but with different instrument_type - return it anyway
            return int(exact_match_no_type.iloc[0]["instrument_token"])
    
    # Try common variations
    variations = [
        tradingsymbol.replace(" 50", ""),  # "NIFTY 50" -> "NIFTY"
        tradingsymbol.replace("50", "").strip(),  # "NIFTY50" -> "NIFTY"
        tradingsymbol.upper(),
        tradingsymbol.replace(" ", ""),  # "NIFTY 50" -> "NIFTY50"
    ]
    
    for variant in variations:
        if variant == tradingsymbol:
            continue
        variant_match = df[df["tradingsymbol"] == variant]
        if instrument_type:
            variant_match = variant_match[variant_match["instrument_type"] == instrument_type]
        if not variant_match.empty:
            return int(variant_match.iloc[0]["instrument_token"])
    
    # Show helpful error with suggestions
    similar = df[df["tradingsymbol"].str.contains(tradingsymbol.split()[0] if " " in tradingsymbol else tradingsymbol, case=False, na=False)]
    if instrument_type:
        similar = similar[similar["instrument_type"] == instrument_type]
    
    error_msg = f"Instrument not found for {exchange}:{tradingsymbol}"
    if instrument_type:
        error_msg += f" ({instrument_type})"
    
    if not similar.empty:
        error_msg += f"\n\n💡 Similar instruments found:\n"
        suggestions = similar[["tradingsymbol", "instrument_type", "name"]].head(5)
        for _, row in suggestions.iterrows():
            error_msg += f"   - {row['tradingsymbol']} ({row['instrument_type']}): {row.get('name', 'N/A')}\n"
        error_msg += f"\n   Try: --ticker \"{similar.iloc[0]['tradingsymbol']}\""
    
    raise ValueError(error_msg)
