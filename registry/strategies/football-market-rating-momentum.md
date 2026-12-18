# Back the team whose market rating is rising

Draw: `draw-1218091559` (explore, sports betting, weekly).

## The claim

The odds move a team's strength toward new information in steps, and each step is too small. So a team whose strength in the odds rose over its last six league matches, more than its opponent's did, is still too long. A bet on it to win at the best pre-match price earns more than the margin costs.

## The mechanism

A bookmaker sets each price from its last price for the team and the news since then. People who update a belief from a prior give the prior too much weight (conservatism, Edwards 1968). That is the under-reaction that Barberis, Shleifer and Vishny (1998) use to explain price momentum in stocks. Time-series momentum in futures (`docs/literature/time-series-momentum.md`) is the same pattern in other markets. If a bookmaker anchors on its last price, a change in a team's strength shows in the odds over several matches, and the first changes predict the next ones. The bettors who lose to the rule are those who back the opponent of an improving team at a price that has not yet caught up.

The opposite claim has support too. Wheatcroft (2020) found that the odds overreact to a team's recent results, and this registry's `football-cod-overreaction-*` units test that. But those units read results against the odds. This rule reads the odds alone: the market's own view of a team, and how that view moves. No unit in this registry reads that. The nearest units differ:

- `football-line-move-momentum` reads how Pinnacle's price on a team moved from pre-closing to closing inside each match. This rule reads how the team's strength moved from match to match, across opponents and venues.
- `football-odds-beaters` and `football-cod-overreaction` read results against the odds, not the odds.
- `football-elo-fade` and `football-elo-disagreement` compare a goal-based rating with the odds.

This rule is a new unit with no `family`.

## The sources

No paper or post read by this unit tests this rule in football. The rule is this unit's own, so its spec has no `source`. This run is unattended and uses no web search. It reads only the registry and `docs/literature/`.

- `docs/literature/time-series-momentum.md` and `docs/literature/value-momentum-everywhere.md`: momentum as under-reaction, in other markets.
- `docs/literature/football-betting-efficiency.md` and `docs/literature/favourite-longshot-bias.md`: how efficient football odds are, and the margin that the rule must beat.
- Edwards, W. (1968), "Conservatism in human information processing", and Barberis, N., Shleifer, A. and Vishny, R. (1998), "A model of investor sentiment", *Journal of Financial Economics* 49(3), 307–343: the mechanism. Neither has a page in `docs/literature/`.

## What the dependency graph says

`registry/graphs/all.json` has no edge into or out of a division's match table, as section 4 of `docs/tickers/D1.md` says: the graph reads daily series, and a match table is not one. The thesis uses no edge.

## The exact rule

- Tickers: the thirteen registered divisions, E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2, G1 and P1, from football-data.co.uk, on pre-closing odds.
- Fair probability: the mean of each outcome's inverse odds across the individual bookmakers in the file, scaled so that the three sum to 1 (the forecast of `football-heavy-defeat-rebound`).
- The market's view of a match: d = ln(p_home / p_away), from the fair probabilities.
- Market ratings: each team of a division has a rating r, at 0 when the team is first seen in the division, and each division has a home term h, at 0. After each played match with prices, in date order, the error is e = d − (h + r_home − r_away). Then r_home grows by `k`·e, r_away falls by `k`·e, and h grows by `k_home`·e. Ratings carry across seasons in a division. `k: 0.2`, `k_home: 0.01`.
- Momentum: a team's rating after its last match minus its rating after the match `lookback: 6` matches before that, in the same division. A team needs `warmup: 12` matches in the division before its rating counts, and at least `lookback` more for a momentum.
- Bet: when both teams have a momentum, and one team's momentum is at least `gap: 0.3` above the other's, bet one unit on that team to win. The draw is never bet.
- Price: the best price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`). Stake 1% of the bankroll a unit.
- Benchmark: cash.
- Parameters: `k: 0.2`, `k_home: 0.01`, `lookback: 6`, `warmup: 12`, `gap: 0.3`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0 after the best-price margin, a mean closing line value above 0, and a verdict of at least `candidate`.

Refuted: a return per unit staked at or below 0, or a `rejected` verdict. A return below that of all bets at the best price on the same prices would say that the odds overreact, not under-react, to a change in the market's view.
