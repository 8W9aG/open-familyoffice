# SPY at a 12% volatility target, measured on a week of hourly bars

Draw `draw-1209180132`: an explore draw for an hourly strategy in the equities market. This thesis was written before any test.

## In brief

- **Claim:** SPY scaled each hour to a constant volatility, measured on a week of hourly bars, earns a higher Sharpe ratio than SPY held.
- **Rule:** Each hour, hold SPY at the share that gives 12% volatility on 35 hourly bars, at most 1, kept within a 25% buffer, else bills.
- **Result:** Sharpe +0.46 against SPY's +0.40 from 2000 to 2026, with a drawdown of 41% against 56%; candidate.

## The claim

SPY earns a higher Sharpe ratio when its position is scaled each hour to a constant volatility, measured on the last week of hourly bars, than when it is held at a constant size. An hourly rule that holds SPY at the share that gives a 12% volatility a year on its last 35 hourly bars (five sessions), never above 1, and holds bills with the rest, beats SPY bought and held on the Sharpe ratio and on the drawdown, after costs.

## The mechanism

The leverage effect. Equity volatility rises after losses and stays high, but the expected return does not rise with it. So a position scaled by the inverse of recent volatility is small in the turbulent spells after a fall, when each unit of risk pays least, and large in calm spells. Selling after losses works like a short-horizon trend rule, so it also cuts the left tail. Harvey et al. find the Sharpe gain for equities and credit, not for bonds, currencies or commodities.

