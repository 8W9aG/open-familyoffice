# SPY at a 12% volatility target, measured on a week of hourly bars

Draw `draw-1209180132`: an explore draw for an hourly strategy in the equities market. This thesis was written before any test.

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
