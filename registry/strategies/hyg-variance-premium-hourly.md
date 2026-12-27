# High-yield bonds while the VIX is above the volatility of stocks' hourly returns

Draw `draw-1227151839`: an explore draw for an hourly strategy in the bonds market. This thesis is committed before any test.

## In brief

- **Claim:** High-yield bonds pay best while options price in more volatility than stocks' hourly returns have just had.
- **Rule:** Each hour, hold HYG while the VIX is above SPY's realised volatility over a month of hourly bars, else bills.
- **Result:** Sharpe +0.15 against HYG's +0.27 from 2007 to 2026, with a drawdown of 31% against 35%; rejected.

## The claim

Each hour, hold `HYG` (iShares iBoxx $ High Yield Corporate Bond ETF) while the VIX is above the volatility that `SPY` realised over its last 147 hourly bars, about a month. Hold three-month Treasury bills otherwise. From 2007, this earns a higher Sharpe ratio than `HYG` bought and held, with a smaller maximum drawdown.

## The mechanism

The variance risk premium is the variance that S&P 500 options price in, less the variance that the index then has. Investors who fear a fall pay for options, so the premium is positive on average. A holder of high-yield bonds has in effect sold a put on the issuers' assets, so the holder bears much the same risk.

- **When the premium is positive,** those who shed credit risk for fear of a fall pay the holder to bear it.
- **When the premium is gone,** stocks have just moved more than options price in. The holder is paid too little for the turbulence at hand, and forced sales may follow. The rule leaves then.

`vwehx-variance-premium` tested this idea on a mutual fund, with daily closes, once a quarter. Its own thesis failed. Its write-up gives two weaknesses that hourly bars address:

- **The measure.** It read 21 daily closes. The source reports that daily returns in place of five-minute returns cut the fit over a quarter from an adjusted R² of 6.82% to 4.45%. The rule here reads 147 hourly returns over the same month.
- **The delay.** It held the fund through the whole fall of February and March 2020, because it acts once a quarter. The rule here can leave within a day of the turbulence.

So this is a revision of that unit, and its spec names the family. The deflated Sharpe ratio counts both trials.

## The sources

- Bollerslev, T., Tauchen, G. and Zhou, H. (2009). Expected Stock Returns and Variance Risk Premia. *Review of Financial Studies* 22(11). Its review is `docs/literature/expected-stock-returns-variance-risk-premia.md`. Its data end in December 2007, and it was published online on 12 February 2009. It tests stock returns over one month and longer. It tests no bond, no trading rule and no span of days, so those steps are mine.

**Hindsight.** I read the results of the registry's `HYG`, `VWEHX` and `TLT` units before I wrote this, and they run to December 2026. I know that realised volatility was extreme in autumn 2008 and March 2020. So the span after the source is out of sample for the source, but not for me.

## What the dependency graph says

`HYG` has no report in `docs/tickers/`, and the edges that the draw may suggest (`registry/graphs/suggested-edges.json`) hold none for it. The thesis uses no edge.

## The exact rule

- Ticker: `HYG`, on hourly bars from Alpha Vantage. Benchmark: `HYG` bought and held.
- Read without trading: `SPY`'s hourly bars, and FRED's `VIXCLS` as known then, which is the close of an earlier day.
- The premium: the VIX over `SPY`'s realised volatility in the same units, less 1. So it is 0 where the two are equal.
- Hold `HYG` once the premium is above 0.10, until it is at or below 0. The position also closes a month (147 bars) after the premium was last above 0.10. Bills at all other times.
- Parameters: `window: 147` bars, 21 sessions of 7 bars, about the month that the VIX covers. `annual: 4200` is 100 × √(252 × 7), which turns an hourly standard deviation into percent a year. `open: 0.10` and `close: 0` keep the rule from trading each time the premium crosses 0. None is tuned, and no other value will be tried in this draw.
- Sizing: all in `HYG` or all in bills.

The sign of a difference of variances is the sign of the difference of volatilities, so the rule needs no squares. The review says that the source finds nearly the same fit with volatilities.

## The result expected, and what refutes it

I expect the rule to hold `HYG` for 75% to 95% of the time, with a Sharpe ratio modestly above the fund's and a clearly smaller drawdown. The main risk is the rebound: realised volatility looks back over a month, so the rule can still hold bills when prices recover.

Any one of these refutes the thesis:

