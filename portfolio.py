"""
Investment Portfolio Tracker
A beginner-friendly Python utility to track stock holdings.

The program:
- Accepts stock ticker, buy price, and share quantity.
- Reads sample current prices from sample_stock_prices.csv.
- Calculates invested capital, market value, and gain/loss per holding.
- Calculates overall portfolio totals.
- Writes a transaction/portfolio summary to portfolio_summary.csv.

This version uses sample prices so it works without an internet connection
or paid market-data API. Update sample_stock_prices.csv with current prices
before running the program.
"""

import csv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PRICE_FILE = BASE_DIR / "sample_stock_prices.csv"
SUMMARY_FILE = BASE_DIR / "portfolio_summary.csv"


def load_current_prices():
    """Read ticker prices from the sample CSV into a dictionary."""
    prices = {}

    if not PRICE_FILE.exists():
        print(f"Price file not found: {PRICE_FILE.name}")
        return prices

    try:
        with PRICE_FILE.open("r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                ticker = row["ticker"].strip().upper()
                try:
                    prices[ticker] = float(row["current_price"])
                except (ValueError, KeyError):
                    print(f"Skipping invalid price row: {row}")
    except OSError as error:
        print(f"Could not read price file: {error}")

    return prices


def get_positive_number(prompt):
    """Ask until the user enters a valid positive number."""
    while True:
        try:
            value = float(input(prompt))
            if value <= 0:
                print("Please enter a number greater than zero.")
                continue
            return value
        except ValueError:
            print("Invalid input. Please enter a number.")


def enter_holdings(prices):
    """Collect stock positions and store them in a dictionary."""
    portfolio = {}

    print("\nEnter your stock holdings.")
    print("Type DONE as the ticker symbol when you have finished.")

    while True:
        ticker = input("\nStock ticker: ").strip().upper()

        if ticker == "DONE":
            break
        if not ticker:
            print("Ticker cannot be empty.")
            continue

        buy_price = get_positive_number("Buy price per share: ")
        quantity = get_positive_number("Number of shares: ")

        # Multiple entries for the same ticker are kept as separate positions.
        portfolio.setdefault(ticker, []).append({
            "buy_price": buy_price,
            "quantity": quantity
        })

    return portfolio


def calculate_portfolio(portfolio, current_prices):
    """Calculate holding-level and overall portfolio values."""
    results = []
    total_invested = 0.0
    total_market_value = 0.0

    for ticker, positions in portfolio.items():
        if ticker not in current_prices:
            print(
                f"Warning: No current price found for {ticker}. "
                "This holding will be excluded from market-value totals."
            )
            continue

        current_price = current_prices[ticker]

        for position in positions:
            buy_price = position["buy_price"]
            quantity = position["quantity"]
            invested = buy_price * quantity
            market_value = current_price * quantity
            gain_loss = market_value - invested
            gain_loss_percent = (gain_loss / invested) * 100

            results.append({
                "ticker": ticker,
                "buy_price": buy_price,
                "current_price": current_price,
                "quantity": quantity,
                "invested": invested,
                "market_value": market_value,
                "gain_loss": gain_loss,
                "gain_loss_percent": gain_loss_percent
            })

            total_invested += invested
            total_market_value += market_value

    total_gain_loss = total_market_value - total_invested
    total_gain_loss_percent = (
        (total_gain_loss / total_invested) * 100 if total_invested else 0.0
    )

    totals = {
        "total_invested": total_invested,
        "total_market_value": total_market_value,
        "total_gain_loss": total_gain_loss,
        "total_gain_loss_percent": total_gain_loss_percent
    }

    return results, totals


def display_summary(results, totals):
    """Display the portfolio report in the terminal."""
    if not results:
        print("\nNo holdings could be calculated. Check your ticker symbols and price CSV.")
        return

    print("\n" + "=" * 92)
    print("INVESTMENT PORTFOLIO SUMMARY")
    print("=" * 92)
    print(
        f'{"Ticker":<10} {"Buy Price":>11} {"Current":>11} '
        f'{"Shares":>9} {"Invested":>13} {"Market Value":>14} {"Gain/Loss %":>12}'
    )
    print("-" * 92)

    for item in results:
        print(
            f'{item["ticker"]:<10} '
            f'{item["buy_price"]:>11.2f} '
            f'{item["current_price"]:>11.2f} '
            f'{item["quantity"]:>9.2f} '
            f'{item["invested"]:>13.2f} '
            f'{item["market_value"]:>14.2f} '
            f'{item["gain_loss_percent"]:>11.2f}%'
        )

    print("-" * 92)
    print(f'Total invested capital : {totals["total_invested"]:.2f}')
    print(f'Total market value     : {totals["total_market_value"]:.2f}')
    print(f'Total gain/loss        : {totals["total_gain_loss"]:.2f}')
    print(f'Overall gain/loss      : {totals["total_gain_loss_percent"]:.2f}%')
    print("=" * 92)


def save_summary_to_csv(results, totals):
    """Write holding details and overall totals to a CSV file."""
    fieldnames = [
        "ticker",
        "buy_price",
        "current_price",
        "quantity",
        "invested",
        "market_value",
        "gain_loss",
        "gain_loss_percent"
    ]

    try:
        with SUMMARY_FILE.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()

            for item in results:
                writer.writerow({
                    key: round(value, 2) if isinstance(value, float) else value
                    for key, value in item.items()
                })

            # Add a separate totals record to the same CSV report.
            writer.writerow({})
            writer.writerow({
                "ticker": "PORTFOLIO TOTAL",
                "invested": round(totals["total_invested"], 2),
                "market_value": round(totals["total_market_value"], 2),
                "gain_loss": round(totals["total_gain_loss"], 2),
                "gain_loss_percent": round(totals["total_gain_loss_percent"], 2)
            })

        print(f"\nSummary saved to: {SUMMARY_FILE.name}")
    except OSError as error:
        print(f"Could not save CSV summary: {error}")


def main():
    print("===== INVESTMENT PORTFOLIO TRACKER =====")
    current_prices = load_current_prices()

    if not current_prices:
        print("No sample prices are available. Please check the price CSV file.")
        return

    print("\nSample prices loaded:")
    for ticker, price in current_prices.items():
        print(f"{ticker}: {price:.2f}")

    portfolio = enter_holdings(current_prices)

    if not portfolio:
        print("No holdings entered. Exiting.")
        return

    results, totals = calculate_portfolio(portfolio, current_prices)
    display_summary(results, totals)

    if results:
        save_summary_to_csv(results, totals)


if __name__ == "__main__":
    main()
