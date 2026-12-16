# Bet against the draw in the three top English divisions

## Thesis

### Claim

In the Premier League, the Championship and League One (E0, E1 and E2), the bookmakers put more than its share of the margin on the draw. So in a match whose draw has a market probability from 0.2 to 0.4, one unit split over the home and the away team, each at its best pre-match price, returns more than 0 a bet.

### Mechanism

Most bettors back a team to win, and few back the draw. A bookmaker that competes for the bets on the two teams must keep their prices sharp, but it can keep a wide margin on the draw, which few bettors compare across bookmakers. If that is so, the draw holds more than its share of the margin, and the two teams hold less. Backing both teams, in proportion to 1 over their prices, is a lay of the draw at a price near fair. The bettors who lose to this rule are the few who back the draw at a price that pays the bookmaker more than it pays on the teams.

### Sources

- **The main source** is the first idea in E3's research report, `docs/tickers/E3.md`, section 8 ("The draw carries the margin"), from section 4. In E3, at Pinnacle's close from August 2012 to May 2025, draws with a margin-free probability from 0.2 to 0.4 lost 4.4% a bet over 6,976 bets, with a standard error of 1.9%. The loss was the same in both halves of the span. Home and away teams in the same band lost 2.8% and 2.3%. The report says that the bet is a lay of the draw, which the harness does not have, and that a first test needs no lay: compare the draw's loss with the two teams' loss in E0, E1 and E2. It says that the idea is refuted if, in the other English divisions over 2012 to July 2025, draws lose no more than home and away teams in the same band. The report's `data_through` is 2 May 2026. It gives no publication date.
- `football-draws-other-divisions` found that the draw lost in every division at the best individual price. That unit is the report's other source for the idea.

The spec sets `sample_end: 2026-05-02` and no `published`. E0, E1 and E2 were never in the report's sample. So the test is out of sample by league, not by date.

### Hindsight

The idea comes from a ticker report that read E3's full history, so it is a split found after a look at the data, and it counts as a trial. E3 is left out of the rule for that reason. Earlier units bet parts of these matches. `football-draws-other-divisions` and `football-winter-draw` backed the draw, and both lost. `football-mid-priced-fade` dutched the two outcomes other than a side priced from 0.4 to 0.6, which is sometimes the draw, and lost 5.0% per unit staked. `football-home-longshot-lay` backed the draw and the away team against a home long shot. No unit bet the two teams together against the draw.

### The dependency graph

`registry/graphs/all.json` and `registry/graphs/suggested-edges.json` have no edge into or out of any football division (E3's report, section 4). The graph reads daily series, and a match table is not one. So the thesis uses no edge from the graph.

### Rule

- **Divisions:** E0, E1 and E2. E3 is left out, so that the test is out of sample.
- **Market probability:** for each outcome, the mean of 1 over the pre-match odds across the individual bookmakers in football-data's files (not the Avg or Max summaries, and not the Betfair exchange), with the three means scaled to sum to 1. The source used Pinnacle's close. The mean of the bookmakers gives a sample from 2000, and Pinnacle's prices are out of date from July 2025.
- **Signal:** the draw has a market probability from `low` = 0.2 to `high` = 0.4, both ends included. That is the report's band, and it holds almost every match.
- **Bet:** one unit, 1% of the bankroll, against the draw. The unit is split over the home and the away team, each at its best pre-match price among the same bookmakers, in proportion to 1 over that price. So the bet pays the same whichever team wins.
- **No bet** on a match without a bookmaker that has all three prices, or with a draw outside the band.
- The horizon is weekly: the bets settle each match day, and most rounds are a week apart. The benchmark is cash.

### Result expected, and what refutes it

The two best team prices still hold a margin. If the draw holds more than its share, the two teams' best prices together may hold about 1% or less. So I expect a return per unit staked from about -2% to +1%. A return per unit staked of 0 or less refutes the claim that the bet earns money. The report's own test is separate: at Pinnacle's close, from August 2012 to July 2025, if draws from 0.2 to 0.4 in E0, E1 and E2 lose no more than the home and away teams in the same band, the draw does not carry the margin. A positive return that the deflated Sharpe ratio and StepM do not pass is too small to tell from noise.
