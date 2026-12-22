# Kodiak Sciences timed by options IV spread and term structure

Built for #3798 to test Cremers and Weinbaum's (2010) put-call parity implied-volatility spread and Bohmann and Patel's (2022) biotech informed-options-flow signal on `KOD` using `alpha-vantage-options`. This thesis was written before any backtest.

## In brief

- **Claim:** Positive call-minus-put IV spread without extreme front-month IV inversion forecasts positive forward returns in `KOD`.
- **Rule:** Weekly, hold `KOD` when `iv_spread` exceeds its 126-bar mean and `term_slope < 0.15`; else three-month Treasury bills.
- **Result:** Net Sharpe −0.02 vs. +0.91 (2022–2026), max drawdown −86.4%, DSR 0.48; rejected.

## The claim

Informed biotech investors often express directional views in the options market ahead of clinical and regulatory milestones, driving call implied volatility above matched-strike put implied volatility. Holding `KOD` only when its matched-strike ATM IV spread is above its trailing six-month mean—and stepping aside when front-month IV spikes more than 15 vol points above back-month IV (signaling imminent binary event risk)—should improve risk-adjusted returns over buy-and-hold.

## The mechanism

- **Informed options demand (Cremers & Weinbaum, 2010):** Buying pressure on calls relative to matched puts creates positive deviations from put-call parity (`iv_spread = call_iv - put_iv`), which predict positive subsequent stock returns.
- **Binary-event term-structure filter:** Ahead of Phase 3 clinical readouts, front-month ATM IV rises sharply above back-month IV (`term_slope > 0.15`). Capping `term_slope` steps into Treasury bills during peak unhedged binary risk.

Counter-arguments:

- **Wide biotech option spreads:** Illiquid strikes on mid-cap biotechs can create noisy IV prints.
- **Short single-stock history:** `KOD` listed options after its October 2018 IPO, giving a narrow sample dominated by two major clinical regimes (2022–2023 collapse and 2026 turnaround).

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

The test: `uv run python scripts/backtest.py kod-options-iv-spread --verbose`, on Yahoo Finance daily `KOD` bars and `alpha-vantage-options/KOD` weekly options-surface bars from 2022-07-12 to 2026-12-18 (1,116 periods), rebalanced weekly. Idle cash earned FRED's three-month bill rate (`DTB3`). It was run once (1 trial).

**Verdict label: rejected.** Look-ahead oracle and position (23.97% mean gross exposure) passed. It failed deflated Sharpe ratio (0.484 vs. 0.95 over 1 trial), StepM, excess after costs and tax (monthly Sharpe gap −0.2596, one-sided $p = 0.8982$), maximum drawdown (86.4% vs. 50% cap), and pool candidate (`null p = 0.839`, in-market PSR 0.560 vs. 0.95).

| Metric | Strategy, net | KOD bought and held |
| --- | --- | --- |
| Total | −42.7% | +1,278.3% |
| A year | −11.8% | +80.7% |
| Volatility | 55.1% | 135.2% |
| Sharpe ratio | −0.02 | +0.91 |
| Sortino ratio | −0.03 | +1.98 |
| Max drawdown | −86.4% | −88.8% |

- **Costs & exposure:** Costs 27.7% of capital (77% of gross Sharpe); turnover 3.8% a rebalance; mean gross exposure 24.0%; time in market 24.0%; capital efficiency −4.8%; DSR 0.48 (1 trial); beta to benchmark 0.17; exposure-matched null $p = 0.839$.

**What the result means.** Weekly `iv_spread` timing with a `term_slope < 0.15` cap is refuted on single-name `KOD`: stepping out during inverted pre-catalyst volatility missed `KOD`'s 2026 DAYBREAK and PEAK turnaround spikes while weekly turnover costs consumed 77% of gross Sharpe. Testing cross-sectional IV-spread ranking across a broader multi-stock biotech universe would reduce single-name event noise.
