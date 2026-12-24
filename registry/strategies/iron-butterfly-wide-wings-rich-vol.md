# Sell the S&P 500 iron butterfly when wings are wide and options are rich

Draw `draw-1224235544`: a revise draw for a monthly strategy in the options market, revising `iron-butterfly-when-wings-are-wide`. I commit this thesis before any test.

## The claim

At the start of each month, hold `CBOE-BFLY` only when two conditions hold together. First, FRED's VIX (`VIXCLS`, as known then) is at or below 17.32. Second, the VIX exceeds `SPY`'s 21-day realised volatility by at least 2.6 volatility points. Hold three-month Treasury bills otherwise. After costs, this rule earns more than bills. It also earns a higher net Sharpe ratio and a smaller maximum drawdown than `iron-butterfly-when-wings-are-wide` and than `CBOE-BFLY` bought and held.

## The mechanism

The parent strategy (`iron-butterfly-when-wings-are-wide`) failed because it checked only the width of the wings. It held `CBOE-BFLY` whenever the VIX was at or below 17.32, where the 5% wings sit at least one monthly standard deviation from the strike. That rule lost to bills (−1.2% a year over bills, Sharpe ratio −0.17, drawdown 54.6%).

The parent's own Black–Scholes table shows what was missing. At a VIX of 17.32, the 5% wings cancel 61% of the at-the-money straddle's vega. The remaining 39% equals about 9.1 basis points of payoff per volatility point. Because each monthly roll costs 23.8 basis points, implied volatility must exceed realised volatility by at least 2.6 volatility points. That gap pays for the roll.

The parent never checked whether that gap was present. When the VIX is low, two very different states exist:

- **Wide wings with rich options:** Implied volatility sits well above recent realised volatility. The seller collects a variance risk premium large enough to cover the 23.8-basis-point roll.
- **Wide wings with cheap or waking volatility:** Recent realised volatility is already near or above the VIX. The variance premium is small or negative, or a calm market is starting to break. Entering then pays the full roll cost with no expected edge.

Adding the 2.6-point floor filters out the second state. Buyers of index options for protection or leverage still lose to the seller when options are rich and the wings leave enough net vega.

Against it:

- Realised volatility over 21 days is backward-looking. A sudden shock from a calm month can still blow through the 5% wings before realised volatility rises.
- `CBOE-BFLY` is not delta-hedged between rolls. A steady rally or sell-off moves the index away from the strike and creates directional losses even when volatility is low.
- The rule rebalances at the start of the month, while `CBOE-BFLY` rolls on the third Friday. So an entry can buy a butterfly halfway through its life.
- `CBOE-BFLY` lost money net of costs from 2010 to 2026 in the parent's test. A tighter filter may only hold bills more often without turning the net excess return positive.

## The sources

- Carr, P. and Wu, L. (2009). Variance Risk Premiums. *Review of Financial Studies* 22(3). Its review is `docs/literature/variance-risk-premiums.md`. It is the main source. It finds that selling 30-day S&P 500 variance earned a large premium over realised variance. Its data run from January 1996 to February 2003. The journal published it online on 10 April 2008.
- Derman, E. and Miller, M. (2016). The Volatility Smile. Its review is `docs/literature/volatility-smile.md`. It expresses hedged option profit through gamma and the gap between implied and realised variance, which sets the break-even volatility gap against roll costs.

Neither source tests an iron butterfly or this combined gate. Combining the wing-width ceiling with the Black–Scholes break-even gap is this draw's revision.

**Hindsight.** I read the write-up of `iron-butterfly-when-wings-are-wide` and the `CBOE-CNDR` family write-ups before writing this thesis. I know that `iron-butterfly-when-wings-are-wide` lost to bills over 1990 to 2026 and that its worst months were calm months that broke. I also know that `CBOE-BFLY` lost money after 2010 and after Cboe started the live index in 2015. I have not computed any return of `CBOE-BFLY` conditioned on the variance risk premium.

**Family.** This strategy revises `iron-butterfly-when-wings-are-wide` and sets `family: iron-butterfly-when-wings-are-wide`. It is the second trial in the family.

## What the dependency graph says

`CBOE-BFLY` has no report in `docs/tickers/`. Neither the current dependency graph nor the suggested edges as of 2020-01-01 name any `CBOE-` ticker. The thesis uses no graph edge, and the spec sets no `edges`.

## The exact rule

- Ticker: `CBOE-BFLY`. Benchmark: three-month Treasury bills (`cash`), the butterfly's collateral.
- Read without trading: `SPY` (`reads: [SPY]`) and FRED's `VIXCLS`, as known then. Because `SPY` starts in 1993, the backtest runs from 1993 to 2026.
- Rebalance: monthly, on daily bars.
- Condition: `series(fred.VIXCLS) <= $ceiling and difference(series(fred.VIXCLS), ratio(volatility(ticker(SPY), window), $unit)) >= $min_gap`. Hold 100% `CBOE-BFLY` when true, and 100% bills when false.
- Parameters:
  - `ceiling: 17.32` (5 × √12, inherited from the parent so 5% wings sit at least one monthly standard deviation away).
  - `window: 21` (one trading month of daily `SPY` returns).
  - `unit: 0.00062994` (1 / (100 × √252), converting daily return standard deviation into VIX volatility points).
  - `min_gap: 2.6` (the Black–Scholes break-even volatility gap at VIX 17.32 for a 23.8-basis-point roll cost).
- I tuned none of the parameters on returns. This draw will try no other value.

## The result expected, and what refutes it

Expected: the rule holds `CBOE-BFLY` in roughly 20% to 40% of months, with annualised volatility below 6% and a smaller maximum drawdown than the parent's 54.6%. Given `CBOE-BFLY`'s poor net return after 2010 and its 23.8-basis-point roll cost, a rejection remains likely even if the filter improves on the parent.

Refuted if any of these is true:

- The mean return over bills after costs is at or below zero.
- The net Sharpe ratio is at or below that of `iron-butterfly-when-wings-are-wide` or of `CBOE-BFLY` bought and held.
- The maximum drawdown is not smaller than the parent's 54.6%.
- On the months held, `CBOE-BFLY` does not beat bills by more than on the months the parent held but this rule skipped.
