# Three football betting rules with inverse-volatility weights

Draw `draw-1204151525`: a revise draw for `football-three-rules-equal`, a daily-horizon draw in the sports betting market. This thesis was written before any test.

`football-three-rules-equal` was rejected, and its thesis did not hold. Its Sharpe ratio over cash was +0.02 a year, below the +0.13 of `football-three-rules-hrp`, the unit that it revised. Its write-up gives the cause: equal capital is not equal risk. The sleeve of `football-promoted-away-start` has a volatility of 11.4% a year, and the other two sleeves have 1.7% and 2.2%. So, with a third of the bankroll on each sleeve, that one sleeve gave 94.5% of the portfolio's variance. The portfolio was close to that one sleeve, which has a Sharpe ratio over cash of +0.01.

This revision changes one thing again: the weighting. It keeps the same three members, with their own parameters, and weighs each sleeve in inverse proportion to its volatility over its last 500 match dates. So each sleeve has about the same share of the risk. It is the third weighting of these three members: HRP, 1/N, and now inverse volatility.

## The claim

With inverse-volatility weights, the three football rules of `football-three-rules-equal` give a higher Sharpe ratio over cash than the same three rules with equal weights.

## The mechanism

The three sleeves' excess returns are close to uncorrelated: from −0.02 to +0.002 in the earlier runs. Maillard, Roncalli and Teïletche (2010) show that, when the correlations are equal, the equal risk contribution (ERC) portfolio is the inverse-volatility portfolio. So here inverse volatility gives each sleeve close to a third of the risk.

With equal risk on uncorrelated sleeves, the portfolio's Sharpe ratio is close to the sum of the sleeves' Sharpe ratios over √3. With the earlier run's sleeve Sharpe ratios, +0.25, +0.01 and −0.11, that is about +0.09. Under 1/N, the portfolio's Sharpe ratio was close to the one sleeve that held the risk, +0.01. So the gain comes from giving `football-odds-dispersion`, the sleeve with the largest Sharpe ratio, a third of the risk and not about 2%.

Inverse volatility differs from HRP. With three close to uncorrelated sleeves, HRP is close to inverse variance, 1/σ², which pushes the weights further to the sleeve with the least variance. Inverse volatility, 1/σ, is between 1/N and inverse variance.

Two limits on the gain:

- `football-odds-dispersion` bets only from the 2019/20 season. Before then its sleeve is cash, its excess returns don't vary, and it gets weight 0. Then the two other sleeves share the bankroll, about 16% and 84%, and most of the bankroll goes to `football-relegation-sensitive-games`, which has a negative Sharpe ratio. That is the same as HRP before 2019.
- A window of 500 match dates is about 2.5 years. A sleeve that bets a few times a season has few bets in its window, so its volatility estimate is noisy.

Who loses: the bookmakers whose prices the rules beat, if they beat any. The portfolio adds no edge. It only changes how the members' edges are spread.

## The sources

- Maillard, Roncalli and Teïletche (2010), reviewed in `docs/literature/equal-risk-contribution.md`: "The Properties of Equally Weighted Risk Contribution Portfolios", *The Journal of Portfolio Management* 36(4). The review read the May 2009 working paper. Its tests are on industry sectors, commodities and asset classes, not on bets. The spec has no `source`, because a split at a date from those data says nothing about this rule's edge.
- `football-three-rules-equal`'s run: the sleeves' volatilities, 11.4%, 1.7% and 2.2% a year, and their Sharpe ratios over cash, +0.01 (`football-promoted-away-start`), +0.25 (`football-odds-dispersion`) and −0.11 (`football-relegation-sensitive-games`), from 2000-08-11 to 2026-05-24.
- `football-three-rules-hrp`'s run: the HRP weights, 91% to 99% on `football-relegation-sensitive-games` until 2019.

## The exact rule

- Strategies: `football-promoted-away-start`, `football-odds-dispersion` and `football-relegation-sensitive-games`, each run with its own parameters, on its own leagues, by the betting replay. These are the same members as in `football-three-rules-equal` and `football-three-rules-hrp`.
- Each sleeve is a share of one bankroll. A sleeve's stakes are its rule's stakes, as shares of the sleeve.
- The calendar is every date on which a member has a return. On a date when a member doesn't bet, its sleeve earns the bill rate.
- Weighting: `inverse_volatility` with `window: 500`. Each sleeve's weight is 1/σ of its last 500 returns less the bill rate, scaled so the weights sum to 1. A sleeve whose last 500 excess returns don't vary gets 0. Before 500 dates are known, the weights are equal.
- Rebalance: at the first date of each ISO week, as for the earlier two units. Between rebalances, the sleeves drift. Moving money between sleeves costs nothing, because it is cash.
- Benchmark: cash, the three-month bill rate.

## The result expected, and what refutes it

Expected: a Sharpe ratio over cash above +0.02 a year, the equal-weight portfolio's, near +0.09, and below +0.25, the best member's. It may be above or below HRP's +0.13. The position check will fail again, because the mean exposure stays near 0, so the unit will not be a candidate.

Refuted if the Sharpe ratio over cash is at or below +0.02 a year on the same calendar. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level, its excess over cash is above 0, and it passes the position check.
