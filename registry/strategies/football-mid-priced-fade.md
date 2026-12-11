# Fade the mid-priced side in the divisions other than the Bundesliga

## Thesis

### Claim

In the twelve registered divisions other than the Bundesliga (D1), an outcome that the market gives a probability from 0.4 to 0.6 wins less often than that probability says. So a bet against it, one unit split over the other two outcomes at their best prices, returns more than 0 a bet.

### Mechanism

A mid-priced side is often a home team that is a small favourite, or a big club away at a weaker team. Casual bettors back the side that they expect to win, and in a close match that is the mid-priced side, not the draw or the small underdog. If the bookmakers shade the price of the side that most money backs, the mid-priced side carries more than its share of the margin, and its price says more than its true chance. The bettors who lose to this rule are those who back the side that looks likely to win in a close match.

### Sources

- **The main source** is the third idea in D1's research report, `docs/tickers/D1.md`, section 8, from section 4's calibration at Pinnacle's close. In D1, from August 2012 to May 2025, outcomes priced from 0.4 to 0.6 with the margin scaled out won 46.5% against 48.5% priced, and lost 6.7% a bet. The other bands were close to calibrated. The report's `data_through` is 16 May 2026. The report says that the idea is a description of the history, not an edge. It notes that fading the mid-priced side means backing the other two outcomes, which pays two margins, and it says that the idea is refuted if the shortfall is not there in the other divisions over the same years.
- Walsh and Joshi (2024), reviewed in `docs/literature/calibration-sports-betting.md`, argue that a model for betting should be chosen by calibration, not accuracy. The report cites it for the calibration bands.

The report gives a `data_through`, not a publication date, so the spec sets `sample_end: 2026-05-16` and no `published`. The other divisions were never in the report's sample. So the test is out of sample by league, not by date.

### Hindsight

Earlier units bet parts of these matches. `football-close-match-draws` backed the draw when the home and away probabilities were within 0.10 of each other, and `football-draws-other-divisions` backed every draw in these eleven divisions. Those bets overlap with half of this rule's bets, the draw. Neither unit bet the two outcomes together, and neither chose matches by the band from 0.4 to 0.6. `football-strong-favourites-other-divisions` found that strong favourites (over 0.6) in these divisions won 71.5% against 69.3% priced at Pinnacle; that says nothing on the band from 0.4 to 0.6.

### The dependency graph

`registry/graphs/all.json` has no edge into or out of any football division (D1's report, section 4). The graph reads daily series, and a match table is not one. So the thesis uses no edge from the graph.

### Rule

- **Divisions:** E0, E1, E2, E3, D2, I1, I2, SP1, SP2, F2, G1 and P1. D1 is left out, so that the test is out of sample.
- **Market probability:** for each outcome, the mean of 1 over the pre-match odds across the individual bookmakers in football-data's files (not the Avg or Max summaries, and not the Betfair exchange), with the three means scaled to sum to 1. The source used Pinnacle's close; the mean of the bookmakers gives a sample from 2000, and Pinnacle's prices are out of date from July 2025.
- **Signal:** exactly one outcome has a market probability from `low` = 0.4 to `high` = 0.6, both ends included.
- **Bet:** one unit, 1% of the bankroll, against that outcome. The unit is split over the other two outcomes, each at its best pre-match price among the same bookmakers, in proportion to 1 over that price. So the bet pays the same whichever of the two comes.
- **No bet** on a match without a bookmaker that has all three prices, or with no outcome or two outcomes in the band.
- The benchmark is cash.

### Result expected, and what refutes it

The two best prices of the other outcomes still hold a margin, about 1% to 3% of the stake. A shortfall of 2 points, as in D1, would give about +2% before that margin. So I expect a return per unit staked near 0, from about -2% to +1%. A return per unit staked of 0 or less refutes the claim that the bet earns money. The report's own test is the shortfall: if the mid-priced outcomes in these divisions win as often as their market probability says, within one standard error, the bias is not there. A positive return that the deflated Sharpe ratio and StepM do not pass is too small to tell from noise.
