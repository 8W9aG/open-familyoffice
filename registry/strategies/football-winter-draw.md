# Back the draw in the winter quarter

Draw `draw-1212102715`: a revise draw for a quarterly strategy in the sports betting market, on `football-winter-home`. That unit bet the home team in every match in December, January and February, and it was rejected. Its home bets lost −3.30% a unit in winter and −3.29% in the other nine months, so the month added nothing to the home price. Its write-up named the counter-claim: bad weather may cut goals more than it helps the home team, which brings more draws. This revision tests that counter-claim. It is a new trial in the family of `football-winter-home`. This thesis was written before any test. The signal is the calendar quarter, as before: the rule bets in December, January and February, and holds no bet in the other nine months. A betting strategy is replayed match by match, on match dates.

## The claim

In winter, fewer goals are scored, so more matches end in a draw, and the bookmakers price about the same draw rate in each month. So in December, January and February the draw is too long. Back the draw in every league match played in those three months, one unit, at the best pre-match price among the individual bookmakers. On the thirteen registered divisions (E0 to E3, D1, D2, I1, I2, SP1, SP2, F2, G1 and P1), the return per unit staked is above 0.

## The mechanism

Cold, rain, wind and heavy, frozen or worn pitches make the ball slower and passes less accurate. Teams then make fewer chances, and fewer goals are scored. A match with fewer goals ends in a draw more often: with a mean of two goals a match, the chance of 0–0 or 1–1 is larger than with a mean of three. A full fixture list over Christmas and the New Year also tires the players of both teams, which can cut the pace of a match. A bookmaker's model sets each match's price from the two teams' strengths and a goal rate, fitted on whole seasons. If that goal rate is the same in each month, the price gives the draw too little in winter. The ones who lose to the rule are the bettors who back a win in winter at a price that holds the mean goal rate.

The counter-claim is strong. The month of a match is in plain view, and `football-winter-home` found that the home price holds the month, so the draw price may hold it too. The draw is also the outcome with the largest margin at most books, and every draw rule in this registry was rejected: `football-draws-other-divisions` (every draw outside D1) got a Sharpe of −1.80, `football-close-match-draws` −0.05 and `football-low-scoring-draws` −0.20. A winter draw must beat that margin.

## The sources

- No paper states this rule, and this unattended run did not search the web. The spec sets no `source`, so the whole sample is in sample.
- `football-winter-home`, whose write-up names the counter-claim, and the draw rules `football-draws-other-divisions`, `football-close-match-draws` and `football-low-scoring-draws`, in this registry.
- Angelini and De Angelis (`docs/literature/football-betting-efficiency.md`) drop the draw from their test of European football odds, because its odds showed no predictive content. That page says nothing about the months.

## What the dependency graph says

`registry/graphs/all.json` has no edge into or out of any of the thirteen divisions. The graph reads daily series, and a match table is not one (D1's report, section 4). So this thesis uses no edge, and it agrees or disagrees with none.

## The exact rule

- Tickers: E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2, G1 and P1 from football-data.co.uk, on pre-closing odds.
- Signal: the month of the match date is one of the `span: 3` months from `first_month: 12`, that is, December, January or February.
- Bet: one unit on the draw of each match that the signal allows. Home and away wins are never bet, and matches in the other months are not bet.
- Price: the best draw price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`). Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities, scaled to sum to 1.
- Benchmark: cash.
- Family: `football-winter-home`. This is its second trial.

## The result expected, and what refutes it

Expected: draws in December, January and February return above 0 a unit at the best price, over 2000 to 2026, with a Sharpe above that of cash.

Refuted: if the winter draw bets return 0 or less a unit. The thesis is also refuted if winter draws do not return more a unit than draws in the other nine months, at the same prices: then the month adds nothing that the price misses, even if the draw is long in every month. It is also refuted if the return is above 0 in only one or two of the thirteen divisions.
