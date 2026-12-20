# The Odds API's market average against football-data's `Avg` (#3594)

`football-odds-dispersion-named-books` reads football-data's market average, `Avg`, as its consensus. A paper trade reads The Odds API, which gives each bookmaker's price but no average. So the tick now takes the mean of each outcome's decimal price over the quote's bookmakers, without exchanges (`odds_api.average`). It needs at least 3 bookmakers (`odds_api.MIN_AVERAGE`). This page checks how close that mean is to `Avg`.

## Method

`scripts/odds_average_study.py` ran on 2026-12-19. It reads football-data's `fixtures.csv`, which gives each upcoming match with `Avg` before kick-off. Then it pulls The Odds API's odds once for each of the strategy's divisions in that file, and for P1. Each pull asks for `regions=uk,eu`, at 2 credits, so the study cost 24 credits. F2 had no match in either source: Ligue 2 is in its winter break. The script matches each event to its football-data row by the division, the kick-off and the team names. It matched 110 matches in 12 divisions.

For each of three sets of bookmakers, the script compares the mean of the quote's prices with `Avg`:

- **named 4**: Pinnacle, William Hill, Ladbrokes and BetVictor, the bookmakers that football-data has too (`odds_api.BOOKS`). Before this change, a pull named only these and three exchanges.
- **requested**: the 7 bookmakers that a pull now names for 1 credit: the 4, and Betfred, Casumo and Tipico (`odds_api.AVERAGED`). Each of the three quoted at least 151 of the 153 events.
- **regions**: every UK and EU bookmaker in the reply, 34 on average, for 2 credits a pull.

*Gap* is the mean absolute difference in implied probability (1 / odds) over the three outcomes, in percentage points. *Bias* is the mean signed difference: above 0 means that the quote's mean gives the higher probabilities. *Drift* compares three bookmakers that both sources have (Paddy Power, Betfred and Sky Bet) with themselves. football-data takes its odds on the Tuesday or Friday before a match, and the pull came later. So drift is the gap that the time between the two sources makes alone. football-data's `BV` isn't used: it was 1.6 points from BetVictor's price, twice the gap of the others, so it may be another bookmaker.

## Result

| set | matches | books | gap (pp) | bias (pp) | bets with Avg | same | new |
|---|---:|---:|---:|---:|---:|---:|---:|
| named 4 | 110 | 4.0 | 0.70 | +0.19 | 1 | 0 | 0 |
| requested | 110 | 7.0 | 0.70 | +0.24 | 1 | 0 | 0 |
| regions | 110 | 34.1 | 0.60 | +0.21 | 1 | 0 | 0 |
| drift | 330 |  | 0.73 | -0.06 | | | |

The lines per division are in `odds-api-market-average.jsonl`.

## What it shows

- **Each mean is as close to `Avg` as the timing lets it be.** The gap of each set (0.60 to 0.70 points) is no larger than one bookmaker's drift against itself (0.73). So most of the gap is the time between the two snapshots, not the choice of bookmakers.
- **More bookmakers help a little.** All 34 bookmakers are 0.10 points closer than 4 or 7, at twice the credits. The 7 that a pull now names give no gain over the 4 on this sample. But they keep an average when one or two of the 4 don't quote a match. Ladbrokes didn't quote 32 of the 153 events, and BetVictor didn't quote 23.
- **The quote's mean is a little shorter than `Avg`.** Its implied probabilities are about 0.2 points higher. The rule's bound is 1 / (p − 0.05), so this makes a bet a little less likely. That is small next to the margin of 5 points.
- **The bets say little.** With `Avg`, the rule made one bet in 110 matches. No quote mean made it. That bet was RB Leipzig against Dortmund. Dortmund's price rose from 3.13 (`Avg`) to about 3.8 at every bookmaker by the time of the pull. So `Avg` was stale, and the named prices were fresh. A quote has one time for both, and such a bet can't occur.

## Limits

One weekend, 110 matches, and one pull. A study on stored quotes needs the tick to pull (#3596), and football-data's `Avg` for the same matches. It would set the gap at the time of the decision, 48 hours before kick-off, and not at a later pull.
