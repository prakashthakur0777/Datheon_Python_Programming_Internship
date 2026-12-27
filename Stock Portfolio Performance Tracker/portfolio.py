from __future__ import annotations

import csv
import json
import urllib.error
import urllib.request
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

FALLBACK_PRICES: dict[str, float] = {
    "AAPL": 228.50,
    "MSFT": 432.00,
    "GOOGL": 182.40,
    "AMZN": 214.10,
    "NVDA": 138.75,
    "TSLA": 252.30,
    "META": 595.00,
    "JPM": 241.20,
    "V": 312.40,
    "UNH": 510.80,
}

PRICE_TIMEOUT_SEC = 4


@dataclass(frozen=True)
class CompanyMeta:
    symbol: str
    name: str
    sector: str
    exchange: str


@dataclass
class Holding:
    ticker: str
    shares: float
    buy_price: float


@dataclass
class ValuationRow:
    timestamp: str
    ticker: str
    company: str
    sector: str
    shares: float
    buy_price: float
    current_price: float
    price_source: str
    invested_value: float
    market_value: float
    gain_loss: float
    gain_loss_pct: float

    def to_csv_dict(self) -> dict[str, object]:
        return {
            "timestamp": self.timestamp,
            "ticker": self.ticker,
            "company": self.company,
            "sector": self.sector,
            "shares": round(self.shares, 4),
            "buy_price": round(self.buy_price, 2),
            "current_price": round(self.current_price, 2),
            "price_source": self.price_source,
            "invested_value": round(self.invested_value, 2),
            "market_value": round(self.market_value, 2),
            "gain_loss": round(self.gain_loss, 2),
            "gain_loss_pct": round(self.gain_loss_pct, 2),
        }


def load_constituents(csv_path: Path) -> dict[str, CompanyMeta]:
    catalog: dict[str, CompanyMeta] = {}
    if not csv_path.is_file():
        return catalog

    with csv_path.open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            symbol = (row.get("Symbol") or row.get("symbol") or "").strip().upper()
            if not symbol:
                continue
            catalog[symbol] = CompanyMeta(
                symbol=symbol,
                name=(row.get("Security") or "").strip(),
                sector=(row.get("GICS Sector") or "Unknown").strip() or "Unknown",
                exchange=(row.get("Exchange") or "").strip(),
            )
    return catalog


def load_prices_from_csv(csv_path: Path) -> dict[str, float]:
    prices: dict[str, float] = {}
    if not csv_path.is_file():
        return prices

    with csv_path.open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            symbol = (
                row.get("ticker")
                or row.get("symbol")
                or row.get("Symbol")
                or ""
            ).strip().upper()
            raw_price = (
                row.get("price")
                or row.get("close")
                or row.get("Close")
                or ""
            ).strip()
            if not symbol or not raw_price:
                continue
            try:
                value = float(raw_price)
                if value > 0:
                    prices[symbol] = value
            except ValueError:
                continue
    return prices


def fetch_live_price(ticker: str) -> float | None:
    url = (
        f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
        "?range=1d&interval=1d"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=PRICE_TIMEOUT_SEC) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        meta = payload["chart"]["result"][0]["meta"]
        price = meta.get("regularMarketPrice")
        return float(price) if price is not None and float(price) > 0 else None
    except (
        urllib.error.URLError,
        TimeoutError,
        KeyError,
        IndexError,
        ValueError,
        json.JSONDecodeError,
    ):
        return None


def resolve_price(
    ticker: str,
    csv_prices: dict[str, float],
    use_live: bool,
) -> tuple[float | None, str]:
    if use_live:
        live = fetch_live_price(ticker)
        if live is not None:
            return live, "live"
    if ticker in csv_prices:
        return csv_prices[ticker], "csv"
    if ticker in FALLBACK_PRICES:
        return FALLBACK_PRICES[ticker], "fallback"
    return None, "missing"


def read_positive_float(prompt: str) -> float | None:
    raw = input(prompt).strip()
    try:
        value = float(raw)
    except ValueError:
        print("  Invalid number. Please enter a numeric value.")
        return None
    if value <= 0:
        print("  Value must be greater than 0.")
        return None
    return value


def prompt_holdings(catalog: dict[str, CompanyMeta]) -> dict[str, Holding]:
    holdings: dict[str, Holding] = {}
    print("\nEnter stock holdings (press Enter on an empty ticker to finish).")

    while True:
        ticker = input("\nTicker (e.g. AAPL): ").strip().upper()
        if not ticker:
            break
        if not ticker.replace(".", "").replace("-", "").isalnum():
            print("  Invalid ticker format.")
            continue

        meta = catalog.get(ticker)
        if meta:
            ex_tag = f" | {meta.exchange}" if meta.exchange else ""
            print(f"  Matched: {meta.name} ({meta.sector}{ex_tag})")
        elif catalog:
            print("  Note: Not found in constituents.csv (still allowed).")

        shares = read_positive_float("Shares quantity: ")
        if shares is None:
            continue
        buy_price = read_positive_float("Buy price per share: ")
        if buy_price is None:
            continue

        if ticker in holdings:
            prev = holdings[ticker]
            total_shares = prev.shares + shares
            avg_buy = (
                (prev.shares * prev.buy_price) + (shares * buy_price)
            ) / total_shares
            holdings[ticker] = Holding(
                ticker=ticker,
                shares=total_shares,
                buy_price=avg_buy,
            )
            print(
                f"  Updated {ticker}: {total_shares:.2f} shares @ avg {avg_buy:.2f}"
            )
        else:
            holdings[ticker] = Holding(
                ticker=ticker,
                shares=shares,
                buy_price=buy_price,
            )

    return holdings


