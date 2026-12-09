# Every slow football betting rule under hierarchical risk parity

Draw `draw-1209055032`: a revise draw for a monthly portfolio in the sports betting market. It revises `football-slow-rules-invvol`, so this portfolio is a new trial in that portfolio's family. This thesis was written before any test.

## In brief

- **Claim:** Hierarchical risk parity over every slow football betting rule gives a higher Sharpe ratio over cash than each rule alone.
- **Rule:** Hold the 18 football rules that act monthly or quarterly, revisions included, weighted by hierarchical risk parity over 500 dates, with monthly rebalancing.
- **Result:** Sharpe +0.10 and +2.1% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 13%; rejected.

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

## The result

The test: `scripts/backtest_portfolios.py --betting football-slow-rules-all-hrp`, one run, through the betting-portfolio harness. Each member was replayed alone on its own leagues' matches from football-data, with idle cash at the three-month bill rate. The calendar is 6,312 match dates from 2000-08-11 to 2026-05-31, about 25.8 years, with 139,812 bets in all.

**Verdict label: rejected.** The look-ahead oracle was caught. The deflated Sharpe ratio is 0.692 against the level 0.95, over 1 trial. The mean excess over cash is +0.000011 a period, and StepM doesn't reject a zero alpha. The position check failed: the mean gross exposure is 0.19%, under the least of 1%.

| Metric | Portfolio | `football-slow-rules-invvol` | Cash |
| --- | --- | --- | --- |
| Return in all | +71.3% | −15.3% | +61.1% |
| Return a year | +2.1% | −0.6% | +1.9% |
| Volatility, a year | 2.8% | 12.0% | |
| Max drawdown | −12.7% | −39.2% | |
| Sharpe ratio over cash, a year | +0.10 | −0.15 | |
| Sharpe ratio over cash, to 2018 / after 2018 | +0.18 / −0.19 | −0.18 / −0.06 | |

Each sleeve on this portfolio's calendar, with its mean weight and its share of the portfolio's risk (the Euler share, from its weight in each period):

| Sleeve | Sharpe over cash, a year | To 2018 / after 2018 | Max drawdown | Mean weight | Share of risk |
| --- | --- | --- | --- | --- | --- |
| `football-cod-overreaction` | −0.19 | −0.32 / +0.10 | −94% | 0.6% | 4.1% |
| `football-cod-overreaction-contrast` | −0.09 | −0.21 / +0.18 | −93% | 0.6% | 5.0% |
| `football-cod-overreaction-deciles` | −0.46 | −0.42 / −0.56 | −100% | 0.5% | 9.1% |
| `football-cod-overreaction-europe` | −0.46 | −0.43 / −0.54 | −99% | 0.6% | 5.8% |
| `football-cod-overreaction-favourites` | +0.14 | +0.01 / +0.46 | −46% | 2.3% | 2.5% |
| `football-cod-overreaction-season` | −0.42 | −0.58 / −0.05 | −98% | 0.6% | 4.0% |
| `football-flb-calibration` | −0.01 | — | 0% | 0.4% | 0.0% |
| `football-flb-calibration-by-division` | −0.01 | — | 0% | 0.4% | 0.0% |
| `football-flb-calibration-margin-free` | +0.14 | +0.15 / +0.14 | −35% | 17.6% | 12.5% |
| `football-flb-calibration-margin-free-england` | +0.25 | +0.28 / +0.16 | −32% | 19.7% | 11.2% |
| `football-flb-calibration-rolling` | +0.20 | +0.41 / −0.01 | −10% | 33.9% | 14.5% |
| `football-flb-calibration-southern-europe` | +0.34 | +0.56 / +0.07 | −8% | 15.5% | 9.5% |
| `football-line-move-momentum` | +0.01 | −0.01 / +0.03 | −77% | 0.6% | 1.0% |
| `football-match-significance` | −0.13 | −0.04 / −0.33 | −66% | 1.4% | 2.2% |
| `football-outcome-bias-persistence` | −0.30 | −0.22 / −0.46 | −100% | 0.6% | 1.0% |
| `football-promoted-away-start` | −0.05 | +0.04 / −0.31 | −32% | 2.6% | 13.0% |
| `football-season-start-reversion` | −0.47 | −0.72 / +0.07 | −93% | 1.3% | 1.4% |
| `football-winter-break-form` | −0.29 | −0.33 / −0.18 | −98% | 0.7% | 3.2% |

