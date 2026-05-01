#!/usr/bin/env python3
"""
cli.py
------
Main entrypoint for the Binance Futures Testnet trading bot CLI.

Usage examples:
    python cli.py --symbol BTCUSDT --side BUY  --type MARKET --quantity 0.01
    python cli.py --symbol ETHUSDT --side SELL --type LIMIT  --quantity 0.1 --price 3200.50
"""

import argparse
import sys
from datetime import datetime

# Load .env BEFORE importing any bot modules so os.getenv() picks up the values
from dotenv import load_dotenv

load_dotenv()

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box

from binance.exceptions import BinanceAPIException, BinanceRequestException

from bot.logging_config import setup_logging
from bot.validators import validate_all, ValidationError
from bot.client import BinanceFuturesClient
from bot.orders import place_market_order, place_limit_order

# Initialise logging first so every subsequent import is captured
setup_logging()

console = Console()


# ---------------------------------------------------------------------------
# Argument parser
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading-bot",
        description="Binance USDT-M Futures Testnet – order execution CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Market buy
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

  # Limit sell
  python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.1 --price 3200.50
        """,
    )
    parser.add_argument("--symbol",   required=True,  help="Trading pair symbol, e.g. BTCUSDT")
    parser.add_argument("--side",     required=True,  help="Order side: BUY or SELL")
    parser.add_argument("--type",     required=True,  dest="order_type", help="Order type: MARKET or LIMIT")
    parser.add_argument("--quantity", required=True,  type=float, help="Order quantity (must be > 0)")
    parser.add_argument("--price",    required=False, type=float, default=None,
                        help="Limit price (required for LIMIT orders)")
    return parser


# ---------------------------------------------------------------------------
# Rich output helpers
# ---------------------------------------------------------------------------

def print_request_summary(params: dict) -> None:
    """Print a formatted table of the order request before sending it."""
    table = Table(title="📋  Order Request", box=box.ROUNDED, show_header=False)
    table.add_column("Field",  style="bold cyan", no_wrap=True)
    table.add_column("Value",  style="white")

    table.add_row("Symbol",   params["symbol"])
    table.add_row("Side",     f"[green]{params['side']}[/green]" if params["side"] == "BUY"
                              else f"[red]{params['side']}[/red]")
    table.add_row("Type",     params["order_type"])
    table.add_row("Quantity", str(params["quantity"]))
    if params["price"] is not None:
        table.add_row("Price", str(params["price"]))

    console.print()
    console.print(table)


def print_order_response(result: dict) -> None:
    """Print a formatted table of the order response from Binance."""
    table = Table(title="✅  Order Response", box=box.ROUNDED, show_header=False)
    table.add_column("Field",  style="bold cyan", no_wrap=True)
    table.add_column("Value",  style="white")

    field_labels = {
        "order_id":       "Order ID",
        "client_order_id":"Client Order ID",
        "symbol":         "Symbol",
        "side":           "Side",
        "type":           "Type",
        "quantity":       "Quantity",
        "price":          "Price",
        "avg_price":      "Avg Fill Price",
        "status":         "Status",
        "time_in_force":  "Time In Force",
        "created_at":     "Timestamp (ms)",
    }

    for key, label in field_labels.items():
        value = str(result.get(key, "N/A"))
        if key == "side":
            value = f"[green]{value}[/green]" if value == "BUY" else f"[red]{value}[/red]"
        elif key == "status":
            colour = "green" if value in ("FILLED", "NEW") else "yellow"
            value = f"[{colour}]{value}[/{colour}]"
        table.add_row(label, value)

    console.print()
    console.print(table)


def print_success(order_type: str, side: str, symbol: str) -> None:
    console.print(
        Panel(
            f"[bold green]Order placed successfully![/bold green]\n"
            f"[dim]{order_type} {side} on {symbol} submitted to Binance Futures Testnet.[/dim]",
            border_style="green",
            padding=(0, 2),
        )
    )


def print_error(message: str) -> None:
    console.print(
        Panel(
            f"[bold red]Error:[/bold red] {message}",
            border_style="red",
            padding=(0, 2),
        )
    )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    console.rule("[bold blue]Binance Futures Testnet – Trading Bot[/bold blue]")
    console.print(f"[dim]{datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC[/dim]\n")

    # ── 1. Validate inputs ─────────────────────────────────────────────────
    try:
        params = validate_all(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
    except ValidationError as exc:
        print_error(str(exc))
        sys.exit(1)

    print_request_summary(params)

    # ── 2. Initialise client ───────────────────────────────────────────────
    try:
        futures_client = BinanceFuturesClient()
        client = futures_client.get_client()
    except EnvironmentError as exc:
        print_error(str(exc))
        sys.exit(1)

    # ── 3. Place order ─────────────────────────────────────────────────────
    try:
        with console.status("[bold yellow]Sending order to Binance…[/bold yellow]"):
            if params["order_type"] == "MARKET":
                result = place_market_order(
                    client=client,
                    symbol=params["symbol"],
                    side=params["side"],
                    quantity=params["quantity"],
                )
            else:
                result = place_limit_order(
                    client=client,
                    symbol=params["symbol"],
                    side=params["side"],
                    quantity=params["quantity"],
                    price=params["price"],
                )

    except BinanceAPIException as exc:
        print_error(f"Binance API error (code {exc.code}): {exc.message}")
        sys.exit(1)
    except BinanceRequestException as exc:
        print_error(f"Network error: {exc}")
        sys.exit(1)
    except Exception as exc:  # noqa: BLE001
        print_error(f"Unexpected error: {exc}")
        sys.exit(1)

    # ── 4. Print result ────────────────────────────────────────────────────
    print_order_response(result)
    print_success(params["order_type"], params["side"], params["symbol"])
    console.rule()


if __name__ == "__main__":
    main()
