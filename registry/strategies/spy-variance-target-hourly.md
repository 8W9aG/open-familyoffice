# SPY scaled by the inverse of its hourly variance, at a 12% target

Draw `draw-1217003329`: a revise draw for an hourly strategy in the equities market, on [`spy-vol-target-hourly`](spy-vol-target-hourly.md). This unit is a new trial in that unit's family, after [`spy-vol-target-hourly-levered`](spy-vol-target-hourly-levered.md). This thesis was written before any test.

## In brief

- **Claim:** SPY scaled each hour by the inverse of its 35-bar variance, not its volatility, beats SPY held through the timing of its share.
- **Rule:** Each hour, hold SPY at min(1, 0.12² / σ²) on 35 hourly bars, kept within a 25% buffer, with bills for the rest.
- **Result:** Sharpe +0.45 against SPY's +0.39 from 2000 to 2026, with a drawdown of 37% against 56%; candidate.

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

## The result

The test: `scripts/backtest.py spy-variance-target-hourly`, on Alpha Vantage's hourly SPY bars from 2000-01-10 to 2026-12-15 (47,369 periods), with idle cash at the three-month bill rate and UK tax. Then `scripts/backtest.py spy-variance-target-hourly --family` reran the two earlier members, so that all three records count the family's 3 trials. No member's verdict changed.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.988 against the level 0.95, over 3 trials. StepM does not reject a zero alpha, and the Sharpe ratio over the bills falls short of SPY's by 0.008 a period after costs and tax. Those two checks fail, but the verdict label is candidate, not paper trade.

| Metric | This unit, net | The parent, net (rerun) | The levered trial, net (rerun) | SPY bought and held |
| --- | --- | --- | --- | --- |
| Total | +367.8% | +457.9% | +504.6% | +605.0% |
| A year | +5.9% | +6.6% | +6.9% | +7.5% |
| Volatility | 9.2% | 11.2% | 12.9% | 17.8% |
| Sharpe ratio | +0.45 | +0.44 | +0.42 | +0.39 |
| Sortino ratio | +0.62 | +0.62 | +0.59 | +0.55 |
| Max drawdown | −36.8% | −41.0% | −43.1% | −56.2% |
| Mean share of SPY | 70% | 79% | 98% | 100% |
| Beta to SPY | 0.40 | 0.57 | 0.63 | 1 |
| Exposure null p | 0.72 | 0.68 | 0.83 | — |

The power of 2 did what the rule asked: the mean share fell from the parent's 79% to 70%, the beta from 0.57 to 0.40, and the drawdown from 41% to 37%. The book turns over about 9 times a year, against the parent's 4, and costs take 2% of its Sharpe ratio before costs. On Fama and French's five factors and momentum, its daily alpha has a t-statistic of about 1.0, with a market loading of 0.39.

**After the source.** Split at Moreira and Muir's sample end, 2015-12-31: before it, Sharpe +0.43 against SPY's +0.29; after it, +0.99 against SPY's +0.85 (19,278 periods). The Sharpe ratio stays above SPY's after the source. But the harness's `after the source` check warns: the mean excess over SPY after 2015 is −0.003% a period, as a book that holds 70% of SPY must show in a rising market.

**Did the thesis hold?** In part. The Sharpe ratio after costs is above SPY's over the whole span and after 2015, and the drawdown is the family's smallest, so the first refutation does not apply. But the claim of this revision was that the gain comes from the timing, and that claim is refuted:

- The exposure null p is 0.72, not below the parent's 0.68 in the same rerun. Its in-market return sits at the 28th percentile of random exposures with the same profile.
- The excess over an exposure-matched SPY holding is −0.002% a period, at or below 0, as in both earlier trials.
- The Sharpe ratio rose by only 0.003 over the parent's. That is far below the gain of 0.09 that Moreira and Muir's capped market rule implies, and within the noise of a 27-year test.

So across three trials, the power of σ and the cap change how much SPY the book holds, and so its volatility and drawdown. They do not change how well it times SPY. A 1/σ² share cuts harder in the turbulent hours, but those hours did not pay less per unit of risk by enough to show. This agrees with Cederburg et al. (2020), who find the market's gain from variance scaling not significant (p = 0.30). The hourly measurement does not rescue it. The family's gain in the Sharpe ratio comes from holding less SPY with bills.

## What it did without

- The variance is a simple variance of 35 bars, not Moreira and Muir's realised variance of the past month, and the first bar of each day mixes the overnight gap with the first hour. These are the parent's choices, kept so that the trials differ in the power of σ only.
- The level c is the parent's 12% squared, fixed before the test, not Moreira and Muir's c fitted on the whole sample. The cap of 1 means the book never levers up, as the paper's uncapped rule does.
- The costs use SPY's spread model, not quoted spreads at each hour.

No dataset would change the result much, so the spec lists none under `wanted`.

## Literature issues

None opened. Moreira and Muir (2017), Cederburg et al. (2020) and Harvey et al. (2018) are already reviewed in `docs/literature/`.
