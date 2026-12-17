# Every slow football betting rule, with equal weight for each family

Draw `draw-1217140525`: a revise draw for a monthly portfolio in the sports betting market. It revises `football-slow-rules-all-hrp`, so this portfolio is a new trial in the family of `football-slow-rules-invvol`, which that unit revised. This thesis was written before any test.

## In brief

- **Claim:** Equal weight for each family of slow football betting rules gives a Sharpe ratio over cash above 0 and above each rule alone.
- **Rule:** Hold the 42 football rules that act monthly or quarterly, each of their 21 families with 1/21 of the bankroll split equally among its members, with monthly rebalancing.
- **Result:** Sharpe −3.39 and −22.6% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 99.9%; rejected.

## What failed, and what this revision changes

`football-slow-rules-all-hrp` held the 18 football rules that acted monthly or quarterly on 2026-12-09, under hierarchical risk parity (HRP) over 500 match dates. It was rejected, with a Sharpe ratio over cash of +0.10 a year, below its best member's +0.34. Three things failed:

- **The weights went to the sleeves that bet least.** HRP splits the risk by inverse variance at each split. A rule that bets rarely has a low variance, because its sleeve is mostly cash. So four `football-flb-calibration` revisions got 87% of the weight, and the mean gross exposure was 0.19%. The position check failed.
- **The result rested on those four sleeves.** They are revisions written after their family's first rule failed, so the positive result carried hindsight.
- **It did not hold after 2018.** The Sharpe ratio over cash was +0.18 to 2018 and −0.19 after.

This revision makes two changes:

1. **The members are every slow football rule in the registry today.** The rule that chooses them is the revised unit's rule, unchanged: every football rule with a betting replay whose horizon is monthly or quarterly, revisions included. It does not read their results. The registry has grown since 2026-12-09, so the rule now gives 42 rules in 21 families, not 18 rules in 10 families.
2. **The weights are fixed, and they read no returns.** Each family gets an equal share of the bankroll, 1/21. In a family, each member gets an equal share of the family's share. A family is a rule and its revisions, as each spec's `family` field names it. So a family with many correlated revisions gets the risk of one rule, as HRP tried to give it, but the weights do not depend on a sleeve's variance. A rule that bets often keeps its share. This is the 1/N rule (DeMiguel, Garlappi and Uppal, 2009), with the families as the assets.

## The members

The 21 families, with their members:

- `football-cod-overreaction` (7): `football-cod-overreaction`, `-contrast`, `-deciles`, `-europe`, `-europe-opponent`, `-favourites` and `-season`.
- `football-flb-calibration` (8): `football-flb-calibration`, `-by-division`, `-margin-free`, `-margin-free-england`, `-pinnacle-england`, `-portugal`, `-rolling` and `-southern-europe`.
- `football-leader-fade-run-in` (3): `football-leader-fade-run-in`, `football-leader-back-run-in` and `football-leader-back-run-in-other-divisions`.
- `football-season-start-reversion` (4): `football-season-start-reversion`, `football-season-start-continuity`, `football-season-start-goal-difference` and `football-season-start-goal-difference-gap`.
- `football-line-move-momentum` (2): `football-line-move-momentum` and `football-line-move-reversal`.
- `football-outcome-bias-persistence` (2): `football-outcome-bias-persistence` and `football-outcome-bias-lower-edge`.
- `football-winter-home` (2): `football-winter-home` and `football-winter-draw`.
- 14 single rules: `football-big-club-favourites`, `football-clinched-champion-fade`, `football-draws-other-divisions`, `football-head-to-head-dominance`, `football-home-longshot-lay`, `football-international-break-favourite-fade`, `football-low-home-share-away`, `football-match-significance`, `football-mid-priced-fade`, `football-mutual-draw-last-day`, `football-odds-beaters`, `football-promoted-away-start`, `football-strong-favourites-other-divisions` and `football-winter-break-form`.

## The claim

With equal weight for each family, the 42 slow football rules give a portfolio whose Sharpe ratio over cash is above 0 and above each member's sleeve alone on the same calendar.

## The mechanism

The families bet on different matches for different reasons, so their sleeves should be close to uncorrelated. The revised unit found a median correlation of +0.01 between two sleeves. With N close to uncorrelated sleeves of equal risk, the portfolio's Sharpe ratio is close to the members' mean Sharpe ratio times √N. So if the families have a small edge on average, 21 of them can show it where no single family does. The revised unit could not test this, because HRP put most of the weight on four sleeves. Fixed family weights spread the weight over all 21 families. They also keep the active sleeves' capital, so the exposure is the members' mean exposure, not the exposure of the sleeves that bet least.

