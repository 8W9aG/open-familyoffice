# Every slow football betting rule under hierarchical risk parity

Draw `draw-1209055032`: a revise draw for a monthly portfolio in the sports betting market. It revises `football-slow-rules-invvol`, so this portfolio is a new trial in that portfolio's family. This thesis was written before any test.

## What failed, and what this revision changes

`football-slow-rules-invvol` held the three slow football rules that start a family: `football-promoted-away-start`, `football-flb-calibration` and `football-cod-overreaction`. It was rejected, with a Sharpe ratio over cash of −0.15 a year. Two things failed:

- **Too few live sleeves.** `football-flb-calibration` placed no bet, so its sleeve was cash. The portfolio had two active sleeves, and both had a Sharpe ratio over cash below 0.
- **One sleeve held most of the risk.** `football-cod-overreaction`, the worst sleeve, gave 54% of the variance.

This revision makes two changes:

1. **The members are every slow football rule,** not only the first rule of each family. The rule that chooses them is the old rule with one word changed: every football rule with a betting replay whose horizon is monthly or quarterly, revisions included. It does not read their results. There are 18.
2. **The weighting is hierarchical risk parity** (HRP), not inverse volatility. Six members are revisions of `football-cod-overreaction` and six of `football-flb-calibration`. Revisions of one rule bet on many of the same matches, so their returns are correlated. Inverse volatility reads each sleeve's volatility alone, so it would give a family of six correlated sleeves about six times the risk of a single rule. HRP clusters the sleeves by correlation first, and splits the risk between clusters (López de Prado, 2016). So a family with many revisions does not get more risk because it has more revisions.

## The members

Monthly (9): `football-cod-overreaction`, `football-cod-overreaction-contrast`, `football-cod-overreaction-deciles`, `football-cod-overreaction-europe`, `football-cod-overreaction-favourites`, `football-cod-overreaction-season`, `football-line-move-momentum`, `football-match-significance` and `football-season-start-reversion`.

Quarterly (9): `football-flb-calibration`, `football-flb-calibration-by-division`, `football-flb-calibration-margin-free`, `football-flb-calibration-margin-free-england`, `football-flb-calibration-rolling`, `football-flb-calibration-southern-europe`, `football-outcome-bias-persistence`, `football-promoted-away-start` and `football-winter-break-form`.

`football-flb-calibration` and `football-flb-calibration-by-division` placed no bets. Their sleeves are cash, so the weighting gives them weight 0. They stay in the list because the rule that chooses the members does not read results.

## The claim

Under HRP weights, the 18 slow football rules give a portfolio whose Sharpe ratio over cash is higher than each member's sleeve alone on the same calendar.

## The mechanism

With many sleeves that are close to uncorrelated, the portfolio's Sharpe ratio is close to the members' mean Sharpe ratio times the square root of the number of independent bets. So if the slow football rules have a small edge on average, a portfolio of many of them can show it where no single rule does. Three of the families (`football-cod-overreaction`, `football-flb-calibration` and the other single rules) bet on different matches for different reasons, so the clusters should be close to uncorrelated.

Who loses: the bookmakers whose prices the rules beat, if they beat any. The portfolio adds no edge of its own. If the mean edge of the members is below 0, as the bookmaker's margin makes likely, the mix spreads a loss, and its Sharpe ratio stays below 0.

## The sources

- López de Prado (2016), "Building diversified portfolios that outperform out of sample", *Journal of Portfolio Management* 42(4), the source of HRP, which the harness has run since #600.
- The members' sources, as each member's spec gives them: Wheatcroft (2020), Angelini and De Angelis (2019), Deutscher, Frick and Ötting (2018) and Goddard and Asimakopoulos (2004), and the rules that are the registry's own.
- `football-slow-rules-invvol`, the unit that this one revises, and `football-three-rules-hrp`, which ran HRP on three football rules that act weekly.

The weighting's source tests no football data, so it has no sample end here. The spec has no `source`, and there is no `after the source` split.

## The exact rule

- Strategies: the 18 above, each run with its own parameters on its own leagues by the betting replay.
- Each sleeve is a share of one bankroll. A sleeve's stakes are its rule's stakes, as shares of the sleeve.
- The calendar is every date on which a member has a return. On other dates a sleeve earns the bill rate, as the betting-portfolio harness does.
- Weighting: `hrp`, with `window: 500`, on each sleeve's last 500 returns, from dates before the rebalance only. The window is the one the revised unit used, so the weighting is the only change in how the weights are set. A sleeve with no spread in the window (cash) has weight 0. Until the window can be read, the weights are equal.
- Rebalance: at the first date of each month, the finest horizon of the members. Between rebalances, the sleeves drift.
- Benchmark: cash, the three-month bill rate.

## The result expected, and what refutes it

Expected: the claim does not hold. Of the 16 members that bet, the `football-cod-overreaction` family and most of the single rules have a Sharpe ratio over cash below 0 in their own records. Only the `football-flb-calibration` revisions are above 0. The mean of the 16 is below 0. So I expect a Sharpe ratio over cash from −0.15 to +0.15 a year: above the revised unit's −0.15, because no losing sleeve holds most of the risk, but below the best member's sleeve. HRP gives low-variance sleeves large weights, and the `football-flb-calibration` revisions bet rarely, so I expect the mean gross exposure to stay under 1% and the position check to fail again. I expect a smaller drawdown than the revised unit's −39%.

Refuted if the portfolio's Sharpe ratio over cash is at or below the best member's sleeve Sharpe ratio over cash on the same calendar. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level, its excess over cash is above 0, and it passes the position check.

Hindsight: the `football-flb-calibration` revisions were written after their family's first rule failed, and their results were known before this thesis. The rule that chooses the members does not read those results, but the members themselves are the product of earlier trials. A portfolio spec can't yet name its family (#1554), so the deflated Sharpe ratio counts fewer trials than there were.
