# Three football betting rules with equal weights

Draw `draw-1203024649`: a revise draw for `football-three-rules-hrp`, a weekly portfolio in the sports betting market. This thesis was written before any test.

`football-three-rules-hrp` was rejected, and its thesis did not hold. Its Sharpe ratio over cash was +0.13 a year, below its best member's +0.25. Its write-up gives two causes:

1. **HRP weighs by variance, not by edge.** Until 2019, HRP put 91% to 99% of the bankroll on `football-relegation-sensitive-games`, the sleeve with the smallest variance. That sleeve loses 6.0% per unit staked. From 2019, HRP moved most of the bankroll to `football-odds-dispersion`.
2. **Every sleeve held almost nothing.** The mean gross exposure was 0.03%, so the bill rate was almost all of the return.

This revision changes one thing: the weighting. It keeps the same three members, with their own parameters, and gives each sleeve a third of the bankroll at each rebalance. So it tests the first cause alone. It can't address the second cause. A portfolio spec can't lever a sleeve, and changing the members' stakes would revise the members, not the portfolio.

## The claim

With equal weights, the three football rules of `football-three-rules-hrp` give a higher Sharpe ratio over cash than the same three rules under HRP.

## The mechanism

The three sleeves' excess returns are close to uncorrelated: from −0.02 to +0.002 in the earlier run. HRP saw that, and then gave each sleeve a weight in inverse proportion to its variance. The sleeve that bets least often has the smallest variance, and that sleeve has a negative edge. So HRP's weights went against the edge. 1/N reads no variance, no correlation and no mean, so it can't make that error. Each sleeve has a third of the bankroll, so the sleeve with the edge, `football-odds-dispersion`, has a third from its first bet, and not 0% before 2019.

DeMiguel, Garlappi and Uppal (2009) find that, out of sample, 1/N usually has a higher Sharpe ratio than optimised weights, because the estimation error costs more than the optimisation gains. Here, the estimation error is large: a sleeve with four bets a season has few returns from which to estimate its variance.

Who loses: the bookmakers whose prices the rules beat, if they beat any. As before, the portfolio adds no edge. It only changes how the members' edges are spread.

## The sources

- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: "Optimal Versus Naive Diversification: How Inefficient is the 1/N Portfolio Strategy?", *Review of Financial Studies* 22(5). The review read a 2005 draft, whose data end in November 2004, and not the published paper, whose datasets differ. So the published paper's sample end is not known here. Its tests are on stock and index portfolios, not on bets. The spec has no `source`, because a split at a date from stock data says nothing about this rule's edge.
- Kritzman, Page and Turkington (2010), reviewed in `docs/literature/fallacy-of-1-over-n.md`, argue the opposite: with long samples, optimised weights beat 1/N. This test is one case of that question.
- `football-three-rules-hrp`'s run: the members' sleeves on its calendar, from 2000-08-11 to 2026-05-24, had Sharpe ratios over cash of +0.25 (`football-odds-dispersion`), +0.01 (`football-promoted-away-start`) and −0.11 (`football-relegation-sensitive-games`).

## The exact rule

- Strategies: `football-promoted-away-start`, `football-odds-dispersion` and `football-relegation-sensitive-games`, each run with its own parameters, on its own leagues, by the betting replay. These are the same members as in `football-three-rules-hrp`.
- Each sleeve is a share of one bankroll. A sleeve's stakes are its rule's stakes, as shares of the sleeve.
- The calendar is every date on which a member has a return. On a date when a member doesn't bet, its sleeve earns the bill rate.
- Weighting: `equal`, a third to each sleeve, with no window.
- Rebalance: at the first date of each ISO week. Between rebalances, the sleeves drift. Moving money between sleeves costs nothing, because it is cash.
- Benchmark: cash, the three-month bill rate.

## The result expected, and what refutes it

Expected: a Sharpe ratio over cash above +0.13 a year, the HRP portfolio's, and still below +0.25, the best member's. The deflated Sharpe ratio may pass the level, as HRP's did, but the position check will still fail, because the exposure stays near 0.

Refuted if the Sharpe ratio over cash is at or below +0.13 a year on the same calendar. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level, its excess over cash is above 0, and it passes the position check.
