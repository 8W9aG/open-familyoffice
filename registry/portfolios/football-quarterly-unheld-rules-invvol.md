# The quarterly football rules that no portfolio holds, under inverse-volatility weights

Draw `draw-1223011256`: an explore draw for a quarterly portfolio in the sports betting market. This thesis was written before any test.

The draw suggested `crypto-momentum-180d-correction-capped-vol-target`, `crypto-real-yield-shock`, `crypto-vol-managed-variance`, `football-big-club-favourites` and `football-relegation-sensitive-games-second-divisions`, with `inverse_volatility` weighting. The weighting is the draw's own. The three crypto rules are in another market. `football-relegation-sensitive-games-second-divisions` acts weekly, so it would make the portfolio weekly. `football-big-club-favourites` acts quarterly in the draw's market, so it is a member.

## The members

The rule that chooses the members does not read their results: every quarterly football betting rule that no portfolio in `registry/portfolios/` held on 2026-12-23, and the draw's one quarterly football suggestion. They are:

- `football-big-club-favourites`: last season's top three clubs when Pinnacle makes them strong favourites, in eleven divisions. It is the draw's suggestion.
- `football-flb-calibration-pinnacle-second-best`: a favourite–longshot curve fitted at Pinnacle and bet at the second-best price, E0 to E3.
- `football-flb-calibration-second-best-southern-europe`: the same rule on I1, SP1 and G1. The two are trials of one family, but they have no division in common.
- `football-high-away-share-england`: every away team of a season that follows two seasons with a high away share, E0 to E3.
- `football-relegation-zone-home-run-in`: the home team in the relegation places in the run-in, in P1, I1, F2, SP2 and I2.

Every member acts quarterly, so the portfolio rebalances once each quarter. Each member's own backtest is rejected, and its result was known when this thesis was written.

## The claim

With weights in inverse proportion to each sleeve's volatility, the five quarterly football rules give a portfolio whose Sharpe ratio over cash is higher than each member's sleeve alone on the same calendar.

## The mechanism

The five rules bet on different matches, or on different sides of a match, so their sleeves should be close to uncorrelated. Inverse volatility then gives each sleeve about the same risk. For uncorrelated sleeves with equal risk, the portfolio's Sharpe ratio is the sum of the members' Sharpe ratios over the square root of their number. So the mix beats every member only when the members' Sharpe ratios are above 0 and close to each other.

Who loses: the bookmakers whose prices the rules beat, if they beat any. The portfolio adds no edge of its own. It can only spread the risk of its members' edges.

## The sources

- Maillard, Roncalli and Teïletche (2010), reviewed in `docs/literature/equal-risk-contribution.md`: inverse volatility is the equal-risk-contribution portfolio when the correlations are equal.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: estimated weights often do no better than equal ones out of sample, so a rule that estimates only volatilities is the cautious choice.
- The members' sources, as each member's spec gives them.

The weighting's sources test no football data, so they have no sample end here. The spec has no `source`, and there is no `after the source` split.

## What the dependency graph says

Nothing. The members bet on football divisions, which have match rows and no daily bars. The graph reads daily series, so it has no edge into or out of a division (`docs/tickers/SP1.md` and `docs/tickers/E3.md`, section 4). The thesis uses no edge.

## The exact rule

- Strategies: the five members above, each run with its own parameters on its own divisions by the betting replay.
- Each sleeve is a share of one bankroll. A sleeve's stakes are its rule's stakes, as shares of the sleeve.
- The calendar is every date on which a member has a return. On other dates a sleeve earns the bill rate, as the betting-portfolio harness does.
- Weighting: `inverse_volatility`, with `window: 500`, on each sleeve's last 500 returns less the bill rate, from dates before the rebalance only. It is the window of two earlier football portfolios, `football-slow-rules-invvol` and `football-quarterly-rules-hrp`. No other window is run. Until 500 dates have passed, the weights are equal. A sleeve with no bet in the window has weight 0.
- Rebalance: at the first date of each quarter. Between rebalances, the sleeves drift.
- Benchmark: cash, the three-month bill rate.

## The result expected, and what refutes it

Expected: the claim does not hold. Every member's Sharpe ratio over its benchmark is below 0 in its own record, so equal risk on them has a Sharpe ratio below 0 too. I expect these four things:

1. The portfolio's Sharpe ratio over cash is below 0, and below the best member's.
2. `football-flb-calibration-second-best-southern-europe` has the largest mean weight in the years when it bets, because it bets least and so has the least volatility.
3. `football-high-away-share-england`, which lost its whole bankroll alone, has the smallest mean weight of the sleeves, and the portfolio's drawdown is under half of that sleeve's.
4. The correlations of the sleeves' excess returns are between −0.1 and 0.1.

The claim is refuted if the portfolio's Sharpe ratio over cash is at or below the best member's sleeve Sharpe ratio over cash on the same calendar. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level, its excess over cash is above 0, and it passes the position check.
