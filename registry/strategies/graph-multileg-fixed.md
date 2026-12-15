# Graph lead-lag spread (CC vs MGC), fixed-size control

Pre-registered fixed-size multi-legged control for `#3039`, built on the top ranked daily tradable lead-lag edge from the 2020-01-01 dependency graph build.

## In brief

- **Claim:** A volatility-matched long-short spread between cocoa futures (CC) and micro gold futures (MGC), driven by MGC's 4-day lagged return, hedges shared risk relative to trading CC alone.
- **Rule:** Each day, hold CC and MGC with opposite inverse-volatility weights (63-day window) signed by the negative 4-day return of MGC, at full size.
- **Result:** Post-build Sharpe ratio of −1.32 over 1,752 periods after 2020-01-01 (full-sample return −24.8% a year, drawdown −98.6%); rejected.

## The claim

The dependency graph build as of 2020-01-01 (`all-2020-01-01`) ranked `yahoo-finance/MGC=F -> yahoo-finance/CC=F` (lag 4, sign −1, daily Granger, $q = 3.0 \times 10^{-38}$) as its strongest tradable pair. Holding CC against a volatility-matched opposite leg in MGC serves as the fixed-size multi-legged control for the SPRT sizing family (`graph-multileg-fixed`, four trials).

## The exact rule

- Tickers: `CC`, `MGC`. Benchmark: bills (`cash`).
- Rebalance: daily.
- Signal: negative 4-day return of `MGC`.
- Sizing: inverse volatility over 63 daily bars, `side: sign`, full gross exposure (no SPRT scaling).
- Edge and source date: `all` as of `2020-01-01`, so the verdict reads only the 1,752 periods after `2020-01-01` (`#2744`).

## The test

`uv run python scripts/backtest.py graph-multileg-fixed --family` on 2026-12-16, over 3,676 daily bars from 2012-05-07 to 2026-12-14 (1,752 post-build bars after 2020-01-01).

## The result

**Verdict: `rejected`.** The look-ahead oracle was caught. On the 1,752 post-build periods after 2020-01-01, the deflated Sharpe ratio is 0.000 over 4 trials (level 0.95), StepM does not reject zero alpha, and the post-build Sharpe ratio is −1.32 (mean excess −0.136% a day). Full-sample net return is −24.8% a year with volatility 19.2%, Sharpe ratio −1.48, Sortino ratio −1.95, maximum drawdown −98.6%, and mean gross exposure 97.8%.

Hedging CC with MGC cut volatility from 35.2% (`graph-singleleg-fixed`) to 19.2% and cut annual losses from −42.5% to −24.8%, but daily turnover costs overwhelmed the decayed edge.

## What it did without

- Yahoo's continuous front-month futures carry unadjusted roll jumps (`#464`).
- The rule uses volatility-matched leg weights rather than a rolling OLS or Kalman hedge ratio (`#2997`).

## Literature issues

None opened. Wald (1945) is reviewed in `docs/literature/wald-sequential-tests.md`.
