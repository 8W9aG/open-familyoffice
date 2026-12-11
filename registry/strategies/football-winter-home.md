# Back the home team in the winter quarter

Draw `draw-1211141358`: an explore draw for a quarterly strategy in the sports betting market. Its suggestions put first the divisions P1, F2, D1, D2 and I2, the dataset football-data, and five ideas from the D1 and SP1 research reports. Earlier units already test the three D1 ideas (`football-low-home-share-away`, `football-draws-other-divisions` and `football-mid-priced-fade`). So this unit tests a new idea, on the suggested divisions and the other registered ones. This thesis was written before any test. The signal is the calendar quarter: the rule bets in December, January and February, and holds no bet in the other nine months. A betting strategy is replayed match by match, on match dates.

## The claim

The home advantage is larger in winter than in the rest of the season, and the bookmakers price about the same home advantage in each month. So in December, January and February the home team is too long. Back the home team in every league match played in those three months, one unit, at the best pre-match price among the individual bookmakers. On the thirteen registered divisions (E0 to E3, D1, D2, I1, I2, SP1, SP2, F2, G1 and P1), the return per unit staked is above 0.

## The mechanism

Winter makes an away match harder. The days are short and cold, and the pitches are heavy, frozen or worn. The home team trains on its own pitch and knows it, and the away team travels in bad weather, sometimes the day before. Fewer away fans travel in winter, so the crowd leans more to the home team. The fixture list is also full over Christmas and the New Year, with less rest between matches, and travel takes more of that rest from the away team. A bookmaker's model sets each match's price from the two teams' strengths and one home advantage, fitted on whole seasons. If that home advantage is the same in each month, the price gives the home team too little in winter and too much in the rest of the year. The ones who lose to the rule are the bettors who back the away team in winter at a price that holds the mean home advantage.

The counter-claim is strong. The bookmakers have priced football for decades, and the month of a match is in plain view, so a fixed calendar effect is the easiest one for them to find and to price. Bad weather may also cut goals more than it helps the home team, which brings more draws and helps neither side. In this registry, rules that bet on a change in the home advantage have lost: `football-low-home-share-away` got a Sharpe of −1.23 and `football-team-home-advantage` −0.71. `football-midweek-away` and `football-ghost-games-away` bet on the other side of the same idea. Each bet pays the margin, and in D1 every home team at Pinnacle's close returned −1.0% a bet from 2012 to 2025 (D1's report, section 4).

## The sources

- No paper states this rule. A web search (11 December 2026) found no study of home advantage or betting odds by month in European football. It found a Premier League study that says home advantage is not constant over time, and studies of the ghost games, in which the odds priced a change in home advantage late (Winkelmann, Deutscher and Ötting 2021, issue #1565; Fischer and Haucap 2021). It also found an NFL analysis of betting lines that shows a larger home edge early in the 2020 season. None of these is the main source, so the spec sets no `source`, and the whole sample is in sample.
- `football-midweek-away`, `football-ghost-games-away`, `football-low-home-share-away` and `football-team-home-advantage`, in this registry.

## What the dependency graph says

D1's report, section 4: `registry/graphs/all.json` has no edge into or out of D1. The graph reads daily series, and a match table is not one. The same holds for the other twelve divisions. So this thesis uses no edge, and it agrees or disagrees with none.

## The exact rule

- Tickers: E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2, G1 and P1 from football-data.co.uk, on pre-closing odds.
- Signal: the month of the match date is in `months: [12, 1, 2]`.
- Bet: one unit on the home team of each match that the signal allows. Draws and away teams are never bet, and matches in the other months are not bet.
- Price: the best price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`). Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities, scaled to sum to 1.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: home teams in December, January and February return above 0 a unit at the best price, over 2000 to 2026, with a Sharpe above that of cash.

Refuted: if the winter home bets return 0 or less a unit. They would then pay more than the margin, as home bets in the whole season do, and the month of the match would add nothing that the price misses. The thesis is also refuted if the return is above 0 in only one or two of the thirteen divisions.