Who loses: the bookmakers whose prices the rules beat, if the rules beat any. The portfolio adds no edge of its own. If the families' mean edge is below 0, as the bookmaker's margin makes likely, the mix spreads a loss, and its Sharpe ratio over cash stays below 0.

## The sources

- DeMiguel, Garlappi and Uppal (2009), "Optimal versus naive diversification: how inefficient is the 1/N portfolio strategy?", *Review of Financial Studies* 22(5), reviewed in `docs/literature/optimal-versus-naive-diversification.md`. Out of sample, 1/N often matches weights estimated from returns, because it has no estimation error. Its data are stock and index portfolios, not football bets, so it gives no sample end that applies here.
- López de Prado (2016), the source of HRP, which the revised unit used (`docs/literature/hierarchical-risk-parity.md`). Its idea that correlated assets share one cluster's risk is kept here, with the clusters set by family before any test.
- The members' own sources, as each member's spec gives them.

Neither weighting source tests football data, so the spec has no `source`, and there is no `after the source` split.

## What the dependency graph says

The graph links price and macro series to tickers. The members are betting rules on football divisions, and the rule that weights them reads no series. So the thesis uses no graph edge, and agrees or disagrees with none.

## The exact rule

- Strategies: the 42 above, each run with its own parameters on its own leagues by the betting replay.
- Each sleeve is a share of one bankroll. A sleeve's stakes are its rule's stakes, as shares of the sleeve.
- The calendar is every date on which a member has a return. On other dates, a sleeve earns the bill rate, as the betting-portfolio harness does.
- Weights, fixed: each of the 21 families has 1/21 of the bankroll, split equally among its members. So a single rule has 1/21 (4.76%), a member of a family of 2 has 1/42, of 3 has 1/63, of 4 has 1/84, of 7 has 1/147 and of 8 has 1/168. A sleeve that placed no bet stays cash at its weight.
- Rebalance: at the first date of each month, the finest horizon of the members. Between rebalances, the sleeves drift.
- Benchmark: cash, the three-month bill rate.

## The result expected, and what refutes it

Expected: the claim does not hold. Most single football rules in this registry were rejected, and the bookmaker's margin makes a mean edge below 0 likely. The fixed weights move weight from the `football-flb-calibration` revisions, which carried the revised unit, to families that bet more and lost more. So I expect a Sharpe ratio over cash from −0.4 to 0 a year, below the revised unit's +0.10. I expect the mean gross exposure to be higher than the revised unit's 0.19%, from 0.3% to 1%, and the drawdown to be larger than its −12.7%. The position check may still fail, because each rule stakes about 1% of its sleeve a bet.

Refuted if the portfolio's Sharpe ratio over cash is at or below 0, or at or below the best member's sleeve Sharpe ratio over cash on the same calendar. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level, its excess over cash is above 0, and it passes the position check.

Hindsight: I read the revised unit's write-up, with its members' results, before this thesis. The rule that chooses the members and the weights reads no results. But many members are revisions written after earlier trials failed. A portfolio spec can't yet name its family (#1554), so the deflated Sharpe ratio counts fewer trials than there were.

## The result

The test: `scripts/backtest_portfolios.py --betting football-slow-rules-family-equal`, one run, through the betting-portfolio harness. Each member was replayed alone on its own leagues' matches from football-data, with idle cash at the three-month bill rate. The calendar has 6,353 match dates from 2000-08-11 to 2026-05-31, about 25.8 years, with 611,888 bets in all.

**Verdict label: rejected.** The harness caught the look-ahead oracle. The deflated Sharpe ratio is 0.000, against the level 0.95, over 1 trial. The mean excess over cash is −0.0011 a period, and StepM doesn't reject a zero alpha. The maximum drawdown is 99.9%, over the cap of 50%. The position check passed: since #3123, a betting run is judged on its bets, not on its mean gross exposure.

| Metric | Portfolio | `football-slow-rules-all-hrp` | Cash |
| --- | --- | --- | --- |
| Return in all | −99.9% | +71.3% | +61.2% |
| Return a year | −22.6% | +2.1% | +1.9% |
| Volatility, a year | 8.0% | 2.8% | |
| Max drawdown | −99.9% | −12.7% | |
| Sharpe ratio over cash, a year | −3.39 | +0.10 | |
| Sharpe ratio over cash, to 2018 / after 2018 | −3.56 / −2.97 | +0.18 / −0.19 | |

