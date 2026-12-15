# Graph lead-lag single-leg control (CC from MGC)

Pre-registered single-leg unhedged control for `#3039`, paired with `graph-multileg-fixed` on the top ranked daily tradable lead-lag edge from the 2020-01-01 dependency graph build.

## In brief

- **Claim:** Trading cocoa futures (CC) alone on MGC's 4-day lagged return provides the unhedged baseline for isolating the value of multi-legged hedging.
- **Rule:** Each day, hold CC long when MGC's 4-day return is negative and short when it is positive, with no hedge leg.
- **Result:** Post-build Sharpe ratio of −1.44 over 1,749 periods after 2020-01-01 (full-sample return −42.5% a year, drawdown −100.0%). Verdict: rejected.

## The claim

Comparing `graph-singleleg-fixed` against `graph-multileg-fixed` isolates the risk and return impact of adding the opposing hedge leg (`MGC`) to the same graph edge (`MGC=F -> CC=F`).

## The exact rule

- Ticker: `CC`. Signal series: `yahoo-finance/MGC=F` (`Close`). Benchmark: bills (`cash`). Family: `graph-multileg-fixed` (4 trials).
- Rebalance: daily.
- Score: negative 4-day return of `MGC=F`.
- Sizing: equal weight, `side: sign`, full gross exposure.
- Edge and source date: `all` as of `2020-01-01`, so the verdict reads only the 1,749 periods after `2020-01-01` (`#2744`).

## The test

`uv run python scripts/backtest.py graph-multileg-fixed --family` on 2026-12-16, over 3,673 daily bars from 2012-05-07 to 2026-12-14 (1,749 post-build bars after 2020-01-01).

## The result

**Verdict: `rejected`.** The look-ahead oracle was caught. On the 1,749 post-build periods after 2020-01-01, the deflated Sharpe ratio is 0.000 over 4 trials (level 0.95). StepM does not reject zero alpha, and the post-build Sharpe ratio is −1.44 (mean excess −0.263% a day). Full-sample net return is −42.5% a year with volatility 35.2%, Sharpe ratio −1.43, Sortino ratio −1.87, maximum drawdown −100.0%, and mean gross exposure 97.0%.

## What it did without

- Yahoo's continuous front-month futures carry unadjusted roll jumps (`#464`).

## Literature issues

None opened.