The excess returns of the sleeves are close to uncorrelated: the median correlation of two sleeves is +0.01. The exceptions are in the families: `football-cod-overreaction-deciles` and `-europe` at +0.69, `-season` and `-deciles` at +0.56, and the two cash sleeves of `football-flb-calibration` at +0.94.

**The thesis did not hold, as the thesis expected.** It named a Sharpe ratio over cash at or below the best member's as a refutation. The portfolio's is +0.10 a year. The best member's sleeve is `football-flb-calibration-southern-europe`'s, at +0.34.

The two changes did what the thesis said they would. The revised unit's Sharpe ratio over cash was −0.15. This portfolio's is +0.10, within the range of −0.15 to +0.15 that the thesis expected, and its drawdown is −12.7% against −39.2%. No losing sleeve holds most of the risk: the six `football-cod-overreaction` rules hold 30% of the risk together, and `football-cod-overreaction-deciles`, the largest of them, holds 9%. HRP put the correlated revisions of that family in one cluster, so together they got 5% of the weight, about what one single rule got.

But the gain does not come from many small edges, as the mechanism said it could. It comes from where HRP puts the weight. HRP weights by inverse variance, and the `football-flb-calibration` revisions bet rarely, so their sleeves have the lowest variance. The four of them that bet got 87% of the weight and 48% of the risk. They are also the only members with a Sharpe ratio over cash clearly above 0. So the portfolio is mostly those four sleeves, diluted by the others. Each of the 12 other active sleeves has a Sharpe ratio over cash at or below +0.14, and 10 are below 0.

Two cautions make the +0.10 weaker than it looks:

- **Hindsight.** The `football-flb-calibration` revisions were written after their family's first rule placed no bets, and their own results were known before this thesis. The portfolio's positive result rests on them.
- **The split.** To 2018, the portfolio's Sharpe ratio over cash is +0.18. After 2018, it is −0.19. The `football-flb-calibration` revisions that carry the weight fall from +0.41 and +0.56 to −0.01 and +0.07 after 2018. The split is at the sample end of the latest member source (Wheatcroft, 2020), as in the revised unit. The spec has no `source`, so there is no `after the source` check.

The mean gross exposure is 0.19%, down from the revised unit's 0.65%, as the thesis expected. HRP gives most of the weight to the sleeves that bet least, so the portfolio is almost all cash. Its return of +2.1% a year is +0.2% a year above bills.

## What it did without

- **Its family's trials.** A portfolio spec has no `family` field (#1554), so the deflated Sharpe ratio counts 1 trial. This is the family's second weighting and second set of members at least, and the members are themselves the product of many earlier trials.
- **Levered sleeves.** Each rule stakes about 1% of its sleeve a bet, and HRP gives most of the weight to the sleeves that bet least, so the position check fails. #1535 asks to judge low-exposure units against the same time in the market.
- **A quarterly rebalance for the quarterly members.** The harness rebalances at the finest horizon of the members, monthly here. Moving money between betting sleeves costs nothing, so this changes little.
- **Price strategies.** The draw suggested none. The members are football rules only.

## Literature issues opened

None. López de Prado (2016) is reviewed in `docs/literature/hierarchical-risk-parity.md`, and #873 asks for independent tests of HRP against inverse volatility. Angelini and De Angelis (2019) is covered in `docs/literature/football-betting-efficiency.md`. Deutscher, Frick and Ötting (2018) is #1515, and Wheatcroft (2020) is #1467. Goddard and Asimakopoulos (2004) is #1601.
