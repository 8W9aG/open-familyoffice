# SPY at a 12% volatility target on hourly bars, scaled up to 1.5 in calm spells

Draw `draw-1214061207`: a revise draw for an hourly strategy in the equities market, on [`spy-vol-target-hourly`](spy-vol-target-hourly.md). This unit is a new trial in that unit's family. This thesis was written before any test.

## In brief

- **Claim:** SPY scaled each hour to a 12% volatility, up to 1.5 in calm spells as well as down, beats SPY held through the timing of its share.
- **Rule:** Each hour, hold SPY at the share that gives 12% volatility on 35 hourly bars, from 0 to 1.5, kept within a 25% buffer, with bills or borrowing.
- **Result:** Sharpe +0.43 against SPY's +0.39 from 2000 to 2026, with a drawdown of 43% against 56%; candidate.

## The claim

The volatility-targeted SPY book of `spy-vol-target-hourly` earns a higher Sharpe ratio than SPY held, and the timing of its scale adds to that, when the book can scale SPY up in calm spells as well as down in turbulent ones. A rule that holds SPY each hour at the share that gives a 12% volatility a year on its last 35 hourly bars, from 0 up to 1.5, and holds bills with the rest or borrows at the bill rate plus the margin spread, beats SPY bought and held on the Sharpe ratio after costs. Its excess return over an exposure-matched SPY holding is above 0.

## What failed in the parent

`spy-vol-target-hourly` was a candidate: Sharpe +0.46 against SPY's +0.40 from 2000 to 2026, and a drawdown of 41% against 56%. But its exposure null did not reject. Its in-market return sat at the 31st percentile of random exposures with the same profile (p = 0.69), and its excess over an exposure-matched SPY holding was slightly below 0. Its mean share was 79%. So most of its gain came from holding less SPY with bills, not from when it held less.

The parent's write-up names the cause: "No leverage: the target is a cap, so the rule cannot raise the share in calm spells, where Harvey et al.'s scaling earns part of its gain." The literature review says the same: the repo's caps on leverage give "the tail benefit at both levels, and only part of the Sharpe benefit" ([`impact-of-volatility-targeting.md`](../../docs/literature/impact-of-volatility-targeting.md)).

This revision changes one thing: the sizing's `leverage` lets the target scale the book up to 1.5. The strategy's `leverage` is 1.5, within the equities margin limit of 2. The ticker, the bars, the target, the window and the buffer stay the parent's. So the two trials differ in the scale-up only.

## The mechanism

The leverage effect, as in the parent. Equity volatility rises after losses and stays high, but the expected return does not rise with it. So the return per unit of risk is low in turbulent spells and high in calm ones. A book scaled to a constant risk holds less in the first and more in the second. The parent could only do the first half. In calm spells, when SPY's hourly volatility is near 8% to 10% a year, it held a share of 1, the same as SPY held. This unit holds 1.2 to 1.5 there. That is the part of Harvey et al.'s scaling that the parent left out.

With the scale-up, the mean share should be near 1, not 79%. So a gain in the Sharpe ratio can no longer come from holding less SPY on average. It must come from the timing of the share. The exposure null tests that.

Who loses to it: the holders who keep a constant exposure through a volatility spike, and the buyers that the scaled book sells to as volatility rises. The cost is borrowing in calm spells, at the bill rate plus the venue's margin spread.

## The sources

- Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M. and Van Hemert, O. (2018). *The Impact of Volatility Targeting.* The Journal of Portfolio Management 45(1), Fall 2018, 14–33. Reviewed in [`docs/literature/impact-of-volatility-targeting.md`](../../docs/literature/impact-of-volatility-targeting.md). US equities from 1927 to 2017 go from a Sharpe ratio of 0.40 unscaled to 0.49 scaled (Exhibit 5), with a scale that goes up as well as down: the review notes that "no leverage cap is stated". Its sample end is 2017 and its publication 2018, as the source states them.
- Moreira, A. and Muir, T. (2017). *Volatility-Managed Portfolios.* The Journal of Finance 72(4). Reviewed in [`docs/literature/volatility-managed-portfolios.md`](../../docs/literature/volatility-managed-portfolios.md).
- Cederburg, S., O'Doherty, M. S., Wang, F. and Yan, X. (2020). Reviewed in [`docs/literature/volatility-managed-portfolios-reply.md`](../../docs/literature/volatility-managed-portfolios-reply.md). It finds that the gain mostly fails in real time, which is the risk here.
- In this repo, the parent [`spy-vol-target-hourly`](spy-vol-target-hourly.md), and [`es-vol-target`](es-vol-target.md), the daily rule on E-mini futures.

## What the dependency graph says

SPY has no ticker research report in `docs/tickers/`. The graph has SPY as a member (`yahoo-finance/SPY`), but its edges come from daily series, and this rule reads only SPY's own hourly bars. The thesis uses no graph edge, and it neither agrees nor disagrees with one.

## The exact rule

