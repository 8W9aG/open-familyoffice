# High-yield bonds while the VIX is above realised volatility

Draw `draw-1223225217`: an explore draw for a quarterly strategy in the bonds market. This thesis is committed before any test.

## The claim

At the start of each quarter, hold `VWEHX` (Vanguard High-Yield Corporate Fund) while the VIX is above the volatility that `SPY` realised over the last 21 trading days, and three-month Treasury bills otherwise. From 1993, this earns a higher Sharpe ratio than `VWEHX` bought and held, with a smaller maximum drawdown.

## The mechanism

The variance risk premium is the variance that options on the S&P 500 price in, less the variance that the index then has. Investors who fear a fall pay for options, so the premium is positive on average. Bollerslev, Tauchen and Zhou measure it with what is known on the day: the VIX squared less the variance realised over the last month. They report that a high premium comes before high stock returns, and that the link is strongest over a quarter.

A high-yield bond carries the same risk. Its holder has in effect sold a put on the issuer's assets. So when investors pay well for protection, the holder of high yield should be paid well too:

- **When the premium is positive,** the market pays its sellers of insurance. Those who shed credit risk for fear of a fall lose to the holder.
- **When the premium is negative,** the market has just moved more than options now price in. The seller of insurance is paid too little for the turbulence at hand, and more losses and forced sales may follow. The rule leaves then.

The registry's other `VWEHX` and `HYG` rules read credit spreads, bank lending, the yield curve, inflation, the level of volatility or past returns. None reads the gap between implied and realised volatility.

## The sources

- Bollerslev, T., Tauchen, G. and Zhou, H. (2009). Expected Stock Returns and Variance Risk Premia. *Review of Financial Studies* 22(11). I cite it from memory, because this unattended run reads no web page. The spec's `source` gives its year, 2009. Its sample end was not read, so it isn't stated.
- `docs/literature/variance-risk-premiums.md`, the review of Carr and Wu (2009). It supports the sign of the premium on the S&P 500, from 1996 to 2003. It doesn't test whether the premium predicts returns.

The first source fits a regression on stock returns. The step to high-yield bonds is my extension, and so is the switch at zero. Zero is the natural line, where insurance is fairly priced, and it leaves no threshold to tune.

**Hindsight.** I chose this rule after I read the summaries of the registry's `VWEHX` and `HYG` units, whose results run to December 2026. I also know that realised volatility was extreme in autumn 2008 and March 2020, and that high yield fell on after the first and rebounded after the second. So no span is fully out of sample.

## What the dependency graph says

`VWEHX` has no report in `docs/tickers/`. In the build as of 2020-01-01, `SPY` predicts `VWEHX` at a lag of 2 days with a positive sign. That edge is about returns over days, and this rule reads volatility over a month and acts for a quarter. So the thesis neither agrees nor disagrees with it, and the spec sets no `edges`.

## The exact rule

- Ticker: `VWEHX`, from Yahoo Finance, with its distributions reinvested. Benchmark: `VWEHX` bought and held.
- Read without trading: `SPY`, under `reads`, and FRED's `VIXCLS`, as known then.
- Rebalance: quarterly, on daily bars.
- Condition (`when`): `ratio(series(fred.VIXCLS), volatility(ticker(SPY), window)) > $annual`.
- Parameters: `window: 21` bars, about the month that the VIX covers. `annual: 1587.45` is 100 × √252. It turns a daily standard deviation into the VIX's units, percent a year, so it is a unit and not a threshold. Neither is tuned, and no other value will be tried in this draw.
- Sizing: `weights: equal`, `side: long`: all in `VWEHX` when the condition holds, all in bills otherwise.

The sign of a difference of variances is the sign of the difference of volatilities. So the rule compares volatilities, which needs no squares.

## The result expected, and what refutes it

Expected: the rule holds `VWEHX` for 80% to 95% of the time, with 5 to 25 quarters in bills. It leaves for the last quarter of 2008, which should cut the largest loss. It also leaves for the second quarter of 2020 and misses that rebound. With so few exits, the test has little power, and a modest gain in the Sharpe ratio may not pass the deflated Sharpe ratio.

Refuted if any of these is true:

- The net Sharpe ratio is at or below `VWEHX`'s.
- The maximum drawdown is not smaller than `VWEHX`'s.
- The mean excess return over `VWEHX` after costs is at or below zero.
- The deflated Sharpe ratio is below the harness's 0.95 level.
