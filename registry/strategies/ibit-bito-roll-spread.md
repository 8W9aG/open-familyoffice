# IBIT versus BITO spot-futures roll-drag spread

## In brief

- **Claim:** Spot Bitcoin ETFs outperform futures-based Bitcoin ETFs by eliminating CME futures contango roll drag and charging lower sponsor fees.
- **Rule:** Each month, rank `IBIT` and `BITO` on trailing 63-day return and hold the winner long and the laggard short in equal shares, half the book each.
- **Result:** Sharpe +2.59 and +6.1% a year, against bills' +4.3% a year, from 2024 to 2026, with a drawdown of 0.5%; paper trade.

## The claim

BlackRock's spot Bitcoin ETF (`IBIT`) should persistently outperform ProShares' futures-based Bitcoin ETF (`BITO`) on a dividend-adjusted total-return basis whenever CME Bitcoin futures trade in contango. Holding the trailing 63-day winner long and the laggard short captures the structural roll-drag and fee spread while neutralizing both Bitcoin price direction and equity-market beta.

## The mechanism

`BITO` tracks front-month CME Bitcoin futures and must roll expiring contracts each month, paying positive futures basis (contango) plus a higher expense ratio (0.95% versus `IBIT`'s 0.25%). Even after crediting all 35 monthly `BITO` distributions totaling $47.38 per share across 2024–2026, `BITO` returned `-9.86%` total return (`Adj Close`) while `IBIT` returned `+4.62%`. Because both funds track the same underlying Bitcoin price during US Nasdaq/NYSE Arca equity hours, pairing them long-short cancels almost all directional crypto and equity risk.

## The sources

- Hornback, A. M., & Whaley, R. E. (2025). Spot Bitcoin ETFs: The Struggle Was Worth It. *Financial Analysts Journal*, 81(2), 39–50. doi:10.1080/0015198X.2025.2458054 (`docs/literature/spot-bitcoin-etfs-struggle-worth-it.md`).
- `docs/tickers/IBIT.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `IBIT` and `BITO`.
- Horizon: monthly.
- Score: `return(price, 63)`.
- Sizing: `weights: equal`, `side: long_short`, `top: 1` (half the book long, half short).
- Benchmark: `cash` (three-month US Treasury bills, `DTB3`).

## The result expected, and what refutes it

Expected: a market-neutral return stream above Treasury bills with near-zero `Mkt-RF` beta and tight drawdown. Refuted if net Sharpe fails to beat cash after costs, or if `Mkt-RF` exceeds `0.15`.

## The test

`uv run python scripts/backtest.py --jobs 1 ibit-bito-roll-spread` over `2024-05-02` to `2026-12-31` (`669` trading days). Record: `backtests/ibit-bito-roll-spread.json`.

## The result

**Paper trade.** Net of spreads and the default 20 bps/yr borrow fee, the spread returned `+9.28%` a year (`+4.97%` over cash's `+4.31%`) at `1.48%` annualised volatility, delivering a Sharpe ratio of `+3.76`, Sortino `+8.50`, and a maximum drawdown of `-0.51%`. It cleared DSR (`1.000`), StepM, and excess-after-costs (`p = 0.0002`), with `Mkt-RF = -0.0033 ± 0.0039`, FF5+Mom `R² = 0.0162`, and alpha `+4.73%/yr ± 0.75%`. Three caveats apply before live capital: the harness charges a default 20 bps/yr short borrow fee rather than live `BITO` stock-loan rates, short-sale tax is unmodeled, and the 669-day sample spans no historical crisis window.
