# The weekly football rules that no portfolio holds, under shrunk minimum-variance weights

Draw `draw-1218064156`: an explore draw for a weekly portfolio in the sports betting market. This thesis was written before any test.

The draw suggested `football-strong-favourites-other-divisions`, `hyg-uk-rate-easing`, `platinum-cheap-against-gold-uptrend`, `polymarket-btc-monthly-calm-long-shot-fade` and `yen-stress-exit`, with `shrunk_min_variance` weighting. The weighting is the draw's own. Of the suggestions, only `football-strong-favourites-other-divisions` is in the sports betting market, so it is a member. It acts monthly, so the portfolio also needs a weekly member to be weekly. `yen-stress-exit` acts daily, so it would make the portfolio daily. The other three suggestions are in other markets.

## The members

The rule that chooses the members does not read their results: every football rule with a betting replay whose horizon is weekly and that no portfolio in `registry/portfolios/` holds, and the draw's suggested football rule. An explore draw puts the units that nothing uses first, and 13 weekly football rules are in no portfolio. They are:

- `football-clean-sheet-fade`: the opponent of the team that kept three clean sheets (P1, F2, D2, D1, SP1).
- `football-draw-fade-england`: against the draw in E0, E1 and E2.
- `football-goal-drought`: the team that has not scored in three matches (P1, F2, SP1, D1, D2).
- `football-heavy-win-fade`: the opponent of a team that won its last match heavily (E0, E2, E3, D2, F2).
- `football-last-home-match`: the home team in its last home match of the season (E2, E3, F2, I2, P1).
- `football-midweek-away-top-flights`: the away team in midweek matches in D1, I1 and SP1.
- `football-pi-ratings`: outcomes where pi-ratings beat the pre-match odds (E0, E1, E3, D2, F2).
- `football-rest-advantage`: the team with more rest, in ten divisions.
- `football-rest-match-load`: the team with the lighter match load, in the same ten divisions. It is a trial of the `football-rest-advantage` family.
- `football-reverse-fixture-revenge`: the team that lost the reverse fixture heavily (F2, D2, E0, E2, E3).
- `football-reverse-fixture-revenge-favourites`: the favourite that lost the reverse fixture heavily, on the same divisions. It is a trial of the `football-reverse-fixture-revenge` family.
- `football-team-home-advantage`: the home team whose own home advantage is large, in twelve divisions.
- `football-upset-favourite-rebound`: the favourite that lost its last match as the favourite (P1, F2, E1, D2, G1).
- `football-strong-favourites-other-divisions`: the team with a fair probability above 0.6 at Pinnacle, in twelve divisions. It acts monthly, from the draw's suggestions.

The finest horizon of the members is weekly, so the portfolio rebalances at the first match date of each ISO week. Each member's own backtest is rejected. Two pairs are trials of one family each, and they often bet on the same matches.

## The claim

With long-only minimum-variance weights on the Ledoit–Wolf shrunk covariance matrix, the 14 football rules give a portfolio whose Sharpe ratio over cash is higher than each member's sleeve alone on the same calendar.

## The mechanism

Most of these rules bet on different matches, or on different sides of the same matches, so their sleeves are close to uncorrelated. With 14 sleeves, minimum variance can spread the bankroll, and the shrinkage towards constant correlation keeps the estimate stable. If the sleeves' Sharpe ratios are about equal, the minimum-variance portfolio has a Sharpe ratio higher than each sleeve's.

Who loses: the bookmakers whose prices the rules beat, if they beat any. The portfolio adds no edge of its own.

## The sources

- Ledoit and Wolf (2004), "Honey, I shrunk the sample covariance matrix", reviewed in `docs/literature/honey-shrunk-covariance.md`: the constant-correlation shrinkage target.
- Jagannathan and Ma (2003), reviewed in `docs/literature/jagannathan-ma-constraints.md`: the long-only constraint acts as a shrinkage of the covariance matrix.
- The members' sources, as each member's spec gives them.

The weighting's sources test no football data, so they have no sample end here. The spec has no `source`, and there is no `after the source` split.

## What the dependency graph says

Nothing. The members bet on football divisions, which have match rows and no daily bars. The graph reads daily bars, so it has no edge into any division (`docs/tickers/SP1.md` and `docs/tickers/D1.md`, section 4). The thesis uses no edge.

## The exact rule

- Strategies: the 14 members above, each run with its own parameters on its own divisions by the betting replay.
- Each sleeve is a share of one bankroll. A sleeve's stakes are its rule's stakes, as shares of the sleeve.
- The calendar is every date on which a member has a return. On other dates a sleeve earns the bill rate, as the betting-portfolio harness does.
- Weighting: `shrunk_min_variance`, with `window: 500`, on each sleeve's last 500 returns less the bill rate, from dates before the rebalance only. 500 dates are about two seasons. Until 500 dates have passed, the weights are equal. A sleeve with no bet in the window has weight 0.
- Rebalance: at the first date of each ISO week. Between rebalances, the sleeves drift.
- Benchmark: cash, the three-month bill rate.

## The result expected, and what refutes it

Expected: the claim does not hold. Every member is rejected alone, and most have a Sharpe ratio over cash below 0, so a mix of them has no edge to keep. A weighting can only choose among losers. Minimum variance reads variance, not how often a sleeve bets. `football-last-home-match` bets about once a season for each team, and `football-strong-favourites-other-divisions` stops in July 2025, so sparse sleeves look like cash and get most of the weight. I expect the portfolio's Sharpe ratio over cash below 0, more than half of the mean weight on the two sleeves with the least variance, and a mean gross exposure under 1%, so the position check fails. The pairs of one family bet on the same matches, so their excess returns will have a correlation above 0.3.

The claim is refuted if the portfolio's Sharpe ratio over cash is at or below the best member's sleeve Sharpe ratio over cash on the same calendar. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level, its excess over cash is above 0, and it passes the position check.
