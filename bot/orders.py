"""
orders.py
---------
Order placement functions for Binance USDT-M Futures Testnet.

Each function logs the full request and response, then returns a
structured dict so the caller (cli.py) can format output without
depending on Binance's raw response shape.
"""

import logging
from typing import Any

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Internal helper
# ---------------------------------------------------------------------------

def _build_result(raw: dict[str, Any]) -> dict[str, Any]:
    """
    Extract the most useful fields from a Binance futures order response
    into a flat, readable dict.

    Args:
        raw: Raw response dict from python-binance.

    Returns:
        Structured dict with normalised field names.
    """
    return {
        "order_id": raw.get("orderId"),
        "client_order_id": raw.get("clientOrderId"),
        "symbol": raw.get("symbol"),
        "side": raw.get("side"),
        "type": raw.get("type"),
        "quantity": raw.get("origQty"),
        "price": raw.get("price", "N/A"),
        "avg_price": raw.get("avgPrice", "N/A"),
        "status": raw.get("status"),
        "time_in_force": raw.get("timeInForce", "N/A"),
        "reduce_only": raw.get("reduceOnly", False),
        "created_at": raw.get("updateTime"),
    }


# ---------------------------------------------------------------------------
# Public order functions
# ---------------------------------------------------------------------------

def place_market_order(
    client: Client,
    symbol: str,
    side: str,
    quantity: float,
) -> dict[str, Any]:
    """
    Place a MARKET order on Binance USDT-M Futures Testnet.

    Args:
        client:   Authenticated python-binance Client.
        symbol:   Trading pair, e.g. 'BTCUSDT'.
        side:     'BUY' or 'SELL'.
        quantity: Number of contracts.

    Returns:
        Structured order result dict.

    Raises:
        BinanceAPIException:     On API-level errors.
        BinanceRequestException: On network errors.
    """
    logger.info(
        "Placing MARKET %s order | symbol=%s | qty=%s",
        side, symbol, quantity,
    )

    try:
        raw = client.futures_create_order(
            symbol=symbol,
            side=side,
            type="MARKET",
            quantity=quantity,
        )
    except BinanceAPIException as exc:
        logger.error(
            "BinanceAPIException placing MARKET order: code=%s msg=%s",
            exc.code, exc.message,
        )
        raise
    except BinanceRequestException as exc:
        logger.error("Network error placing MARKET order: %s", exc)
        raise

    logger.info("MARKET order response: %s", raw)
    return _build_result(raw)


def place_limit_order(
    client: Client,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    time_in_force: str = "GTC",
) -> dict[str, Any]:
    """
    Place a LIMIT order on Binance USDT-M Futures Testnet.

    Args:
        client:        Authenticated python-binance Client.
        symbol:        Trading pair, e.g. 'BTCUSDT'.
        side:          'BUY' or 'SELL'.
        quantity:      Number of contracts.
        price:         Limit price.
        time_in_force: 'GTC' (default), 'IOC', or 'FOK'.

    Returns:
        Structured order result dict.

    Raises:
        BinanceAPIException:     On API-level errors.
        BinanceRequestException: On network errors.
    """
    logger.info(
        "Placing LIMIT %s order | symbol=%s | qty=%s | price=%s | tif=%s",
        side, symbol, quantity, price, time_in_force,
    )

    try:
        raw = client.futures_create_order(
            symbol=symbol,
            side=side,
            type="LIMIT",
            quantity=quantity,
            price=price,
            timeInForce=time_in_force,
        )
    except BinanceAPIException as exc:
        logger.error(
            "BinanceAPIException placing LIMIT order: code=%s msg=%s",
            exc.code, exc.message,
        )
        raise
    except BinanceRequestException as exc:
        logger.error("Network error placing LIMIT order: %s", exc)
        raise

    logger.info("LIMIT order response: %s", raw)
    return _build_result(raw)
