# The slow football betting rules under inverse-volatility weights

Draw `draw-1203053205`: an explore draw for a quarterly portfolio in the sports betting market. This thesis was written before any test.

The draw suggested `bitcoin-attention`, `football-favourites-southern-europe`, `futures-risk-parity-unlevered`, `g10-fx-carry`, `gold-vix-safe-haven` and `yen-stress-exit`, with `hrp` weighting. The betting-portfolio harness can't hold a betting strategy beside a price strategy (#1529), so only football rules can be members. `football-favourites-southern-europe` acts daily, so it is left out for the draw's quarterly horizon. HRP is left out because `football-three-rules-hrp` already tested it on football sleeves.

## The members

The rule that chooses the members does not read their results: every football rule with a betting replay whose horizon is quarterly or monthly. These are the slow rules. They are:

- `football-promoted-away-start` (quarterly): promoted teams away in their first nine matches, D1 and I1.
- `football-flb-calibration` (quarterly): favourite–longshot calibration on E0 to E3, refitted each 90 days.
- `football-cod-overreaction` (monthly): teams whose last five matches ran below their odds, E0 to E3.

The portfolio harness rebalances at the finest horizon of the members, so this portfolio rebalances monthly. A portfolio spec has no horizon of its own.

## The claim

With weights in inverse proportion to each sleeve's volatility, the slow football rules give a portfolio whose Sharpe ratio over cash is higher than each member's sleeve alone on the same calendar.

## The mechanism

`football-three-rules-equal` found that equal capital weights are not equal risk weights. One sleeve had about six times the volatility of the others, so it gave 94.5% of the portfolio's variance. Inverse volatility gives each sleeve about the same risk, if the sleeves are close to uncorrelated. Bets on different matches, in different leagues (D1 and I1 against E0 to E3) and at different times of the season, are close to uncorrelated. For uncorrelated sleeves with equal risk, the portfolio's Sharpe ratio is the sum of the members' Sharpe ratios over the square root of their number. So the mix beats each member only if no member's Sharpe ratio is far above the others'.

Who loses: the bookmakers whose prices the rules beat, if they beat any. The portfolio adds no edge of its own. It can only spread the risk of its members' edges.

## The sources

- Maillard, Roncalli and Teïletche (2010), reviewed in `docs/literature/equal-risk-contribution.md`: inverse volatility is the equal-risk-contribution portfolio when the correlations are equal, and it needs only each sleeve's own volatility.
- The members' sources: Deutscher, Frick and Ötting (2018), Angelini and De Angelis (2019) and Wheatcroft (2020), as each member's spec gives them.
- `football-three-rules-equal` and `football-three-rules-hrp`, for the volatility gap between football sleeves.

The weighting's source tests no football data, so it has no sample end here. The spec has no `source`, and there is no `after the source` split.

## The exact rule

- Strategies: `football-promoted-away-start`, `football-flb-calibration` and `football-cod-overreaction`, each run with its own parameters on its own leagues by the betting replay.
- Each sleeve is a share of one bankroll. A sleeve's stakes are its rule's stakes, as shares of the sleeve.
- The calendar is every date on which a member has a return. On other dates a sleeve earns the bill rate, as the betting-portfolio harness does.
- Weighting: `inverse_volatility`, with `window: 500`, on each sleeve's last 500 returns less the bill rate, from dates before the rebalance only. 500 dates are about two seasons, so each window holds the start of a season. Until 500 dates have passed, the weights are equal. A sleeve with no bet in the window has weight 0.
- Rebalance: at the first date of each month, the finest horizon of the members. Between rebalances, the sleeves drift.
- Benchmark: cash, the three-month bill rate.

## The result expected, and what refutes it

Expected: the claim does not hold. `football-flb-calibration` placed no bet in its own run, so its sleeve is cash and gets weight 0. `football-cod-overreaction` lost 1.4% per unit staked, and `football-promoted-away-start` won 0.35%. With equal risk on one sleeve near 0 and one below 0, the portfolio's Sharpe ratio over cash will be between theirs, so below the best member's. I expect the portfolio to have a smaller drawdown than either active sleeve.

Refuted if the portfolio's Sharpe ratio over cash is at or below the best member's sleeve Sharpe ratio over cash on the same calendar. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level, its excess over cash is above 0, and it passes the position check.
