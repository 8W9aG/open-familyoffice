# Bet against strong favourites in the first round after an international break

## In brief

- **Claim:** After an international break, a strong favourite in a top division wins less often than its price says.
- **Rule:** In the first round after a break, bet 1% against a team priced at 0.6 or more, split over the draw and the other team.
- **Result:** Sharpe -0.67 and -5.7% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 81%; rejected.

## Thesis

### Claim

In six top divisions (E0, D1, I1, SP1, G1 and P1), a team that the bookmakers give a market probability of 0.6 or more wins less often than that in the first round after an international break. So one unit against it, split over the draw and the other team at their best prices, returns more than 0 a bet.

### Mechanism

About once a month from September to November and in March, the national teams play, and the club divisions stop for about two weeks. A strong favourite is most often a big club, and a big club sends most of its first team to the national teams. Its players play one or two matches, some of them travel across continents, and some of them come back on the Thursday before a Saturday match. A smaller club keeps most of its squad, which trains together for the two weeks. If the bookmakers price a strong favourite after a break as they price it in other rounds, the favourite is too short in that round, and the draw and the other team are too long. The bettors who lose to the rule are those who back the favourite at a price that does not count the break.

### Sources

The rule is this unit's own. This unattended run read no external page, and no page in `docs/literature/` studies international breaks. So the thesis has no source with a sample end or a publication date, and the spec sets no `source`.

Earlier units bear on parts of it:

- `football-rest-advantage` and `football-rest-match-load` bet the team with more rest between league matches. Both left out gaps of more than 14 days, which hold the international breaks.
- `football-winter-break-form` bet form after the winter break, not after an international break.
- `football-strong-favourites-other-divisions` and `football-big-club-favourites` backed favourites above 0.6 in every round, and both were rejected near a return of 0. So in an average round these favourites are priced about right. This rule asks whether one kind of round differs.
- `football-mid-priced-fade` and `football-draw-fade-england` showed that a bet against one outcome, split over the other two at their best prices, pays two margins. That cost applies here too.

### The dependency graph

`registry/graphs/all.json` and `registry/graphs/suggested-edges.json` have no edge into or out of any football division (E3's report, section 4; D1's report, section 4). The graph reads daily series, and a match table is not one. So the thesis uses no edge from the graph.

### Rule

- **Divisions:** E0, D1, I1, SP1, G1 and P1, the six registered top divisions. Their big clubs send the most players to the national teams. Second divisions do not always stop for the breaks.
- **Break:** the matches of a division and season read before a fixture give the division's last match date. A fixture is after a break when its date is at least `min_gap_days` = 12 days after that last date, and its month is not December, January or February. The months leave out the winter breaks, when the national teams do not play. A season's first round has no last date, so it is never after a break.
- **First round:** a fixture is in the first round after a break when its date is at most `round_days` = 3 days after the break's end, the first date of play after the gap. This holds a round played from Friday to Monday.
- **Market probability:** for each outcome, the mean of 1 over the pre-match odds across the individual bookmakers in football-data's files (not the Avg or Max summaries, and not the Betfair exchange), with the three means scaled to sum to 1.
- **Signal:** in a first-round fixture, the home or the away team has a market probability of at least `min_prob` = 0.6.
- **Bet:** one unit, 1% of the bankroll, against that favourite. The unit is split over the draw and the other team, each at its best pre-match price among the same bookmakers, in proportion to 1 over that price. So the bet pays the same whether the match is drawn or the other team wins.
- **No bet** on a match without a bookmaker that has all three prices, in other rounds, or without a favourite at 0.6 or more.
- The horizon is monthly: the breaks come about once a month in the autumn and in March. The benchmark is cash.

### Result expected, and what refutes it

The two best prices on the draw and the other team still hold a margin of about 1% to 3%. A favourite at 0.6 to 0.8 must win about 2 to 3 points less often than its price says for the bet to break even. I expect few bets, about 5 a round in six divisions, so about 100 a year. I expect a return per unit staked from about -4% to +2%. A return per unit staked of 0 or less refutes the claim that the bet earns money. The same favourites in the other rounds give a control: if the favourites after a break do not win less often than the favourites in other rounds, by more than one standard error, the break has no effect that the price misses. A positive return that the deflated Sharpe ratio and StepM do not pass is too small to tell from noise.

## Result

### The test

