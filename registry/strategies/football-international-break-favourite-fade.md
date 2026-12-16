# Bet against strong favourites in the first round after an international break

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
