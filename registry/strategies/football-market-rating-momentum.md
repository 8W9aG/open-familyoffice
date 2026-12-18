# Back the team whose market rating is rising

Draw: `draw-1218091559` (explore, sports betting, weekly).

## In brief

- **Claim:** The odds move a team's strength in steps that are too small, so a team whose market rating rose more than its opponent's over six matches is too long.
- **Rule:** Bet one unit at the best pre-match price on the team whose market rating rose at least 0.3 more than its opponent's over their last six matches, in thirteen divisions.
- **Result:** Sharpe -0.76 and -22.8% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 99.9%; rejected.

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

## The result

Rejected. Run on 2000-08-11 to 2026-05-31, 6,353 match dates, with 13,313 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -4.5% | Random bets at the same prices: -9.1%; the favourite: -5.6%; mean margin 7.5% |
| Mean closing line value | -2.2% | 38.8% of the bets with closing odds beat the closing line |
| Bankroll Sharpe ratio | -0.76 | -22.8% a year, against bills' +1.9% a year |
| Max drawdown | -99.9% | — |
| Deflated Sharpe ratio | 0.000 | Level 0.95 |
| Mean gross exposure | 2.1% | Least 1% |

The claim is refuted. The return per unit staked is below 0, at -4.5%, and the verdict is `rejected`. The bets lose less than the margin (7.5%) and less than random bets at the same prices (-9.1%). They lose about as much as backing every favourite (-5.6%). Most bets are on the stronger team, so the favourite-longshot bias explains most of that gap to random bets. It is not evidence of an edge.

The closing line says the opposite of the thesis. The mean closing line value is -2.2%, and only 38.8% of the bets beat the closing price. So between the pre-closing and the closing odds, the price on a team whose market rating had risen drifted out. If the market under-reacted, the late money would push the price further in the rule's direction. It pushed it back. That fits a small overreaction in the pre-closing price that the close corrects, as Wheatcroft's (2020) overreaction claim says, but the rule's own return cannot separate a small overreaction from none. The mean-odds forecast scores worse than the closing odds on log score (1.008 against 1.004) and Brier score, as every pre-closing forecast does.

13,313 bets at a 1% stake each lose the bankroll: compounding -4.5% a bet gives the 99.9% drawdown and the -22.8% a year. A flat stake that loses less than the margin still loses money.

## What the unit had to do without

- The market rating is a simple tracking rule on the mean pre-closing odds, with one update share `k: 0.2`. A rating fitted to all past prices at once could show the market's view with less noise. No other value was run.
- The odds are the only input. The rule does not know why a rating moved: injuries, a new coach, or a transfer window. A rise from a summer of signings and a rise from a run of results are the same to it.
- Only league matches. A team's cup and European matches move its odds but are not in the files.
- One set of parameters, chosen before the test.

## Datasets that would help

None recorded. The test's question is about the odds, and football-data has them. The closing line value answers the question with the data that is here.

## Literature

The thesis cites Barberis, Shleifer and Vishny (1998), #3512, and Edwards (1968), #3513. Both issues are new.