The bankroll fell every year: to 0.30 of its start by the end of 2003, to 0.033 by the end of 2009, and to 0.0014 by May 2026.

Where the loss came from, as each sleeve's share of the portfolio's mean return of −0.00103 a period (its weight in each period times its return):

| Sleeve | Share of the loss | Sharpe over cash, a year | To 2018 / after 2018 | Its own drawdown |
| --- | --- | --- | --- | --- |
| `football-draws-other-divisions` | 34% | −1.80 | −2.14 / −1.03 | −100% |
| `football-mid-priced-fade` | 26% | −2.87 | −3.19 / −2.04 | −100% |
| `football-low-home-share-away` | 15% | −1.23 | −1.12 / −1.45 | −100% |
| `football-odds-beaters` | 8% | −1.28 | −1.37 / −1.06 | −100% |
| `football-winter-draw` | 6% | −1.02 | −1.28 / −0.49 | −100% |
| `football-winter-home` | 4% | −1.06 | −0.95 / −1.31 | −100% |
| The other 36 sleeves | 7% | | | |

The best sleeve on this calendar is `football-flb-calibration-portugal`, at +0.74 (+0.63 to 2018 and +0.95 after). Then come `football-flb-calibration-southern-europe` at +0.34, `football-outcome-bias-lower-edge` at +0.27 and `football-flb-calibration-margin-free-england` at +0.25. Eleven of the 42 sleeves have a Sharpe ratio over cash above 0. Three `football-flb-calibration` sleeves placed no bet, so they stayed cash. The excess returns of the sleeves are close to uncorrelated: the median correlation of two sleeves is −0.00005. The exceptions are revisions in one family, up to +0.94.

**The thesis did not hold, as the thesis expected, but the loss was far larger than expected.** The thesis named a Sharpe ratio over cash at or below 0 as a refutation. The portfolio's is −3.39 a year, and the best member's is +0.74. The thesis expected −0.4 to 0, and a larger drawdown than −12.7%. It did not expect a total loss.

**Why.** Fixed weights with a monthly rebalance hold a constant mix, so each month they put money back into the sleeves that lost it. Four single rules bet often: `football-draws-other-divisions` alone placed 117,723 bets. Each of them lost its whole sleeve, and has a Sharpe ratio over cash from −1.2 to −2.9. Each had 1/21 of the bankroll, and each month the rebalance restored its share. So the portfolio lost about 4.8% of the bankroll for each of them again and again: the four of them made 83% of the loss. The families did spread the risk, as the mechanism said: the sleeves are close to uncorrelated. But the mean edge of the families is below 0, so the mix spread a loss. With weights that do not read returns, the sleeves with the largest variance hold most of the risk, and here they are the sleeves that lost most.

**What this says about the revised unit.** The four sleeves that made most of the loss were not among the revised unit's 18 members: they were added to the registry from 2026-12-09 to 2026-12-11. Its HRP weights read the variance, so they would have given such high-variance sleeves little weight. Its write-up named the weight on the sleeves that bet least as a failure. This test shows the other side of that: weights that read variance also kept the portfolio out of the high-variance losers. Weights that ignore variance gave the losers a full share each month. So the revised unit's +0.10 depended on its weighting more than on its members.

**The split.** There is no `source`, so there is no `after the source` check. To 2018 and after 2018, the Sharpe ratio over cash is −3.56 and −2.97, so the loss is not limited to one period.

## What it did without

- **Its family's trials.** A portfolio spec has no `family` field (#1554), so the deflated Sharpe ratio counts 1 trial. This is the third trial in the family of `football-slow-rules-invvol` at least.
- **A cap on each sleeve's loss.** A sleeve that has lost its money gets its full share again at the next rebalance. The grammar has no rule that stops a sleeve after a drawdown. The fixed weights read no returns, so they could not use one.
- **A quarterly rebalance for the quarterly members.** The harness rebalances at the finest horizon of the members, monthly here. A slower rebalance would refill the losing sleeves less often, but it would not change their sign.

## Literature issues opened

None. DeMiguel, Garlappi and Uppal (2009) is reviewed in `docs/literature/optimal-versus-naive-diversification.md`, and López de Prado (2016) in `docs/literature/hierarchical-risk-parity.md`. The members' sources are reviewed or have issues, as the revised unit's write-up lists.
