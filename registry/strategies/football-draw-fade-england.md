# Bet against the draw in the three top English divisions

## In brief

- **Claim:** In E0, E1 and E2 the draw carries more than its share of the bookmakers' margin, so a bet against it pays.
- **Rule:** When the draw is priced from 0.2 to 0.4, bet 1% against it, split over the home and away teams at their best prices.
- **Result:** Sharpe -1.76 and -34.3% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 100%; rejected.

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

## Result

### The test

`scripts/backtest.py football-draw-fade-england` replayed the rule on the three divisions' match tables, with one trial. The record (`backtests/football-draw-fade-england.json`) runs from 12 August 2000 to 24 May 2026, over 4,571 match days. Each match bet against gives two bets, one on each team, so the harness's 73,452 bets are 36,726 matches.

| Measure | Value |
| --- | --- |
| Bets | 73,452, on 36,726 matches |
| Return per unit staked | -2.87% |
| A year | -34.3%, against bills' +1.9% |
| Sharpe | -1.76 |
| Maximum drawdown | 100% |
| Deflated Sharpe ratio | 0.000, against the level 0.95 |
| Closing line value | -2.03%, with 38.9% of bets above the close |
| Mean gross exposure | 8.0% |

The verdict is **rejected**. The deflated Sharpe ratio, StepM, the excess over cash and the drawdown cap all failed. A loss of 2.9% per unit staked on about 1,400 matches a year took the whole bankroll. The bets beat the price-matched random bets (-8.2%) and the favourite of each match (-5.5%), because the two best team prices hold less margin than one random outcome. The after-the-source check had only 11 periods after 2 May 2026, too few to read.

### The splits

I made these splits from a replay of the same rule on the same matches. It gives the harness's 36,726 matches and -2.87%. "Lay price" is 1 less the sum of 1 over the two best team prices: the draw probability at which the two bets break even. "Drew" is the share of those matches that ended in a draw.

| Span | Matches | Return per unit | Lay price | Drew |
| --- | --- | --- | --- | --- |
| Aug 2000 to Jul 2012 | 17,373 | -4.92% (SE 0.44) | 23.5% | 27.4% |
| Aug 2012 to Jul 2019 | 9,851 | -0.74% (SE 0.61) | 26.5% | 27.0% |
| Aug 2019 to May 2026 | 9,502 | -1.33% (SE 0.60) | 24.7% | 25.7% |
| E0 | 8,509 | -2.47% (SE 0.64) | | 26.4% |
| E1 | 14,157 | -3.12% (SE 0.50) | | 27.3% |
| E2 | 14,060 | -2.87% (SE 0.49) | | 26.6% |

Every span and every division lost. The loss shrank as the bookmakers' margins fell, but even from 2012 the lay price stayed below the draw rate, by 0.5 to 1.0 points.

The report's own test is at Pinnacle's close, from August 2012 to 22 July 2025, with the margin scaled out in proportion. In the band from 0.2 to 0.4, in E0, E1 and E2 together, flat bets returned:

| Outcome | Bets | Return a bet |
| --- | --- | --- |
| Home team | 7,282 | -2.7% (SE 1.7) |
| Draw | 17,740 | -5.2% (SE 1.2) |
| Away team | 10,933 | -3.1% (SE 1.5) |

The draw lost the most in each division: -4.7% in E0, -4.3% in E1 and -6.4% in E2. So the report's pattern is there out of league. The draw lost about 2 points more a bet than the teams, though the gap is near one and a half standard errors.

### Did the thesis hold?

Half of it. The draw does carry more than its share of the margin in E0, E1 and E2 at Pinnacle's close, as in E3, so the report's test is not refuted. But the claim that a bet against the draw earns money is refuted: the return per unit staked was -2.87%, below 0, in every span and every division. Even with the draw loaded, the two teams' best prices together still held more margin than the draw's extra share. A lay of the draw at a price from back bets is never at a fair price, because each back bet pays its own bookmaker's margin.

### What it had to do without

- **A lay.** The idea's natural bet is a lay of the draw on an exchange, which pays one commission. The harness has no lay, and the files have Betfair exchange prices only from August 2024. The spec records the exchange prices under `wanted`.
- **Pinnacle's close.** The source read Pinnacle's closing prices. The harness bets only at pre-match prices, and this rule took the mean of all individual bookmakers to get a sample from 2000.

### Literature

The thesis cites E3's research report and `football-draws-other-divisions`. No new source was read, so this unit opens no literature issue.
