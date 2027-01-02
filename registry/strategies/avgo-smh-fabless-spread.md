# AVGO versus SMH fabless semiconductor spread

## In brief

- **Claim:** A market-neutral long-short momentum spread between `AVGO` and `SMH` isolates Broadcom's custom-silicon and software leadership while stripping out broad semiconductor and equity beta.
- **Rule:** Each month, rank `AVGO` and `SMH` on trailing 63-day return and hold the winner long and the laggard short in equal halves.
- **Result:** Sharpe -0.27 and -2.9% a year, against cash's +1.6% a year, from 2009 to 2026, with a drawdown of 50.2%; rejected.

## The claim

Broadcom's dual engine of fabless custom silicon and enterprise infrastructure software diverges from the broader semiconductor capex index (`SMH`) across cycles. A dollar-neutral spread removes common sector beta.

## The mechanism

Ranking `AVGO` against `SMH` on 63-day return rides persistent leadership shifts between specialized fabless software-hybrids and the broader chip complex (Macher, 2006; Tanriverdi & Uysal, 2011).

## The sources

- Macher, J. T. (2006). Technological Development and the Boundaries of the Firm. *Management Science*, 52(6), 826–843 (`docs/literature/semiconductor-firm-boundaries.md`).
- Tanriverdi, H., & Uysal, V. B. (2011). Cross-Business Information Technology Integration and Acquirer Value Creation. *Information Systems Research*, 22(4), 703–720 (`docs/literature/it-integration-ma-value.md`).
- `docs/tickers/AVGO.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `AVGO`, `SMH`.
- Horizon: monthly.
- Score: `return(price, 63)`.
- Sizing: `weights: equal`, `side: long_short`, `top: 1`.
- Benchmark: `cash`.

## The result expected, and what refutes it

Expected: `Mkt-RF` beta near `0.00` and positive net Sharpe above cash. Refuted if net Sharpe is below `0.30` or DSR fails `0.95`.

## The test

`uv run python scripts/backtest.py --jobs 1 avgo-smh-fabless-spread`. Record: `backtests/avgo-smh-fabless-spread.json`.

## The result

**Rejected.** Net of costs, the long-short spread achieved near-zero equity beta (`Mkt-RF = +0.009`, `R² = 0.011`) as intended, but 63-day relative momentum whipsawed across earnings gaps and lost `-2.87%` a year at `13.33%` volatility (Sharpe `-0.27`, drawdown `-50.24%`, DSR `0.134`, FF5+Mom alpha `-4.09%/yr`, OOS Sharpe `-0.15`).
