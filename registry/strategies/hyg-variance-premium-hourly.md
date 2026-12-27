# High-yield bonds while the VIX is above the volatility of stocks' hourly returns

Draw `draw-1227151839`: an explore draw for an hourly strategy in the bonds market. This thesis is committed before any test.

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
