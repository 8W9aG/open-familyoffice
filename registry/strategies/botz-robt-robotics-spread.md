# BOTZ versus ROBT robotics thematic spread

## In brief

- **Claim:** Ranking `BOTZ` and `ROBT` on trailing 63-day momentum and holding the winner long against the laggard short strips out equity beta while isolating concentrated Japan/AI leadership over broad tiered robotics.
- **Rule:** Each month, rank `BOTZ` and `ROBT` on trailing 63-day return and hold the winner long and the laggard short in equal halves.
- **Result:** Sharpe -0.05 and +2.4% a year, against bills' +2.8% a year, from 2018 to 2026, with a drawdown of 22.8%; rejected.

## The claim

`BOTZ` is cap-weighted with roughly 32% Japanese industrial automation and concentrated AI leaders, whereas `ROBT` uses tiered equal weighting across roughly 100 names. Pairing them long-short on 63-day relative momentum should neutralize market beta while capturing thematic dispersion.

## The mechanism

Both ETFs track robotics and artificial intelligence equities (Ben-David et al., 2023; Babina et al., 2024). Holding equal long and short legs cancels shared equity risk (`BOTZ` has a `1.24` beta to `SPY`), leaving pure index-construction and country-weight spread.

## The sources

- Ben-David, I., Franzoni, F., Kim, B., & Moussawi, R. (2023). Competition for Attention in the ETF Space. *Review of Financial Studies*, 36(3), 987–1042 (`docs/literature/etf-competition-for-attention.md`).
- Babina, T., Fedyk, A., He, A. X., & Hodson, J. (2024). Artificial intelligence, firm growth, and product innovation. *Journal of Financial Economics*, 151, 103745 (`docs/literature/ai-investment-firm-growth.md`).
- `docs/tickers/BOTZ.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `BOTZ`, `ROBT`.
- Horizon: monthly.
- Score: `return(price, 63)`.
- Sizing: `weights: equal`, `side: long_short`, `top: 1`.
- Benchmark: `cash` (three-month US Treasury bills, `DTB3`).

## The result expected, and what refutes it

Expected: positive net Sharpe above cash with near-zero `Mkt-RF` beta. Refuted if net return trails cash after spreads and borrow costs or DSR misses `0.95`.

## The test

`uv run python scripts/backtest.py --jobs 1 botz-robt-robotics-spread` over `2018-07-03` to `2026-12-31` (`2,136` trading days). Record: `backtests/botz-robt-robotics-spread.json`.

## The result

**Rejected.** The pair neutralized equity exposure (`Mkt-RF = -0.019`, `R² = 0.012`), posted `+0.32%/yr` FF5+Mom alpha, and delivered `+0.53` post-2019 out-of-sample Sharpe. However, `13.21%` cumulative trading costs (driven by `ROBT`'s 19 bps spread) left full-sample net return at `+2.43%` a year versus cash's `+2.84%`, for a Sharpe of `-0.05`, drawdown `-22.79%`, and DSR `0.448`.

## The rerun of 2027-01-02

On 2027-01-02 the harness ran the rule again after a correction to short positions (#5170). A short now pays the whole of each payout. Before, it paid only what is left after the tax withheld from a holder, which is 85% of a US dividend. The verdict is still **rejected**. The return a year went from +2.43% to +2.40%, and the daily Sharpe ratio over bills went from -0.045 to -0.051. The figures above, other than those in the summary, are from earlier runs.
