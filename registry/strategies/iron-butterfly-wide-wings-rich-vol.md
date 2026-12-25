# Sell the S&P 500 iron butterfly when wings are wide and options are rich

Draw `draw-1224235544`: a revise draw for a monthly strategy in the options market, revising `iron-butterfly-when-wings-are-wide`. I commit this thesis before any test.

## In brief

- **Claim:** Selling the S&P 500 iron butterfly pays when wings are wide and implied volatility exceeds realised volatility by at least 2.6 points.
- **Rule:** Each month, hold `CBOE-BFLY` while the VIX is at or below 17.32 and at least 2.6 points above `SPY`'s 21-day realised volatility, else bills.
- **Result:** Return of +0.7% a year against bills' +2.6% from 1993 to 2026, with a drawdown of 39%; rejected.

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

## The test

`uv run python scripts/backtest.py iron-butterfly-wide-wings-rich-vol --family`, on 2026-12-25. It ran once on daily bars from 1993-04-02 to 2026-12-23 (8,486 periods), with costs, the monthly roll cost and UK tax. Because `SPY` starts in 1993, the test starts three years after the parent's start in 1990. It is the second trial in the `iron-butterfly-when-wings-are-wide` family, and the rerun updated the parent's record to count 2 trials. No parameter changed after the thesis.

## The result

**Verdict: `rejected`, and the test refutes the thesis.** The deflated Sharpe ratio is 0.046 over 2 trials, against the level of 0.95. These checks fail too:

- StepM does not reject a zero alpha at a family-wise error of 10%.
- The excess over bills after costs and tax fails, with a monthly Sharpe gap of −0.099 (one-sided p = 0.98 over 405 months).
- The pool check fails (2,840 in-market days, null p = 0.82, in-market return −0.014% a day, in-market PSR 0.109).

The maximum drawdown check passes at 38.9%, under the 50% cap. The table shows net performance before UK tax over the common 1993-04-02 to 2026-12-23 span.

| 1993 to 2026 | This rule | Parent rule | Bills |
| --- | --- | --- | --- |
| Total | +26.4% | +12.1% | +135.3% |
| Return a year | +0.7% | +0.3% | +2.6% |
| Volatility | 6.1% | 7.2% | 0.2% |
| Sharpe ratio | −0.29 | −0.27 | |
| Max drawdown | −38.9% | −54.6% | 0.0% |

The parent's full-sample Sharpe ratio from 1990 to 2026 is −0.17. Over the common sample, its daily-excess Sharpe ratio is −0.27, matching this rule's −0.27 (−0.29 in the harness).

**Did the thesis hold? No.** Three of the four refutations came true:

| Test fixed in the thesis | Result |
| --- | --- |
| Mean return over bills above zero | **No**, −1.9% a year (net +0.7% against bills' +2.6%) |
| Net Sharpe ratio above the parent | **No**, −0.29 against the parent's −0.17 (full sample) and −0.27 (common sample) |
| Maximum drawdown smaller than the parent's 54.6% | Yes, 38.9% against 54.6% |
| Held months beat skipped parent months | **No**, gross gap +0.07 percentage points a month (SE 0.44), indistinguishable from zero |

**The variance-premium gate did not separate good months from bad ones.** Across 405 months, this rule held `CBOE-BFLY` in 135 months (`VIX <= 17.32` and `gap >= 2.6`) and skipped 64 months that the parent held (`VIX <= 17.32` and `gap < 2.6`). Before costs, `CBOE-BFLY` returned −0.01% a month over bills in the 135 held months (SE 0.23%). It returned −0.08% a month in the 64 skipped parent months (SE 0.37%). In the 206 months with VIX above 17.32, `CBOE-BFLY` returned +0.08% a month over bills before costs (SE 0.25%).

**Why it failed:**

- **Higher turnover and entry costs.** Realised volatility over 21 days moves faster than the VIX alone. So the combined gate entered `CBOE-BFLY` 62 times (versus 41 entries for the parent over a longer span), lifting daily turnover from 0.0088 to 0.0146. Costs took 68% of the pre-cost Sharpe ratio (versus 56% for the parent), pushing net return on held months to −0.34% a month over bills.
- **Calm markets still broke.** The rule's worst months over bills were January 2018 (−8.3%), October 2018 (−8.0%) and October 2014 (−7.3%). Each began with both low VIX and a wide VIX-minus-realised-volatility gap, because realised volatility sat very low just before the shock.
- **Smaller drawdown came only from lower exposure.** Exposure fell from 49.2% to 33.5%, and the drawdown still ran across the exact same span from April 2010 to July 2024.

**Subperiods.** Daily-excess Sharpe ratios over bills (times √252) show the same decay after 2007 as the parent:

| Span | This rule (time in) | Parent rule (time in) | `CBOE-BFLY`, gross |
| --- | --- | --- | --- |
| April 1993 to February 2003 | −0.01 (25%) | +0.02 (35%) | +0.47 |
| March 2003 to 2007 | +0.03 (48%) | +0.27 (74%) | +0.48 |
| 2008 to 2009 | in bills (0%) | in bills (0%) | +0.35 |
| 2010 to 2015 | −0.16 (32%) | −0.47 (55%) | −0.41 |
| 2016 to 2026 | −0.66 (41%) | −0.60 (57%) | −0.34 |

- **After the source.** After Carr and Wu's sample end (2003-02-28), the rule had a Sharpe ratio of −0.09 over 5,990 periods, with mean excess −0.009% a period. The harness warns that the edge was absent.
- **Factor model.** After the Fama–French five factors and momentum, alpha is −1.9% a year (SE 1.0%), with market beta +0.03.

**What I expected and what came.** Time in market (33.5%) fell inside the 20% to 40% range, volatility (6.1%) sat just above 6%, and the drawdown shrank as expected. The filter failed to improve the Sharpe ratio over the parent.

## What it had to do without

- **Costs before 2008.** `roll_bps` (23.8 bps) averages 2008 to 2026 quotes, which likely understates 1993 to 2007 spreads. The `wanted` entry would measure earlier spreads.
- **Pre-1993 `SPY` bars.** `SPY` starts in 1993, shortening the test by three years relative to the parent.
- **A daily delta hedge and roll-aligned entries.** The rule enters on month starts rather than third Fridays and cannot hedge intraday or daily stock drift without single-option backtesting (#482).

## Literature

Both cited sources already have reviews in `docs/literature/` (`variance-risk-premiums.md` and `volatility-smile.md`), so this draw opens no literature issue.
