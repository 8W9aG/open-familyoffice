# Cotton futures after crude oil rises

Draw `draw-1216195731`: an explore draw for a monthly strategy in the futures market. This thesis was written before any test.

## In brief

- **Claim:** A rise in crude oil over a quarter comes before gains in cotton futures, because polyester made from oil then costs more.
- **Rule:** Each month, hold CT if FRED's spot WTI price rose over its last 63 daily values, else bills.
- **Result:** Sharpe −0.22 against CT's −0.15 from 2000 to 2026, with a drawdown of 85% against 89%; rejected.

## The claim

A rise in the price of crude oil over a quarter is followed by a rise in cotton futures. So, at the start of each month, hold cotton futures (`CT`) if the spot price of WTI crude rose over its last 63 daily values, and hold bills if it fell. This earns more of cotton's return per unit of risk than holding `CT` at all times.

## The mechanism

Cotton and polyester are substitutes in yarn and fabric. Polyester is made from oil products, so its cost goes up and down with crude oil. When crude rises, polyester costs more, and spinning mills move some of their blends to cotton. So the demand for cotton goes up. Mills set their blends some months ahead, and cotton's supply is fixed for a crop year. So the move in the price of cotton can come later than the move in crude. The trader who loses is a hedger or speculator who prices cotton from its own crop news only, and does not add the change in the price of its substitute.

A second path is the cost of growing cotton. Fuel and fertiliser are part of that cost. This path acts over a crop year, which is slower than the rule's month.

Commodities also move together because of the dollar and the economy. Those common moves are a risk for this rule: a rise in crude after a fall in the dollar can show only the dollar. The related unit `commodity-etfs-dollar-falling-quarter` held five commodity ETFs after the broad dollar fell, and was rejected. This unit reads crude, not the dollar, and holds one future, so it is a new idea, not a revision of that unit.

## The sources

This unattended run read no outside source (#1528), and `docs/literature/` has no page on cotton or polyester. So the thesis rests on the mechanism only. It has no source, no sample end and no publication date, and the spec sets no `source`. The whole backtest is one sample.

## What the dependency graph says

No ticker report exists for `CT`. The build as of 2020-01-01 suggests one edge into cotton: `yahoo-finance/MGC=F -> yahoo-finance/CT=F` (lag 3 days, sign -1, daily). It has no edge from crude oil to cotton in the suggestions. This thesis uses no edge, so the spec names none.

## The exact rule

- Ticker: `CT` (ICE cotton No. 2), Yahoo's continuous front month, back-adjusted by ratio at each roll (#2836).
- Signal: FRED's spot WTI crude price, `DCOILWTICO`, as known at each bar. It is read and never held. The spot price has no roll jumps.
- Horizon: monthly. The rule acts at the start of each month and holds for the month.
- Hold `CT` long while `return(series(fred.DCOILWTICO), 63) > 0`, so crude rose over its last 63 daily values, about one quarter. Else hold bills.
- Sizing: the whole book in `CT`, long only.
- No parameter is tuned. The 63-value window is one quarter, the time in which a mill can change its blend, chosen before the test.
- The benchmark is `CT` bought and held.

## The result expected, and what would refute it

- Expected: a Sharpe ratio above that of `CT` bought and held, with a smaller drawdown, because the rule is in bills for about half of the months.
- Refuted: a Sharpe ratio at or below the benchmark's, or a rule that fails the deflated Sharpe ratio or the exposure null, so that when it holds cotton is no better than chance.

## The test

`uv run python scripts/backtest.py cotton-follows-crude-quarter` ran the spec once, from 2000-02-02 to 2026-12-15 (6,739 daily periods), with costs, before UK tax. It is the first trial of its family. `CT` is Yahoo's front month, back-adjusted by ratio at each roll (#2836).

## The result

The verdict is **rejected**. Net of costs and before UK tax, the rule lost 5.3% a year, with a Sharpe ratio of −0.24, a volatility of 21% and a largest drawdown of 87%. `CT` bought and held lost 5.8% a year, with a Sharpe ratio of −0.13 and a drawdown of 88%. The rule held `CT` 57% of the time, in 45 trades.

- The deflated Sharpe ratio is 0.111 over 1 trial, against the level of 0.95. StepM does not reject a zero alpha.
- The excess over the benchmark after costs and tax is below zero.
- In the months that it held `CT`, the mean return was −0.033% a day, and the exposure null puts the rule at its 18th percentile (p = 0.82). So when crude had risen, cotton did no better than in a random choice of months with the same exposure.
- The rule's beta to `CT` is 0.55, which is near its time in the market. So the rule mostly holds a part of cotton's return, and the signal adds nothing to it.

**The thesis did not hold.** The Sharpe ratio is not above the benchmark's, and the in-market return is no better than chance. The unit has no `source`, so it has no "after the source" check.

`CT` bought and held lost about 80% from 2000 on the back-adjusted series, which charges each roll. The rule pays that roll cost in the months that it holds `CT`, so it cannot beat bills unless its months are much better than the others.

## What the unit had to do without

- A price of polyester. The mechanism goes through the cost of polyester staple fibre, but no registered dataset gives it, so the rule reads crude oil as a proxy. Crude also moves with the dollar and the economy, which carry no substitution.
- A source. This unattended run read no outside paper, so the 63-value window and the monthly clock are this test's own choices.
- The curve. With only the front month, the rule cannot tell a rise in cotton's spot price from a change in its roll yield.

## Datasets that would help

Two entries are under `wanted` in the spec: a polyester staple fibre price, to read the substitute itself, and `norgate-futures` (Norgate Data, paid), for single cotton contracts and a curve.

## Literature issues

None. The thesis cites no source, and this unattended run read none.