Why hourly: a daily estimate needs weeks of days to see a spike. Thirty-five hourly bars see the first sessions of a selloff (August 2015, February 2018, March 2020) and cut the share within a day or two, before most of the high-volatility spell has passed. Harvey et al. list "daily or intraday data" as a choice to count (the review's trials to count). The cost is more trading: the scale moves each hour, so a 25% buffer keeps the share unless its target moves by more than a quarter.

Who loses to it: the holders who keep a constant exposure through a volatility spike, and the buyers that the scaled position sells to as volatility rises.

## The sources

- Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M. and Van Hemert, O. (2018). *The Impact of Volatility Targeting.* The Journal of Portfolio Management 45(1), Fall 2018, 14–33. Reviewed in [`docs/literature/impact-of-volatility-targeting.md`](../../docs/literature/impact-of-volatility-targeting.md). US equities from 1927 to 2017 go from a Sharpe ratio of 0.40 unscaled to 0.49 scaled (Exhibit 5). Its sample end is 2017 and its publication 2018, as the source states them.
- Moreira, A. and Muir, T. (2017). *Volatility-Managed Portfolios.* The Journal of Finance 72(4). Reviewed in [`docs/literature/volatility-managed-portfolios.md`](../../docs/literature/volatility-managed-portfolios.md).
- Cederburg, S., O'Doherty, M. S., Wang, F. and Yan, X. (2020). Reviewed in [`docs/literature/volatility-managed-portfolios-reply.md`](../../docs/literature/volatility-managed-portfolios-reply.md). It finds that the gain mostly fails in real time.
- In this repo, [`es-vol-target`](es-vol-target.md) ran the daily rule on E-mini futures: Sharpe +0.26 net against ES's +0.25, rejected. [`crypto-vol-managed-hourly`](crypto-vol-managed-hourly.md) measured volatility on hourly bars for Bitcoin and Ether. This unit asks whether hourly measurement helps where the daily rule gave almost nothing.

## The exact rule

- Ticker: SPY, on Alpha Vantage's hourly bars of the regular session (`alpha-vantage-intraday`), seven bars a day. The first bar of each day carries the overnight return.
- Score: `price`, so SPY is always a candidate.
- Sizing: `weights: equal`, `side: long`, `target_volatility: target` with `target: 0.12`, over `window: 35` hourly bars, and `buffer: 0.25`. The interpreter scales the book down to 12% a year on the last 35 bars, annualised by the bars a year, and never up. The rest earns the bill rate.
- Horizon: hourly, so the share is reviewed each hour.
- Benchmark: SPY bought and held.
- The parameters are set here, before the test, and not tuned. The 12% target is es-vol-target's, so the two differ in the measurement only. The 35-bar window is a week of sessions, the shortest span with enough bars for a stable estimate. The 25% buffer is crypto-vol-managed-hourly's.

## The result expected, and what refutes it

Expected: a Sharpe ratio about 0.1 above SPY's, and a much smaller maximum drawdown, because the share falls within a day or two of the 2008, 2020 and 2022 selloffs. The mean return is lower than SPY's, because the mean share is below 1.

Refuted if the Sharpe ratio after costs is at or below SPY's over the whole span, or after the source's sample end (2018 on). The harness's deflated Sharpe ratio decides the verdict label.

## The result

The test: `scripts/backtest.py spy-vol-target-hourly`, on Alpha Vantage's hourly SPY bars from 2000-01-10 to 2026-12-08 (47,334 periods), with idle cash at the three-month bill rate and UK tax.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.992 against the level 0.95, over 1 trial. StepM does not reject a zero alpha, and the mean excess over SPY after costs and tax is below 0, as it must be for a book that holds 79% of SPY on average. Those two checks fail, but the verdict label is candidate, not paper trade.

| Metric | Strategy, net | SPY bought and held |
| --- | --- | --- |
| Total | +479.7% | +641.6% |
| A year | +6.7% | +7.7% |
| Volatility | 11.2% | 17.8% |
| Sharpe ratio | +0.46 | +0.40 |
| Sortino ratio | +0.65 | +0.56 |
| Max drawdown | −41.0% | −56.2% |

Its mean share of SPY was 79%, and its beta to SPY 0.57. The buffer keeps the trading low: the book turns over about 4 times a year, and costs take 1% of its Sharpe ratio before costs. On Fama and French's five factors and momentum, its daily alpha has a t-statistic of about 0.9, with a market loading of 0.55.

**After the source.** Split at Harvey et al.'s sample end, 2017-12-31: before it, Sharpe +0.48 against SPY's +0.37; after it, +0.95 against +0.77 (15,722 periods). The gain held in both halves, and the edge after the source is about as large as before it.

**Did the thesis hold?** Yes, as stated: the Sharpe ratio after costs is above SPY's over the whole span and after 2018, and the drawdown is 15 points smaller. The gain of 0.06 in the Sharpe ratio is near Harvey et al.'s 0.09 for US equities. It is also larger than the daily rule's gain on ES in [`es-vol-target`](es-vol-target.md) (+0.26 against +0.25), so the hourly measurement seems to help. But two cautions stand:

- The exposure null does not reject: its in-market return sits at the 31st percentile of random exposures with the same profile (p = 0.69), and its excess over an exposure-matched SPY holding is slightly below 0. So most of the gain in the Sharpe ratio comes from holding less SPY with bills, not from when it holds less. The timing adds little that a test of this length can see.
- The two units differ in more than the window: SPY in place of ES, Alpha Vantage's bars in place of Yahoo's front month, and a buffer. So the comparison with es-vol-target is not a clean test of hourly against daily measurement.

## What it did without

- The volatility is a simple standard deviation of 35 bars, not the exponentially weighted estimate of Harvey et al., and the first bar of each day mixes the overnight gap with the first hour.
- The costs use SPY's spread model, not quoted spreads at each hour. At 4 turns a year the cost is small whatever the spread.
- No leverage: the target is a cap, so the rule cannot raise the share in calm spells, where Harvey et al.'s scaling earns part of its gain.

No dataset would change the result much, so the spec lists none under `wanted`.

## Literature issues

None opened. Harvey et al. (2018), Moreira and Muir (2017) and Cederburg et al. (2020) are already reviewed in `docs/literature/`.
