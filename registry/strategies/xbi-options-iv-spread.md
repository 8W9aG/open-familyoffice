# Biotech ETF (XBI) timed by options IV spread and term contango

Built for #3798 to test put-call parity IV spread and volatility term-structure contango on `XBI` using `alpha-vantage-options`. We wrote this thesis before any backtest.

## In brief

- **Claim:** Holding `XBI` only when its IV spread beats its six-month mean and term structure is in contango improves risk-adjusted returns.
- **Rule:** Weekly, hold `XBI` when `zscore(iv_spread, 126) > 0` and `term_slope < 0`. Otherwise hold bills.
- **Result:** Net Sharpe −1.02 vs. +0.18 (2021–2026), max drawdown −56.2% vs. −55.0%, DSR 0.01; rejected.

## The claim

Broad biotech risk regimes show up quickly in `XBI` options. During sector stress, put demand depresses `iv_spread` while front-month IV rises above back-month IV (`term_slope > 0`). Holding `XBI` only when `iv_spread` exceeds its trailing mean and term structure sits in contango (`term_slope < 0`) should avoid bear markets while joining expansions.

## The mechanism

- **Liquid options surface:** Unlike single clinical-stage stocks, `XBI` has tight bid-ask spreads and continuous chains, giving clean ATM IV spread and term-slope readings.
- **Regime filter:** Volatility backwardation (`term_slope > 0`) coincides with macro rate shocks and sector drawdowns. Shifting to Treasury bills during backwardation preserves capital.

Counter-arguments:

- **Late re-entry:** After sharp biotech bottoms, volatility can remain inverted during the first leg of the rebound.
- **Eight-year window:** The initial `alpha-vantage-options` pull covers 2018–2026 (about eight years), limiting statistical power across full market cycles.

## The sources

- Cremers, M., and Weinbaum, D. (2010). Deviations from put-call parity and stock return predictability. *Journal of Financial and Quantitative Analysis* 45(2), 335–367.

## The exact rule

- Ticker: `XBI` (traded). Dataset: `alpha-vantage-options/XBI`.
- Horizon: `weekly`.
- Gate: `zscore(series(alpha-vantage-options.XBI, iv_spread), 126) > 0.0 and series(alpha-vantage-options.XBI, term_slope) < 0.0`.
- Sizing: equal weight (100% `XBI` when open, else Treasury bills).
- Benchmark: `XBI` bought and held.

## The result expected, and what refutes it

Expected: higher Sharpe ratio and smaller maximum drawdown than `XBI` bought and held over 2019–2026.

Refuted if net Sharpe fails to beat `XBI` or if exposure-matched returns lag buy-and-hold.

## The result

The test ran `scripts/backtest.py xbi-options-iv-spread` on Yahoo Finance `XBI` bars and `alpha-vantage-options/XBI` weekly bars from 2021-04-13 to 2026-12-18 (1,430 periods). Idle cash earned FRED's three-month bill rate (`DTB3`). This is the second trial. The first read Alpha Vantage's rounded implied volatility (net Sharpe −0.93, max drawdown −46.2%). This one reads volatilities that we compute from the quotes (#4127).

**Verdict label: rejected.** Look-ahead oracle and position (26.3% mean gross exposure) passed. It failed maximum drawdown (56.2% vs. 50% cap), deflated Sharpe ratio (0.01 vs. 0.95 over 1 trial), StepM, excess after costs and tax, and pool candidate (`null p = 0.995`, in-market PSR 0.03 vs. 0.95).

| Metric | Strategy, net | XBI bought and held |
| --- | --- | --- |
| Total | −47.4% | +24.3% |
| A year | −10.7% | +3.9% |
| Volatility | 14.3% | 32.1% |
| Sharpe ratio | −1.02 | +0.18 |
| Sortino ratio | −1.34 | +0.26 |
| Max drawdown | −56.2% | −55.0% |

- **Costs and exposure:** Costs took 23.5% of capital at 6.6% turnover a rebalance. Mean gross exposure and time in market were 26.3%, capital efficiency −52.5%, DSR 0.01, beta to benchmark 0.20, and exposure-matched null $p = 0.995$.
- **After the source (Cremers & Weinbaum, 2010, split at 2005-12-31):** All 1,430 periods fall after the sample end, with net Sharpe −0.76 against the benchmark's +0.30.

**What the result means.** The data strongly refute requiring both positive `iv_spread` z-score and contango (`term_slope < 0`) on `XBI` (in-market return −0.164% per period over bills, 0.5th percentile against exposure-matched buy-and-hold). In biotech ETFs, the sharpest forward rallies begin out of volatility backwardation (`term_slope > 0`) rather than calm contango.
