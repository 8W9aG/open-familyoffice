# Fade the mid-priced side in the divisions other than the Bundesliga

## In brief

- **Claim:** Outside the Bundesliga, an outcome that the bookmakers price from 0.4 to 0.6 wins less often than its price says.
- **Rule:** When exactly one outcome is priced from 0.4 to 0.6, bet 1% against it, split over the other two outcomes at their best prices.
- **Result:** Sharpe -2.87 and -80.8% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 100%; rejected.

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

## Result

### The test

`scripts/backtest.py football-mid-priced-fade` replayed the rule on the twelve divisions' match tables, with one trial. The record (`backtests/football-mid-priced-fade.json`) runs from 11 August 2000 to 31 May 2026. Each faded match gives two bets, one on each of the other outcomes, so the harness's 155,430 bets are 77,715 matches.

| Measure | Value |
| --- | --- |
| Bets | 155,430, on 77,715 matches |
| Return per unit staked | -5.04% |
| A year | -80.8%, against bills' +1.9% |
| Sharpe | -2.87 |
| Maximum drawdown | 100% |
| Deflated Sharpe ratio | 0.000, against the level 0.95 |
| Closing line value | -2.61%, with 33.2% of bets above the close |
| Mean gross exposure | 12.3% |

The verdict is **rejected**. The deflated Sharpe ratio, StepM and the excess over cash all failed. A loss of 5% per unit staked on about 3,000 matches a year took the whole bankroll. The bets beat the price-matched random bets (-10.0%), but they lost about as much as the favourite of each match (-5.5%). The after-the-source check had only 9 periods after 16 May 2026, too few to read.

### The splits

I made these splits from a replay of the same rule on the same matches; it gives the harness's 77,715 matches and -5.04%. "Won" is the share of faded matches that the mid-priced side won. "Priced" is the mean market probability of that side, with the margin scaled out. The difference is "Won" less "Priced", with its standard error.

| Matches | Count | Return per unit staked | Standard error | Won | Priced | Difference |
| --- | --- | --- | --- | --- | --- | --- |
| All | 77,715 | -5.04% | 0.34% | 49.2% | 47.9% | +1.3 (0.2) |
| 2000 to June 2012 | 36,285 | -7.35% | 0.49% | 49.5% | 48.0% | +1.5 (0.3) |
| July 2012 to June 2019 | 21,110 | -2.23% | 0.67% | 48.9% | 47.8% | +1.1 (0.3) |
| July 2019 to May 2026 | 20,320 | -3.83% | 0.67% | 49.0% | 48.0% | +1.0 (0.3) |
| Home team faded | 63,288 | -4.89% | 0.38% | 49.3% | 48.2% | +1.1 (0.2) |
| Away team faded | 14,259 | -5.55% | 0.78% | 48.8% | 46.9% | +1.9 (0.4) |
| Draw faded | 168 | -16.18% | 6.96% | 53.0% | 47.7% | +5.2 (3.8) |

Every division lost: from -2.85% a unit in E3 to -7.51% in P1. In eleven of the twelve divisions the mid-priced side won more often than its price said; only E3 was level (+0.1 points).

### Did the thesis hold?

No. The claim was that the mid-priced side wins less often than its price says. In these twelve divisions it won 1.3 points more often, about six standard errors from zero, in each of the three spans and in eleven divisions. So the D1 result, a shortfall of 2 points at Pinnacle's close, does not carry to the other divisions. The test it fails is the report's own: the shortfall is not there.

Part of the excess is the method. The mean of the bookmakers' prices, with the margin scaled in proportion, gives a favourite too low a probability, because the bookmakers put more of their margin on the longshot. Most mid-priced sides are favourites, often the home team. So the scaled probability says less than the side's true chance. The source scaled Pinnacle's close, which has a smaller margin, and that bias is smaller there. But the sign of the result does not depend on it. The two other outcomes paid two margins and still had a true chance below what their prices needed.

### What it had to do without

- **Pinnacle's close.** The source read Pinnacle's closing prices from 2012. The harness bets only at pre-match prices, and this rule took the mean of all individual bookmakers to get a sample from 2000. The span from July 2012, when Pinnacle is in the files, lost -2.23% and -3.83%, and the mid side still won more often than priced in both.
- **A lay.** Fading one outcome with two back bets pays two margins. A lay of the mid-priced side on an exchange pays one commission. The harness has no lay, and the files have exchange prices only from 2024 (SP1's report).

### Literature

The thesis cites D1's research report and Walsh and Joshi (2024), which `docs/literature/calibration-sports-betting.md` reviews. No new source was read, so this unit opens no literature issue.
