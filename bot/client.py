"""
client.py
---------
Thin wrapper around python-binance that configures the client
for Binance USDT-M Futures Testnet.

Credentials are read from environment variables (loaded via python-dotenv
in cli.py before this module is imported).
"""

import logging
import os

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

logger = logging.getLogger(__name__)

# Binance Futures Testnet REST base URL
FUTURES_TESTNET_URL = "https://testnet.binancefuture.com"


class BinanceFuturesClient:
    """
    Wraps the python-binance Client configured for USDT-M Futures Testnet.

    Usage:
        client = BinanceFuturesClient()
        raw_client = client.get_client()
    """

    def __init__(self) -> None:
        api_key = os.getenv("BINANCE_API_KEY", "").strip()
        api_secret = os.getenv("BINANCE_API_SECRET", "").strip()

        if not api_key or not api_secret:
            raise EnvironmentError(
                "BINANCE_API_KEY and BINANCE_API_SECRET must be set in your .env file."
            )

        logger.debug("Initialising Binance Futures Testnet client …")

        # testnet=True points python-binance at the testnet endpoints
        self._client = Client(
            api_key=api_key,
            api_secret=api_secret,
            testnet=False,
        )

        # Override the futures base URL explicitly for USDT-M Testnet
        self._client.FUTURES_URL = FUTURES_TESTNET_URL + "/fapi"

        logger.info("Binance Futures Testnet client initialised successfully.")

    # ------------------------------------------------------------------
    # Public helpers
    # ------------------------------------------------------------------

    def get_client(self) -> Client:
        """Return the underlying python-binance Client instance."""
        return self._client

    def ping(self) -> bool:
        """
        Send a lightweight ping to verify connectivity and credentials.

        Returns:
            True on success.

        Raises:
            BinanceAPIException: On API-level errors (e.g. invalid key).
            BinanceRequestException: On network errors.
        """
        try:
            self._client.futures_ping()
            logger.info("Binance Futures Testnet ping successful.")
            return True
        except BinanceAPIException as exc:
            logger.error("API error during ping: %s", exc)
            raise
        except BinanceRequestException as exc:
            logger.error("Network error during ping: %s", exc)
            raise

    def get_symbol_info(self, symbol: str) -> dict | None:
        """
        Fetch exchange info for a specific futures symbol.

        Args:
            symbol: e.g. 'BTCUSDT'

        Returns:
            Symbol info dict or None if not found.
        """
        try:
            info = self._client.futures_exchange_info()
            for s in info.get("symbols", []):
                if s["symbol"] == symbol:
                    logger.debug("Symbol info retrieved for %s.", symbol)
                    return s
            logger.warning("Symbol %s not found in exchange info.", symbol)
            return None
        except (BinanceAPIException, BinanceRequestException) as exc:
            logger.error("Failed to fetch symbol info: %s", exc)
            raise
