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

**Paper trade, but the edge is probably gone after the true borrow fee.** Net of spreads and the default borrow fee of 0.20% a year, the spread returned +6.10% a year. That is +1.79% over the +4.31% of bills. The volatility is 1.00% a year, the Sharpe ratio is +2.59, the Sortino ratio is +3.85, and the largest drawdown is 0.51%. It passes the deflated Sharpe ratio (1.000), StepM and the excess after costs (one-sided p = 0.0002). Its alpha on the five factors and momentum is +1.68% a year, with a standard error of 0.38%.

- **The true fee to borrow `BITO` takes the whole gain.** On 2026-12-31 Interactive Brokers listed a fee of 4.08% a year, not 0.20%. The short is half of the book, so the true fee costs about 1.9 points a year more. That leaves about -0.2% a year over bills. This is an estimate from one day's fee. The harness has not run it (#5182).
- **The tax on short sales is not modelled.**
- **The sample is short.** It has 669 days, and no crisis.

## The rerun of 2027-01-02

The first record of this rule was too good, because of an error in the harness (#5170). A short paid only 85% of each US payout, which is what is left after the tax withheld from a holder. A true short pays the whole payout. `BITO` pays out a large part of its price each year, so the error was large here. After the correction, the return a year went from +9.28% to +6.10%, and the daily Sharpe ratio over bills went from +3.76 to +2.59. The verdict is still **paper trade**.
