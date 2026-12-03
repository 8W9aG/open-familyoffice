# The weekly football betting rules under shrunk minimum-variance weights

Draw `draw-1203054525`: an explore draw for a weekly portfolio in the sports betting market. This thesis was written before any test.

The draw suggested `eth-btc-ratio-hourly` and `football-ghost-games-away`, with `shrunk_min_variance` weighting. The betting-portfolio harness can't hold a betting strategy beside a price strategy (`open_familyoffice/betting_portfolios.py`), so `eth-btc-ratio-hourly` can't be a member. `football-ghost-games-away` acts daily, so it is left out for the draw's weekly horizon. Its bets also fall only from May 2020 to June 2021, so its sleeve is cash on almost every date. The weighting is the draw's own.

## The members

The rule that chooses the members does not read their results: every football rule with a betting replay whose horizon is weekly. They are:

- `football-midweek-away`: the away team in league matches from Tuesday to Thursday, E0 to E3 (Krumer and Lechner, 2018).
- `football-relegation-sensitive-games`: the team fighting relegation on the last day, against an opponent with nothing at stake, SP1, I1, E1 and E2 (Elaad, Kantor and Krumer, 2018).
- `football-relegation-sensitive-games-second-divisions`: the same rule on SP2 and I2.

The last two are trials of one family, but they bet on different divisions, so they never bet on the same match. All three members are weekly, so the portfolio rebalances at the first match date of each ISO week.

## The claim

With long-only minimum-variance weights on the Ledoit–Wolf shrunk covariance matrix, the weekly football rules give a portfolio whose Sharpe ratio over cash is higher than each member's sleeve alone on the same calendar.

## The mechanism

Bets on different matches in different divisions are close to uncorrelated. Minimum variance then puts more weight on the sleeves with less variance, and the shrinkage towards constant correlation keeps the estimate stable when the sleeves bet on few dates. If the sleeves' Sharpe ratios are about equal, the minimum-variance portfolio has the highest Sharpe ratio of all mixes, and it is above each member's.

Who loses: the bookmakers whose prices the rules beat, if they beat any. The portfolio adds no edge of its own.

## The sources

- Ledoit and Wolf (2004), "Honey, I shrunk the sample covariance matrix", reviewed in `docs/literature/honey-shrunk-covariance.md`: the constant-correlation shrinkage target.
- Jagannathan and Ma (2003), reviewed in `docs/literature/jagannathan-ma-constraints.md`: the long-only constraint acts as a shrinkage of the covariance matrix.
- The members' sources: Krumer and Lechner (2018) and Elaad, Kantor and Krumer (2018), as each member's spec gives them.

The weighting's sources test no football data, so they have no sample end here. The spec has no `source`, and there is no `after the source` split.

## The exact rule

- Strategies: `football-midweek-away`, `football-relegation-sensitive-games` and `football-relegation-sensitive-games-second-divisions`, each run with its own parameters on its own divisions by the betting replay.
- Each sleeve is a share of one bankroll. A sleeve's stakes are its rule's stakes, as shares of the sleeve.
- The calendar is every date on which a member has a return. On other dates a sleeve earns the bill rate, as the betting-portfolio harness does.
- Weighting: `shrunk_min_variance`, with `window: 500`, on each sleeve's last 500 returns less the bill rate, from dates before the rebalance only. 500 dates are about two seasons, so each window holds two last days of a season. Until 500 dates have passed, the weights are equal. A sleeve with no bet in the window has weight 0.
- Rebalance: at the first date of each ISO week. Between rebalances, the sleeves drift.
- Benchmark: cash, the three-month bill rate.

## The result expected, and what refutes it

Expected: the claim does not hold, and the weights collapse. The two relegation sleeves bet on a few dates each season only (106 and 40 bets in 26 seasons), so their excess returns are 0 on almost every date of the window, and their variance is far below the midweek sleeve's (11,120 bets). Minimum variance will put almost all of the bankroll on them. I expect a mean weight above 90% on the two relegation sleeves together, a mean gross exposure far below 1%, so the position check fails, and a Sharpe ratio over cash close to that of the relegation sleeves' mix. The minimum-variance optimum reads variance, not the frequency of bets, so it treats a sleeve that rarely bets as a safe asset.

Refuted if the portfolio's Sharpe ratio over cash is at or below the best member's sleeve Sharpe ratio over cash on the same calendar. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level, its excess over cash is above 0, and it passes the position check.
