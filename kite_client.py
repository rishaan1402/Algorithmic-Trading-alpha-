import os
from dataclasses import dataclass
from datetime import datetime
from typing import Iterable, Optional

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

try:
    from kiteconnect import KiteConnect
except ImportError as exc:  # pragma: no cover - handled at runtime
    KiteConnect = None
    _kite_import_error = exc
else:
    _kite_import_error = None


@dataclass(frozen=True)
class KiteCredentials:
    api_key: str
    api_secret: str
    redirect_url: Optional[str] = None


class KiteClient:
    def __init__(self, credentials: KiteCredentials, access_token: Optional[str] = None):
        if KiteConnect is None:
            raise ImportError(
                "kiteconnect is not installed. Install it with `pip install kiteconnect`."
            ) from _kite_import_error

        self.credentials = credentials
        self.kite = KiteConnect(api_key=credentials.api_key)
        if credentials.redirect_url:
            self.kite.set_session_expiry_hook(lambda: None)
            self.kite._redirect_url = credentials.redirect_url

        if access_token:
            self.set_access_token(access_token)

    @staticmethod
    def from_env() -> "KiteClient":
        # Try to load from .env file if dotenv is available
        if load_dotenv is not None:
            load_dotenv()
        
        api_key = os.getenv("KITE_API_KEY", "")
        api_secret = os.getenv("KITE_API_SECRET", "")
        redirect_url = os.getenv("KITE_REDIRECT_URL")
        access_token = os.getenv("KITE_ACCESS_TOKEN")

        if not api_key or not api_secret:
            env_file_exists = os.path.exists(".env")
            example_file_exists = os.path.exists("kite_env.example")
            
            error_msg = "Missing KITE_API_KEY or KITE_API_SECRET environment variables.\n\n"
            
            if not env_file_exists:
                if example_file_exists:
                    error_msg += (
                        "❌ No .env file found.\n"
                        "📋 To fix this:\n"
                        "   1. Copy kite_env.example to .env:\n"
                        "      cp kite_env.example .env\n"
                        "   2. Edit .env and add your Kite API credentials:\n"
                        "      - KITE_API_KEY: Get from https://kite.trade/apps/\n"
                        "      - KITE_API_SECRET: Get from https://kite.trade/apps/\n"
                        "      - KITE_REDIRECT_URL: Set to http://127.0.0.1:8000/kite/callback (or your app's redirect URL)\n"
                    )
                else:
                    error_msg += (
                        "❌ No .env file found.\n"
                        "📋 Create a .env file with:\n"
                        "   KITE_API_KEY=your_kite_api_key\n"
                        "   KITE_API_SECRET=your_kite_api_secret\n"
                        "   KITE_REDIRECT_URL=http://127.0.0.1:8000/kite/callback\n"
                        "   KITE_ACCESS_TOKEN=\n"
                    )
            else:
                error_msg += (
                    "❌ .env file exists but KITE_API_KEY or KITE_API_SECRET is missing or empty.\n"
                    "📋 Edit .env and add your Kite API credentials:\n"
                    "   - Get API key and secret from: https://kite.trade/apps/\n"
                )
            
            raise ValueError(error_msg)

        return KiteClient(
            KiteCredentials(api_key=api_key, api_secret=api_secret, redirect_url=redirect_url),
            access_token=access_token,
        )

    def login_url(self) -> str:
        return self.kite.login_url()

    def generate_session(self, request_token: str) -> str:
        data = self.kite.generate_session(request_token, api_secret=self.credentials.api_secret)
        access_token = data["access_token"]
        self.set_access_token(access_token)
        return access_token

    def set_access_token(self, access_token: str) -> None:
        self.kite.set_access_token(access_token)

    def get_profile(self) -> dict:
        return self.kite.profile()

    def get_ltp(self, symbols: Iterable[str]) -> dict:
        return self.kite.ltp(list(symbols))

    def get_ltp_by_symbol(self, tradingsymbol: str, exchange: str = "NSE") -> dict:
        symbol = f"{exchange}:{tradingsymbol}"
        return self.kite.ltp([symbol]).get(symbol, {})

    def instruments(self, exchange: Optional[str] = None) -> list[dict]:
        if exchange:
            return self.kite.instruments(exchange)
        return self.kite.instruments()

    def historical_data(
        self,
        instrument_token: int,
        start: datetime,
        end: datetime,
        interval: str,
        continuous: bool = False,
        oi: bool = False,
    ) -> list[dict]:
        return self.kite.historical_data(
            instrument_token, start, end, interval, continuous=continuous, oi=oi
        )
