# Kodiak Sciences timed by options IV spread and term structure

Built for #3798 to test Cremers and Weinbaum's (2010) put-call parity IV spread and Bohmann and Patel's (2022) biotech options signal on `KOD`. We wrote this thesis before any backtest.

## In brief

- **Claim:** Positive call-minus-put IV spread without extreme front-month IV inversion forecasts positive forward returns in `KOD`.
- **Rule:** Weekly, hold `KOD` when `iv_spread` exceeds its 126-bar mean and `term_slope < 0.15`. Otherwise hold bills.
- **Result:** Net Sharpe −0.98 vs. +0.91 (2022–2026), max drawdown −94.2%, DSR 0.02; rejected.

## The claim

Informed biotech investors often trade options ahead of clinical milestones. That demand pushes call implied volatility above matched-strike put implied volatility. Holding `KOD` when its ATM IV spread beats its trailing six-month mean should capture that flow. Stepping aside when front-month IV spikes more than 15 vol points above back-month IV should avoid binary trial crashes.

## The mechanism

- **Informed options demand (Cremers & Weinbaum, 2010):** Call demand relative to matched puts creates positive `iv_spread = call_iv - put_iv`. That spread forecasts positive stock returns.
- **Binary-event term-structure filter:** Ahead of Phase 3 clinical readouts, front-month ATM IV rises sharply above back-month IV (`term_slope > 0.15`). Capping `term_slope` shifts to Treasury bills during peak unhedged binary risk.

Counter-arguments:

- **Wide biotech option spreads:** Illiquid strikes on mid-cap biotechs can create noisy IV prints.
- **Short single-stock history:** `KOD` listed options after its October 2018 IPO. Its sample reflects two clinical regimes: the 2022–2023 collapse and 2026 recovery.

## The sources

- Cremers, M., and Weinbaum, D. (2010). Deviations from put-call parity and stock return predictability. *Journal of Financial and Quantitative Analysis* 45(2), 335–367.
- Bohmann, M., and Patel, S. (2022). Informed options trading prior to FDA announcements. *Journal of Business Finance & Accounting* 49(5–6), 993–1021.

## The exact rule

- Ticker: `KOD` (traded). Dataset: `alpha-vantage-options/KOD`.
- Horizon: `weekly`.
- Gate: `zscore(series(alpha-vantage-options.KOD, iv_spread), 126) > 0.0 and series(alpha-vantage-options.KOD, term_slope) < 0.15`.
- Sizing: equal weight (100% `KOD` when open, else Treasury bills).
- Benchmark: `KOD` bought and held.

## The result expected, and what refutes it

Expected: higher Sharpe ratio and materially smaller maximum drawdown than `KOD` bought and held (−99% peak-to-trough).

Refuted if net Sharpe fails to beat `KOD` buy-and-hold or if the rule misses `KOD`'s major recovery rallies while catching its clinical crashes.

## The result

The test ran `scripts/backtest.py kod-options-iv-spread` on Yahoo Finance `KOD` bars and `alpha-vantage-options/KOD` weekly bars from 2022-07-12 to 2026-12-21 (1,117 periods). Idle cash earned FRED's three-month bill rate (`DTB3`). This is the second trial. The first read Alpha Vantage's rounded implied volatility (net Sharpe −0.07, max drawdown −88.0%). This one reads volatilities that we compute from the quotes (#4127).

**Verdict label: rejected.** Look-ahead oracle and position (28.5% mean gross exposure) passed. It failed DSR (0.020 vs. 0.95), StepM, and excess after costs ($p = 0.9973$). It also failed max drawdown (94.2% vs. 50%) and pool candidate (`null p = 1.000`).

| Metric | Strategy, net | KOD bought and held |
| --- | --- | --- |
| Total | −92.3% | +1,229.4% |
| A year | −43.8% | +79.0% |
| Volatility | 50.5% | 135.1% |
| Sharpe ratio | −0.98 | +0.91 |
| Sortino ratio | −1.25 | +1.96 |
| Max drawdown | −94.2% | −88.8% |

- **Costs and exposure:** Costs took 27.5% of capital at 4.8% turnover a rebalance. Mean gross exposure and time in market were 28.5%, capital efficiency −169.1%, DSR 0.02, beta to benchmark 0.14, and exposure-matched null $p = 1.000$.
- **The signal's error:** `KOD`'s options have wide quotes. The median size of `iv_spread` is 4.2 volatility points, and the median error from half of each bid-ask spread is 43.9 points. Every bar is within its error. On 18 of 305 bars, no matched pair has a bid on both sides, so there is no volatility at all.

**What the result means.** The data refute weekly `iv_spread` timing with a `term_slope < 0.15` cap on single-name `KOD`. Stepping out during inverted pre-catalyst volatility missed `KOD`'s 2026 DAYBREAK and PEAK turnaround spikes. The signal is also mostly quote noise, so the change of one trial's Sharpe ratio from −0.07 to −0.98 says little about informed demand. Testing cross-sectional IV-spread ranking across a broader biotech universe would reduce single-name noise.
