# Graph lead-lag spread (CC vs MGC), stepped SPRT sizing

Pre-registered stepped SPRT-sized multi-legged test for `#3039`, paired with `graph-multileg-fixed` on the top ranked daily tradable lead-lag edge from the 2020-01-01 dependency graph build.

## In brief

- **Claim:** A stepped Wald SPRT rule that starts at half size and shuts off permanently upon crossing the lower rejection boundary caps losses on a decayed graph edge.
- **Rule:** Same inverse-volatility CC vs MGC spread as `graph-multileg-fixed`, with stepped SPRT sizing (half size until crossing Wald's upper or lower boundary after 20 post-build observations, planned Sharpe 0.5).
- **Result:** Post-build Sharpe ratio of −0.37 over 1,752 periods after 2020-01-01 (full-sample return −6.7% a year, drawdown −69.4%, mean gross 28.4%); rejected.

## The claim

Whereas smooth SPRT sizing retains residual exposure while the log-likelihood ratio is moderately negative, stepped Wald SPRT sizing shuts off exposure permanently once the causal post-build log-likelihood ratio crosses the lower rejection boundary $B = \ln(\beta / (1 - \alpha)) \approx -1.56$.

## The exact rule

- Tickers: `CC`, `MGC`. Benchmark: bills (`cash`). Family: `graph-multileg-fixed` (4 trials).
- Signal and leg weights: identical to `graph-multileg-fixed` (negative 4-day return of `MGC`, 63-day inverse volatility).
- SPRT sizing: `sprt_sharpe: 0.5`, `sprt_mode: stepped`, `sprt_min_obs: 20`, `sprt_start: "2020-01-01"`.
- Edge and source date: `all` as of `2020-01-01`, so the verdict reads only the 1,752 periods after `2020-01-01` (`#2744`).

## The test

`uv run python scripts/backtest.py graph-multileg-fixed --family` on 2026-12-16, over 3,676 daily bars from 2012-05-07 to 2026-12-14 (1,752 post-build bars after 2020-01-01).

## The result

**Verdict: `rejected`.** The look-ahead oracle was caught. On the 1,752 post-build periods after 2020-01-01, the deflated Sharpe ratio is 0.001 over 4 trials (level 0.95), StepM does not reject zero alpha, and the post-build Sharpe ratio is −0.37 (mean excess −0.020% a day), improving by +0.95 Sharpe points over `graph-multileg-fixed` (−1.32) by shutting off the decayed edge. Full-sample net return is −6.7% a year with volatility 6.4%, Sharpe ratio −1.32, Sortino ratio −1.77, maximum drawdown −69.4%, and mean gross exposure 28.4%.

## What it did without

- The rule evaluates one top-ranked edge; cross-sectional performance and exposure-matched random-timing controls are reported in `papers/graph-multileg-sprt/README.md`.

## Literature issues

None opened. Wald (1945) is reviewed in `docs/literature/wald-sequential-tests.md`.