`scripts/backtest.py football-international-break-favourite-fade` replayed the rule on the six divisions' match tables, with one trial. The record (`backtests/football-international-break-favourite-fade.json`) runs from 11 August 2000 to 24 May 2026, over 4,704 match days. Each match bet against gives two bets, one on the draw and one on the other team, so the harness's 2,164 bets are 1,082 matches, about 42 a year.

| Measure | Value |
| --- | --- |
| Bets | 2,164, on 1,082 matches |
| Return per unit staked | -17.1% |
| A year | -5.7%, against bills' +1.9% |
| Sharpe | -0.67 |
| Maximum drawdown | 81% |
| Deflated Sharpe ratio | 0.000, against the level 0.95 |
| Closing line value | -4.4%, with 33.4% of bets above the close |
| Price-matched random bets | -16.4% |

The verdict is **rejected**. The deflated Sharpe ratio, StepM, the excess over cash, the drawdown cap, the closing line value and the betting benchmarks all failed. The spec has no `source`, so the record has no after-the-source check.

### The splits

I made these splits from a replay of the same rule on the same matches. It gives the harness's 1,082 matches and -17.11%. The control is every other match of the six divisions with a favourite at 0.6 or more, with the same bet against it. "Priced" is the favourite's mean market probability. "Lay price" is 1 less the sum of 1 over the two best prices bet: the favourite's win rate at which the bet breaks even.

| Span | Rounds | Matches | Return per unit | Favourite won | Priced | Lay price |
| --- | --- | --- | --- | --- | --- | --- |
| Aug 2000 to May 2026 | after a break | 1,082 | -17.1% (SE 4.8) | 75.8% | 69.9% | 70.5% |
| Aug 2000 to May 2026 | other rounds | 11,266 | -13.8% (SE 1.5) | 74.1% | 70.1% | 70.6% |
| Aug 2000 to Jul 2012 | after a break | 315 | -25.3% (SE 8.1) | 76.8% | 68.7% | 68.9% |
| Aug 2012 to Jul 2019 | after a break | 401 | -6.2% (SE 8.7) | 73.8% | 70.9% | 72.0% |
| Aug 2019 to May 2026 | after a break | 366 | -22.0% (SE 8.0) | 77.0% | 69.9% | 70.1% |

| Division | Matches after a break | Return per unit | Other rounds |
| --- | --- | --- | --- |
| E0 | 216 | -29.4% (SE 9.4) | -7.3% (SE 3.2) |
| D1 | 173 | -7.4% (SE 12.6) | -4.0% (SE 4.1) |
| I1 | 188 | +1.8% (SE 11.4) | -14.0% (SE 3.2) |
| SP1 | 178 | -4.1% (SE 14.2) | -13.0% (SE 3.5) |
| G1 | 186 | -29.6% (SE 10.5) | -26.5% (SE 4.0) |
| P1 | 141 | -35.2% (SE 13.4) | -22.2% (SE 3.5) |

The first rounds after a break fell mostly in September, October, November and April (a break in late March ends in April). A few fell in May, June and August, from gaps of 12 days or more that were not international breaks, such as the restart after the Covid stop in 2020.

### Did the thesis hold?

No. After a break, the favourites won 75.8% of their matches, 5.9 points more than their price of 69.9%, not less. In the other rounds they won 74.1%, 4.0 points over their price. So the favourites after a break did slightly better than in other rounds, by 1.7 points, about one standard error (1.3 points). The claim that the price misses a loss of form after a break is refuted, and the bet against the favourite lost 17.1% per unit staked, below 0, in two of three spans and in five of six divisions. Only I1 was above 0 after a break, at +1.8% with a standard error of 11.4%, which is noise.

The control shows why the bet lost so much. In these six divisions, a favourite at 0.6 or more beats its price by about 4 points in every kind of round. That is the favourite-longshot bias that `football-strong-favourites-other-divisions` and the calibration units measured. A bet against the favourite backs the long shots and the draw, which carry that bias and two margins.

### What it had to do without

- **The national teams' calendar.** The rule finds a break from a gap of 12 days in a division's fixture list. A list of the FIFA match windows, and of each club's players called up, would find the breaks exactly and would bet only against the clubs that sent the most players.
- **A lay.** The natural bet is a lay of the favourite on an exchange, which pays one commission. The harness has no lay, so the rule backs the two other outcomes, which pays two margins.

### Literature

The rule is this unit's own, and no source was read. So this unit opens no literature issue.
