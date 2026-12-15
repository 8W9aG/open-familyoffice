# Graph lead-lag spread (CC vs MGC), smooth SPRT sizing

Pre-registered smooth SPRT-sized multi-legged test for `#3039`, paired with `graph-multileg-fixed` on the top ranked daily tradable lead-lag edge from the 2020-01-01 dependency graph build.

## In brief

- **Claim:** Scaling the CC vs MGC lead-lag spread by a causal posterior-odds SPRT log-likelihood ratio reduces losses and drawdowns when the graph edge decays after the build.
- **Rule:** Same inverse-volatility CC vs MGC spread as `graph-multileg-fixed`, scaled in $[0, 1]$ by $1 / (1 + \exp(-\Lambda_t))$ after 20 post-build observations (planned Sharpe 0.5).
- **Result:** Post-build Sharpe ratio of −0.84 over 1,752 periods after 2020-01-01 (full-sample return −8.1% a year, drawdown −72.3%, mean gross 27.5%); rejected.

## The claim

Trading a decayed graph edge at full size wastes risk budget. Updating a causal sequential probability ratio test (Wald, 1945) strictly from realized post-build returns up to $t - 1$ shrinks exposure toward zero when realized returns turn negative.

## The exact rule

- Tickers: `CC`, `MGC`. Benchmark: bills (`cash`). Family: `graph-multileg-fixed` (4 trials).
- Signal and leg weights: identical to `graph-multileg-fixed` (negative 4-day return of `MGC`, 63-day inverse volatility).
- SPRT sizing: `sprt_sharpe: 0.5`, `sprt_mode: smooth`, `sprt_min_obs: 20`, `sprt_start: "2020-01-01"`.
- Edge and source date: `all` as of `2020-01-01`, so the verdict reads only the 1,752 periods after `2020-01-01` (`#2744`).

## The test

`uv run python scripts/backtest.py graph-multileg-fixed --family` on 2026-12-16, over 3,676 daily bars from 2012-05-07 to 2026-12-14 (1,752 post-build bars after 2020-01-01).

## The result

**Verdict: `rejected`.** The look-ahead oracle was caught. On the 1,752 post-build periods after 2020-01-01, the deflated Sharpe ratio is 0.000 over 4 trials (level 0.95), StepM does not reject zero alpha, and the post-build Sharpe ratio is −0.84 (mean excess −0.033% a day), against −1.32 for `graph-multileg-fixed`. Full-sample net return is −8.1% a year with volatility 6.6%, Sharpe ratio −1.51, Sortino ratio −2.01, maximum drawdown −72.3%, and mean gross exposure 27.5%.

Smooth SPRT sizing reduced post-build losses and drawdown relative to fixed size by cutting exposure as the edge lost money, though the decayed edge remained unprofitable.

## What it did without

- The rule evaluates one top-ranked edge; cross-sectional performance and exposure-matched random-timing controls are reported in `papers/graph-multileg-sprt/README.md`.

## Literature issues

None opened. Wald (1945) is reviewed in `docs/literature/wald-sequential-tests.md`.
