## In brief

- **Claim:** Tightening high-yield credit spreads (`BAMLH0A0HYM2`) confirm healthy corporate financing for semiconductor capex cycles (Gilchrist and Zakrajsek, 2012).
- **Rule:** Weekly, hold `SMH` at 20% target vol when 63-day `BAMLH0A0HYM2` change is negative and 126-day `SMH` return is positive; else bills.
- **Result:** +4.15%/yr, Sharpe +0.072, DD −22.34%, DSR 0.548 over 704 days; rejected.

## Thesis

Widening high-yield credit spreads tighten corporate borrowing and precede capital-expenditure recessions (Gilchrist and Zakrajsek, 2012). Gating `SMH` on falling 63-day `BAMLH0A0HYM2` spreads inside a 126-day uptrend tests whether credit conditions time chip cycles cleanly.

## Result

From `2024-03-05` to `2026-12-23` (704 trading days), `smh-credit-spread-cycle` returned +4.15%/yr at 15.96% volatility (Sharpe +0.072, Sortino +0.097, max drawdown −22.34%, DSR 0.548), earning a `rejected` verdict. It cut drawdown from −40.19% to −22.34% across 13 trades (50.4% time in market) but lagged buy-and-hold `SMH` (+28.75%/yr, Sharpe +0.796) because credit spreads oscillated sideways during a strong AI bull market.

## Caveats

- Our store's `BAMLH0A0HYM2` series begins in 2024, limiting this backtest to 704 days and excluding the 2008 and 2020 credit crises.
- Backfilling historical `BAMLH0A0HYM2` back to 1997 would allow a multi-cycle test.
