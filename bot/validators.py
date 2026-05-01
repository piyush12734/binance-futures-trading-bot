"""
validators.py
-------------
Input validation for CLI arguments before any API call is made.
Raises descriptive ValueError exceptions on invalid input.
"""

import logging
import re

logger = logging.getLogger(__name__)

VALID_SIDES = {"BUY", "SELL"}
VALID_TYPES = {"MARKET", "LIMIT"}

# Binance futures symbols are typically uppercase alphanumeric + USDT suffix
SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{2,20}$")


class ValidationError(ValueError):
    """Raised when CLI input fails validation."""


def validate_symbol(symbol: str) -> str:
    """
    Validate that the symbol is a non-empty uppercase alphanumeric string.

    Args:
        symbol: Trading pair symbol e.g. BTCUSDT

    Returns:
        Uppercased symbol string.

    Raises:
        ValidationError: If the symbol format is invalid.
    """
    symbol = symbol.strip().upper()
    if not SYMBOL_PATTERN.match(symbol):
        msg = (
            f"Invalid symbol '{symbol}'. "
            "Must be 2–20 uppercase alphanumeric characters (e.g. BTCUSDT)."
        )
        logger.warning("Validation failed – %s", msg)
        raise ValidationError(msg)
    logger.debug("Symbol validated: %s", symbol)
    return symbol


def validate_side(side: str) -> str:
    """
    Validate order side.

    Args:
        side: 'BUY' or 'SELL' (case-insensitive)

    Returns:
        Uppercased side string.

    Raises:
        ValidationError: If side is not BUY or SELL.
    """
    side = side.strip().upper()
    if side not in VALID_SIDES:
        msg = f"Invalid side '{side}'. Must be one of: {', '.join(sorted(VALID_SIDES))}."
        logger.warning("Validation failed – %s", msg)
        raise ValidationError(msg)
    logger.debug("Side validated: %s", side)
    return side


def validate_order_type(order_type: str) -> str:
    """
    Validate order type.

    Args:
        order_type: 'MARKET' or 'LIMIT' (case-insensitive)

    Returns:
        Uppercased order type string.

    Raises:
        ValidationError: If type is not MARKET or LIMIT.
    """
    order_type = order_type.strip().upper()
    if order_type not in VALID_TYPES:
        msg = f"Invalid order type '{order_type}'. Must be one of: {', '.join(sorted(VALID_TYPES))}."
        logger.warning("Validation failed – %s", msg)
        raise ValidationError(msg)
    logger.debug("Order type validated: %s", order_type)
    return order_type


def validate_quantity(quantity: float) -> float:
    """
    Validate order quantity is a positive number.

    Args:
        quantity: Number of contracts/coins to trade.

    Returns:
        The validated quantity.

    Raises:
        ValidationError: If quantity is not positive.
    """
    if quantity <= 0:
        msg = f"Invalid quantity '{quantity}'. Must be greater than 0."
        logger.warning("Validation failed – %s", msg)
        raise ValidationError(msg)
    logger.debug("Quantity validated: %s", quantity)
    return quantity


def validate_price(price: float | None, order_type: str) -> float | None:
    """
    Validate price field depending on order type.

    - LIMIT orders require a positive price.
    - MARKET orders ignore price.

    Args:
        price: Limit price (optional for MARKET).
        order_type: 'MARKET' or 'LIMIT'.

    Returns:
        Validated price, or None for MARKET orders.

    Raises:
        ValidationError: If LIMIT order has no price or price ≤ 0.
    """
    if order_type == "LIMIT":
        if price is None:
            msg = "Price is required for LIMIT orders. Use --price <value>."
            logger.warning("Validation failed – %s", msg)
            raise ValidationError(msg)
        if price <= 0:
            msg = f"Invalid price '{price}'. Must be greater than 0."
            logger.warning("Validation failed – %s", msg)
            raise ValidationError(msg)
        logger.debug("Price validated: %s", price)
        return price

    # MARKET order – price is ignored
    if price is not None:
        logger.debug("Price argument ignored for MARKET order.")
    return None


def validate_all(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None,
) -> dict:
    """
    Run all validators and return a clean, validated params dict.

    Args:
        symbol: Trading pair.
        side: BUY or SELL.
        order_type: MARKET or LIMIT.
        quantity: Order quantity.
        price: Limit price (None for MARKET).

    Returns:
        Dictionary of validated parameters.

    Raises:
        ValidationError: On the first validation failure encountered.
    """
    return {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "order_type": validate_order_type(order_type),
        "quantity": validate_quantity(quantity),
        "price": validate_price(price, order_type.strip().upper()),
    }