- The net Sharpe ratio is not above that of `HYG` bought and held.
- The maximum drawdown is not smaller than the fund's.
- The mean excess return over `HYG`, after costs and tax, is not above zero.
- The deflated Sharpe ratio, over both trials of the family, is below 0.95.

## The test

`uv run python scripts/backtest.py hyg-variance-premium-hourly --family`, on 2026-12-27. It ran on hourly bars from 2007-05-15 to 2026-12-24 (34,444 periods). Idle cash earns FRED's three-month bill rate (`DTB3`). It is the second trial of its family.

The table's figures are net of costs and before UK tax. Dividends are net of the tax withheld at source. Only the verdict's excess and Sharpe gap over the benchmark are after UK tax.

## The result

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.494 over 2 trials, against the level of 0.95. StepM does not reject a zero alpha at a family-wise error of 10%. The mean excess over `HYG`, after costs and tax, is −0.000014 a period, and the monthly Sharpe ratio is 0.082 below the fund's (one-sided p = 0.95).

| | The rule, net | HYG bought and held |
| --- | --- | --- |
| Total | +62.7% | +105.3% |
| Return a year | +2.5% | +3.7% |
| Volatility | 8.7% | 10.3% |
| Sharpe ratio | +0.15 | +0.27 |
| Max drawdown | −30.6% | −35.2% |

- **Exposure:** it held `HYG` for 88% of the time, inside the expected 75% to 95%.
- **Timing:** the exposure null puts it at the 9th percentile of random timings with the same exposure (p = 0.91). So its choice of hours was worse than most random ones.
- **Costs:** they took 11.5% of capital over the whole span.
- **Factors:** the alpha after the Fama–French five factors and momentum is −1.1% a year (standard error 1.4%).
- **After the source:** from 2008, after the sample of Bollerslev, Tauchen and Zhou (2009) ends, the harness gives a Sharpe ratio of +0.36 against the fund's +0.44. These split figures don't subtract the bill rate. The mean excess is below zero before and after the split.

**By span.** These are my own computations from the record's hourly returns, over bills, with Sharpe ratios times √1,764. They chose nothing in the rule.

| Span | Sharpe, the rule | Sharpe, HYG | Drawdown, the rule | Drawdown, HYG |
| --- | --- | --- | --- | --- |
| 2007 to 2009 | +0.12 | +0.06 | −31% | −35% |
| 2010 to 2019 | +0.54 | +0.68 | −13% | −15% |
| 2020 to 2026 | −0.35 | +0.01 | −16% | −23% |

**The exits.** The record has 80 spells in bills. The rule did better than the fund in 36 of them. Over all the spells together, `HYG` returned +18.2%, and the rule −0.3% after the costs of its trades.

- **It left in time.** `HYG` lost 7.7%, 6.5%, 5.8% and 5.4% in four spells from September to November 2008, and 4.3% from 6 to 9 March 2020.
- **It came back too late.** `HYG` gained 19.8% from 5 to 31 December 2008, and 14.6% from 23 March to 5 May 2020. The rule held bills through both. These two spells cost more than the falls above saved.

**Did the thesis hold?** No. Three of the four refutation clauses are met: the Sharpe ratio is lower than the fund's, the mean excess is below zero, and the deflated Sharpe ratio fails. Only the drawdown is smaller, and by less than five points.

Quicker action did remove the delay that the quarterly unit had in March 2020. It did not help, because the measure still looks back over a month. The fund's largest gains came while the month's realised volatility was still above the VIX, just after the panic. So a negative premium marked the time when high yield paid most as often as the time when it fell.

**This doesn't contradict the source.** The source predicts stock returns over months from the size of the premium. This test switches a high-yield fund by the hour at a premium near zero.

**The other member of the family.** The rerun of `vwehx-variance-premium` counts two trials. Its deflated Sharpe ratio is now 0.960, and its verdict is still `candidate`.

## What it had to do without

- **An intraday VIX.** `VIXCLS` is one close a day, and the rule reads it a day or more late. The realised side moves each hour and the implied side does not. In a panic, the VIX that the rule reads can be too low, so it can leave early or stay out too long.
- **Five-minute returns.** The source uses 78 returns a day, and the rule has 7.
- **Quoted spreads before 2024.** The harness estimates `HYG`'s spread from its ranges until then.

`wanted` records the intraday VIX.

## Literature

The source has its review already, so this unit opens no new literature issue.