- Ticker: SPY, on Alpha Vantage's hourly bars of the regular session (`alpha-vantage-intraday`), seven bars a day. The first bar of each day carries the overnight return.
- Score: `price`, so SPY is always a candidate.
- Sizing: `weights: equal`, `side: long`, `target_volatility: target` with `target: 0.12`, over `window: 35` hourly bars, `buffer: 0.25`, and `leverage: max_leverage` with `max_leverage: 1.5`. The interpreter scales the book to 12% a year on the last 35 bars, annualised by the bars a year, up to a share of 1.5.
- Strategy `leverage: 1.5`. Borrowed cash pays the bill rate plus the venue's margin spread. Idle cash earns the bill rate.
- Horizon: hourly, so the share is reviewed each hour.
- Benchmark: SPY bought and held.
- `family: spy-vol-target-hourly`.
- The parameters are set here, before the test, and not tuned. The target, window and buffer are the parent's. The cap of 1.5 is the midpoint between the parent's 1 and the equities margin limit of 2. It is not chosen from SPY's volatility over the sample.

## The result expected, and what refutes it

Expected: a Sharpe ratio about 0.1 above SPY's and a little above the parent's +0.46, a mean share near 1, and a drawdown below SPY's but above the parent's 41%. The exposure null should move toward a rejection, and the excess over an exposure-matched SPY holding should be above 0.

Refuted if the Sharpe ratio after costs is at or below SPY's over the whole span, or after the source's sample end (2018 on). The timing claim is refuted if the excess over the exposure-matched SPY holding is at or below 0 again. The harness's deflated Sharpe ratio, over the family's trials, decides the verdict label.

## The result

The test: `scripts/backtest.py spy-vol-target-hourly-levered`, on Alpha Vantage's hourly SPY bars from 2000-01-10 to 2026-12-11 (47,355 periods), with idle cash at the three-month bill rate, borrowed cash at the bill rate plus the margin spread, and UK tax. Then `scripts/backtest.py spy-vol-target-hourly-levered --family` reran the parent, so that both records count the family's 2 trials.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.986 against the level 0.95, over 2 trials. StepM does not reject a zero alpha, and the Sharpe ratio over the bills falls short of SPY's by 0.007 a period after costs and tax. Those two checks fail, but the verdict label is candidate, not paper trade.

| Metric | This unit, net | The parent, net (rerun) | SPY bought and held |
| --- | --- | --- | --- |
| Total | +514.0% | +466.5% | +622.2% |
| A year | +7.0% | +6.7% | +7.6% |
| Volatility | 12.9% | 11.2% | 17.8% |
| Sharpe ratio | +0.43 | +0.45 | +0.39 |
| Sortino ratio | +0.60 | +0.63 | +0.55 |
| Max drawdown | −43.1% | −41.0% | −56.2% |
| Mean share of SPY | 98% | 79% | 100% |
| Exposure null p | 0.85 | 0.69 | — |

The scale-up did what the rule asked of it: the mean share rose from the parent's 79% to 98%, so this book holds about as much SPY as SPY held does. Its beta to SPY is 0.63. It turns over about 10 times a year, against the parent's 4, and costs take 5% of its Sharpe ratio before costs, against the parent's 2%. On Fama and French's five factors and momentum, its daily alpha has a t-statistic of about 0.6, with a market loading of 0.61.

**After the source.** Split at Harvey et al.'s sample end, 2017-12-31: before it, Sharpe +0.47 against SPY's +0.36, the same as the parent's +0.47; after it, +0.79 against SPY's +0.79 (15,743 periods), against the parent's +0.92. The harness's `after the source` check warns: the mean excess after 2017 is −0.002% a period. So the edge after the source is gone. The scale-up cost the parent's whole edge after 2017.

**Did the thesis hold?** No. The Sharpe ratio after costs is above SPY's over the whole span, and level with it after 2017, so the first refutation does not quite apply. But the claim of this revision was that the timing adds to the gain once the mean share is near 1. That claim is refuted:

- The excess over an exposure-matched SPY holding is −0.003% a period, at or below 0 as in the parent.
- The exposure null moved away from a rejection, not toward one: the in-market return sits at the 15th percentile of random exposures with the same profile (p = 0.85), against the parent's 31st (p = 0.69).
- The Sharpe ratio fell from the parent's +0.45 to +0.43, not up to the expected 0.1 above SPY's.

So with the mean share held near 1, a 35-bar volatility target on SPY adds nothing that this test can see over SPY held. The parent's gain in the Sharpe ratio came from holding less SPY with bills, as its exposure null said. The hours with the most leverage are calm ones, and this test does not show that those hours paid more for each unit of risk than other hours, after the cost of borrowing and the extra trading. A likely cause, not tested here, is that a 35-bar estimate is lowest just before a sudden selloff, so the book is at its largest when the selloff starts. The revision gives the family a second trial, and the parent stays a candidate.

## What it did without

- The volatility is a simple standard deviation of 35 bars, not the exponentially weighted estimate of Harvey et al., and the first bar of each day mixes the overnight gap with the first hour. These are the parent's choices, kept so that the two trials differ in the scale-up only.
- The costs use SPY's spread model, not quoted spreads at each hour.
- The cap of 1.5 is one value. Harvey et al. state no cap. A higher cap would hold more in calm spells, and this result gives no reason to expect it to do better.

No dataset would change the result much, so the spec lists none under `wanted`.

## Literature issues

None opened. Harvey et al. (2018), Moreira and Muir (2017) and Cederburg et al. (2020) are already reviewed in `docs/literature/`.