def evaluate_portfolio(
    holdings: dict[str, Holding],
    catalog: dict[str, CompanyMeta],
    csv_prices: dict[str, float],
    use_live: bool,
) -> list[ValuationRow]:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    results: list[ValuationRow] = []

    for ticker in sorted(holdings):
        h = holdings[ticker]
        meta = catalog.get(ticker)
        company = meta.name if meta else "Unknown"
        sector = meta.sector if meta else "Unknown"

        current_price, source = resolve_price(ticker, csv_prices, use_live)
        if current_price is None:
            manual = read_positive_float(
                f"No price found for {ticker}. Enter current price manually: "
            )
            current_price = manual if manual is not None else h.buy_price
            source = "manual" if manual is not None else "buy_price_fallback"

        invested = h.shares * h.buy_price
        market_val = h.shares * current_price
        gain_loss = market_val - invested
        gain_loss_pct = (gain_loss / invested * 100.0) if invested > 0 else 0.0

        results.append(
            ValuationRow(
                timestamp=timestamp,
                ticker=ticker,
                company=company,
                sector=sector,
                shares=h.shares,
                buy_price=h.buy_price,
                current_price=current_price,
                price_source=source,
                invested_value=invested,
                market_value=market_val,
                gain_loss=gain_loss,
                gain_loss_pct=gain_loss_pct,
            )
        )

    return results


def render_report(rows: list[ValuationRow]) -> None:
    line = "=" * 96
    print("\n" + line)
    print(
        f"{'TICKER':<8} {'SHARES':>8} {'BUY':>10} {'CURRENT':>10} "
        f"{'SOURCE':<10} {'INVESTED':>12} {'MARKET':>12} {'P&L %':>10}"
    )
    print(line)

    total_invested = 0.0
    total_market = 0.0
    sector_values: dict[str, float] = defaultdict(float)

    for r in rows:
        total_invested += r.invested_value
        total_market += r.market_value
        sector_values[r.sector] += r.market_value
        print(
            f"{r.ticker:<8} {r.shares:>8.2f} {r.buy_price:>10.2f} "
            f"{r.current_price:>10.2f} {r.price_source:<10} "
            f"{r.invested_value:>12.2f} {r.market_value:>12.2f} "
            f"{r.gain_loss_pct:>+9.2f}%"
        )

    total_pnl = total_market - total_invested
    total_pnl_pct = (total_pnl / total_invested * 100.0) if total_invested > 0 else 0.0

    print(line)
    print(
        f"Total Invested: {total_invested:,.2f} | "
        f"Market Value: {total_market:,.2f} | "
        f"Net P&L: {total_pnl:+,.2f} ({total_pnl_pct:+.2f}%)"
    )

    if total_market > 0:
        print("\nSector Allocation:")
        for sector, val in sorted(
            sector_values.items(), key=lambda item: item[1], reverse=True
        ):
            weight = val / total_market * 100.0
            print(f"  - {sector:<26} {val:>12,.2f} ({weight:>5.1f}%)")


def write_summary_csv(out_path: Path, rows: list[ValuationRow]) -> None:
    fieldnames = [
        "timestamp",
        "ticker",
        "company",
        "sector",
        "shares",
        "buy_price",
        "current_price",
        "price_source",
        "invested_value",
        "market_value",
        "gain_loss",
        "gain_loss_pct",
    ]
    with out_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(r.to_csv_dict() for r in rows)


def main() -> int:
    folder = Path(__file__).resolve().parent
    catalog = load_constituents(folder / "constituents.csv")
    csv_prices = load_prices_from_csv(folder / "prices.csv")

    print("Stock Portfolio Performance Tracker (CLI)")
    print(
        f"Loaded {len(catalog)} S&P 500 symbols from constituents.csv | "
        f"{len(csv_prices)} offline prices from prices.csv"
    )

    use_live = input("Try live price lookup? (y/N): ").strip().lower() in ("y", "yes")

    try:
        holdings = prompt_holdings(catalog)
    except (EOFError, KeyboardInterrupt):
        print("\nCancelled.")
        return 0

    if not holdings:
        print("No holdings entered. Exiting.")
        return 0

    rows = evaluate_portfolio(holdings, catalog, csv_prices, use_live)
    render_report(rows)

    summary_path = folder / "portfolio_summary.csv"
    write_summary_csv(summary_path, rows)
    print(f"\nReport saved to: {summary_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())