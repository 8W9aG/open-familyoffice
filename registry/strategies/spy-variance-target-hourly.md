# SPY scaled by the inverse of its hourly variance, at a 12% target

Draw `draw-1217003329`: a revise draw for an hourly strategy in the equities market, on [`spy-vol-target-hourly`](spy-vol-target-hourly.md). This unit is a new trial in that unit's family, after [`spy-vol-target-hourly-levered`](spy-vol-target-hourly-levered.md). This thesis was written before any test.

## The claim

SPY held each hour at the share c / σ², with σ² the annualised variance of its last 35 hourly bars and c = 0.12², capped at 1, earns a higher Sharpe ratio than SPY held. Its gain comes from the timing of the share, so the exposure null rejects, or at least moves toward a rejection, from the parent's p = 0.69.

## What failed in the parent

- The parent, `spy-vol-target-hourly`, held SPY at 0.12 / σ, capped at 1. Its Sharpe ratio was above SPY's (+0.45 against +0.39 in the family rerun), but its exposure null did not reject (p = 0.69). Its excess over an exposure-matched SPY holding was slightly below 0. So most of its gain came from holding 79% of SPY with bills, not from when it held less.
- The second trial, `spy-vol-target-hourly-levered`, let the share rise to 1.5 in calm spells. The mean share rose to 98%, the exposure null moved further away (p = 0.85), and the edge after 2017 was gone. The hours with the most leverage did not pay more for each unit of risk.

So scaling up in calm hours does not help. This trial goes the other way: it keeps the cap of 1 and cuts harder in turbulent hours. With 1/σ, a doubling of volatility halves the share. With 1/σ², it quarters it. If the timing gain is in the most turbulent hours, as Moreira and Muir's mechanism says, a share that falls faster there should show it.

## The mechanism

Moreira and Muir (2017): last month's variance predicts next month's variance well and next month's return barely. So the expected return per unit of variance is lowest just after variance rises. The mean-variance share is μ / (γσ²), so with μ about constant the optimal share is proportional to 1/σ², not 1/σ. Scaling by 1/σ under-reacts. Who loses: investors who hold a constant share through the turbulent spells, as the leverage effect and the slow fall of volatility after a shock make those spells poor in return per unit of risk.

Why hourly: 35 hourly bars (five sessions) see a spike within a day or two. With a power of 2, the share falls fast once the spike is seen, so the book is small for most of a high-volatility spell.

## The sources

- Moreira, A. and Muir, T. (2017). *Volatility-Managed Portfolios.* The Journal of Finance 72(4), 1611–1644. Reviewed in [`docs/literature/volatility-managed-portfolios.md`](../../docs/literature/volatility-managed-portfolios.md). The main source. Its sample ends in 2015, and the working paper was published in 2016 (NBER w22208, April 2016), as the review states them. With the weight capped at 1, its market alpha is 2.12% a year (Table 4), against 4.86% uncapped.
- Cederburg, S., O'Doherty, M. S., Wang, F. and Yan, X. (2020). *On the performance of volatility-managed portfolios.* Journal of Financial Economics 138(1). Reviewed in [`docs/literature/volatility-managed-portfolios-reply.md`](../../docs/literature/volatility-managed-portfolios-reply.md). Scaled against unscaled, the market's Sharpe ratio goes from 0.42 to 0.51, with p = 0.30, and the gain mostly fails in real time. This is the reason to expect a small result.
- Harvey et al. (2018), the family's source, reviewed in [`docs/literature/impact-of-volatility-targeting.md`](../../docs/literature/impact-of-volatility-targeting.md), scales by 1/σ.

## What the dependency graph says

SPY has no ticker research report in `docs/tickers/`. The graph has SPY as a member (`yahoo-finance/SPY`), but its edges come from daily series, and this rule reads only SPY's own hourly bars. The thesis uses no graph edge, and it neither agrees nor disagrees with one.

## The exact rule

- Ticker: SPY, on Alpha Vantage's hourly bars of the regular session (`alpha-vantage-intraday`), as in the parent.
- Score: `price`, so SPY is always a candidate.
- Sizing: `weights: equal`, `side: long`, `target_variance: target` with `target: 0.0144` (a 12% volatility squared), over `window: 35` hourly bars, and `buffer: 0.25`. The interpreter holds min(1, 0.0144 / σ²), with σ² the annualised variance of the last 35 one-bar changes. The rest earns the bill rate.
- The only change from the parent is the power of σ: 2 in place of 1. The level c is fixed at the parent's target, not fitted, so the share is 1 at the same volatility, 12%, as in the parent. The window, the buffer and the cap of 1 stay.
- Benchmark: SPY bought and held.

## The result expected, and what refutes it

Expected: a Sharpe ratio a little above the parent's +0.45 and SPY's +0.39, a mean share below the parent's 79%, a smaller drawdown than the parent's 41%, and an exposure null p below the parent's 0.69. Turnover above the parent's 4 a year, because the share moves twice as fast in σ.

Refuted if the Sharpe ratio after costs is at or below SPY's over the whole span, or after the source's sample end (2016 on). The timing claim is refuted if the exposure null p is not below the parent's 0.69, or if the excess over an exposure-matched SPY holding is at or below 0. The harness's deflated Sharpe ratio, over the family's trials, decides the verdict label.
