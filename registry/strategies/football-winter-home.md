# Back the home team in the winter quarter

Draw `draw-1211141358`: an explore draw for a quarterly strategy in the sports betting market. Its suggestions put first the divisions P1, F2, D1, D2 and I2, the dataset football-data, and five ideas from the D1 and SP1 research reports. Earlier units already test the three D1 ideas (`football-low-home-share-away`, `football-draws-other-divisions` and `football-mid-priced-fade`). So this unit tests a new idea, on the suggested divisions and the other registered ones. This thesis was written before any test. The signal is the calendar quarter: the rule bets in December, January and February, and holds no bet in the other nine months. A betting strategy is replayed match by match, on match dates.

## In brief

- **Claim:** The home advantage is larger in winter than the odds price, so home teams are too long in December, January and February.
- **Rule:** Bet one unit at the best pre-match price on the home team of every match in December, January and February, in thirteen divisions.
- **Result:** Sharpe -1.06 and -47.1% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 100%; rejected.

## The claim

The home advantage is larger in winter than in the rest of the season, and the bookmakers price about the same home advantage in each month. So in December, January and February the home team is too long. Back the home team in every league match played in those three months, one unit, at the best pre-match price among the individual bookmakers. On the thirteen registered divisions (E0 to E3, D1, D2, I1, I2, SP1, SP2, F2, G1 and P1), the return per unit staked is above 0.

## The mechanism

Winter makes an away match harder. The days are short and cold, and the pitches are heavy, frozen or worn. The home team trains on its own pitch and knows it, and the away team travels in bad weather, sometimes the day before. Fewer away fans travel in winter, so the crowd leans more to the home team. The fixture list is also full over Christmas and the New Year, with less rest between matches, and travel takes more of that rest from the away team. A bookmaker's model sets each match's price from the two teams' strengths and one home advantage, fitted on whole seasons. If that home advantage is the same in each month, the price gives the home team too little in winter and too much in the rest of the year. The ones who lose to the rule are the bettors who back the away team in winter at a price that holds the mean home advantage.

The counter-claim is strong. The bookmakers have priced football for decades, and the month of a match is in plain view, so a fixed calendar effect is the easiest one for them to find and to price. Bad weather may also cut goals more than it helps the home team, which brings more draws and helps neither side. In this registry, rules that bet on a change in the home advantage have lost: `football-low-home-share-away` got a Sharpe of −1.23 and `football-team-home-advantage` −0.71. `football-midweek-away` and `football-ghost-games-away` bet on the other side of the same idea. Each bet pays the margin, and in D1 every home team at Pinnacle's close returned −1.0% a bet from 2012 to 2025 (D1's report, section 4).

## The sources

- No paper states this rule. A web search (11 December 2026) found no study of home advantage or betting odds by month in European football. It found a Premier League study that says home advantage is not constant over time, and studies of the ghost games, in which the odds priced a change in home advantage late (Winkelmann, Deutscher and Ötting 2021, issue #1565; Fischer and Haucap 2021, issue #1476). It also found an NFL analysis of betting lines that shows a larger home edge early in the 2020 season. None of these is the main source, so the spec sets no `source`, and the whole sample is in sample.
- `football-midweek-away`, `football-ghost-games-away`, `football-low-home-share-away` and `football-team-home-advantage`, in this registry.

## What the dependency graph says

D1's report, section 4: `registry/graphs/all.json` has no edge into or out of D1. The graph reads daily series, and a match table is not one. The same holds for the other twelve divisions. So this thesis uses no edge, and it agrees or disagrees with none.

## The exact rule

- Tickers: E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2, G1 and P1 from football-data.co.uk, on pre-closing odds.
- Signal: the month of the match date is one of the `span: 3` months from `first_month: 12`, that is, December, January or February.
- Bet: one unit on the home team of each match that the signal allows. Draws and away teams are never bet, and matches in the other months are not bet.
- Price: the best price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`). Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities, scaled to sum to 1.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: home teams in December, January and February return above 0 a unit at the best price, over 2000 to 2026, with a Sharpe above that of cash.

Refuted: if the winter home bets return 0 or less a unit. They would then pay more than the margin, as home bets in the whole season do, and the month of the match would add nothing that the price misses. The thesis is also refuted if the return is above 0 in only one or two of the thirteen divisions.

## The test

`uv run python scripts/backtest.py football-winter-home`, run with the parameters above. The record is `backtests/football-winter-home.json`.

- **Verdict:** rejected. From August 2000 to May 2026 (6,353 match dates), the bankroll returned −47.1% a year with a Sharpe of −1.06, and it lost all of it (drawdown 100%). Bills returned +1.9% a year.
- **Bets:** 41,243 home bets, on 31% of the match dates.
- **Return per unit staked:** −3.30%. A price-matched random bet returned −9.09% (p = 0.001), and a bet on the favourite −5.56%. The mean margin paid was 7.52%. So the home team lost less than a random bet at the same prices, as the favourite–longshot bias leads one to expect, but it lost much more than 0.
- **Closing line value:** −2.20%, and 37.3% of bets beat the close. The home price lengthened before kick-off more often than it shortened, so the market did not move toward the rule's view.
- **Scores:** the mean-odds forecast's log score (1.0084) and Brier score (0.6037) are worse than the close's (1.0042 and 0.6011). The forecast is the market's, not the rule's, so this only says the pre-closing odds are less accurate than the closing odds.
- **After the source:** the spec has no `source`, so there is no such check, and the whole sample is in sample.

A check outside the harness, with the module's own prices and the same matches from August 2000, puts the winter months next to the other nine. It is a description, not a second rule, and it is not in the ledger:

| Months | Home bets | Return a unit |
| --- | ---: | ---: |
| December, January and February | 41,243 | −3.30% |
| The other nine months | 91,853 | −3.29% |

Each winter month lost from −2.6% (February) to −3.8% (December), inside the range of the other months, from −1.2% (July) to −6.1% (August). By division, winter home bets returned above 0 in only two of the thirteen: SP1 (+1.0% over 3,069 bets) and D1 (+0.2% over 2,228). I1 lost most, −9.3%.

The thesis did not hold. Each of its refutation tests failed: the winter home bets returned less than 0 a unit, and only two divisions returned above 0. Home teams in winter lost the same share of their stake as home teams in the rest of the year, so the odds give the home team as much in winter as the results do. The month of a match is in plain view, and the price holds it.

## What the unit had to do without

- **The weather.** The rule uses the month as a proxy for cold, rain and heavy pitches. A mild December and a frozen one are bet the same. Football-data's files hold no weather.
- **Pinnacle's close for all years.** The best individual price pays a margin of about 7.5% a bet here. A smaller edge at a sharper book cannot be seen.
- **The fixture list.** The claim names a full fixture list over Christmas, but the rule does not read each team's rest. `football-rest-advantage` tests rest on its own.

## Datasets that would make it better

Recorded under `wanted` in the YAML:

- `match-weather`: the temperature, rain and snow at each ground on each match day, so the rule bets the home team only in bad weather, not in every winter match.

## Literature

The thesis cites Winkelmann, Deutscher and Ötting (2021) and Fischer and Haucap (2021), whose literature issues #1565 and #1476 are open. No new literature issue was opened: the search found no study of home advantage by month in European football to review.
