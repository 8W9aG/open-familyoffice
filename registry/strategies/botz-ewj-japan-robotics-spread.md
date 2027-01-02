# BOTZ versus EWJ Japan robotics relative-value spread

## In brief

- **Claim:** Pairing `BOTZ` against `EWJ` long-short on trailing 63-day momentum strips out shared Japan and yen beta while isolating global AI and industrial robotics relative strength.
- **Rule:** Each month, rank `BOTZ` and `EWJ` on trailing 63-day return and hold the winner long and the laggard short in equal halves.
- **Result:** Sharpe -0.07 and +1.7% a year, against bills' +2.6% a year, from 2017 to 2026, with a drawdown of 22.0%; rejected.

## The claim

Roughly one-third of `BOTZ` consists of Japanese industrial automation exporters (Adachi, Kawaguchi & Saito, 2024). Ranking `BOTZ` and `EWJ` long-short should cancel shared Japan equity and currency risk while harvesting global robotics leadership.

## The mechanism

Equal-weighted long-short monthly rotation between `BOTZ` and `EWJ` targets zero market beta (`Mkt-RF`) and captures sustained relative trends between global AI/robotics leaders and broad Japanese equities.

## The sources

- Adachi, D., Kawaguchi, D., & Saito, Y. U. (2024). Robots and Employment: Evidence from Japan, 1978–2017. *Journal of Labor Economics*, 42(2), 591–634 (`docs/literature/robots-and-employment-japan.md`).
- `docs/tickers/BOTZ.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `BOTZ`, `EWJ`.
- Horizon: monthly.
- Score: `return(price, 63)`.
- Sizing: `weights: equal`, `side: long_short`, `top: 1`.
- Benchmark: `cash` (three-month US Treasury bills, `DTB3`).

## The result expected, and what refutes it

Expected: positive net Sharpe above cash with `Mkt-RF` near zero. Refuted if net return trails cash after costs or DSR falls below `0.95`.

## The test

`uv run python scripts/backtest.py --jobs 1 botz-ewj-japan-robotics-spread` over `2017-01-04` to `2026-12-31` (`2,512` trading days). Record: `backtests/botz-ewj-japan-robotics-spread.json`.

## The result

**Rejected.** Equity beta vanished (`Mkt-RF = -0.002`, `R² = 0.034`), confirming that `EWJ` cancels `BOTZ`'s systematic risk cleanly. However, `13.84%` cumulative turnover costs reduced net return to `+1.80%` a year versus cash's `+2.59%`, producing a Sharpe of `-0.06`, drawdown `-21.82%`, DSR `0.425`, and FF5+Mom alpha `-0.79%/yr`.

## The rerun of 2027-01-02

On 2027-01-02 the harness ran the rule again after a correction to short positions (#5170). A short now pays the whole of each payout. Before, it paid only what is left after the tax withheld from a holder, which is 85% of a US dividend. The verdict is still **rejected**. The return a year went from +1.80% to +1.71%, and the daily Sharpe ratio over bills went from -0.060 to -0.071. The figures above, other than those in the summary, are from earlier runs.
