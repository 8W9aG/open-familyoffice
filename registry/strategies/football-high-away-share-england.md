## In brief

- **Claim:** The odds follow a lasting rise in an English division's away share slowly, so its away teams are then too long.
- **Rule:** Bet one unit at the best pre-match price on every away team of an E0 to E3 season when its last two seasons' away share was 2 points or more above its earlier mean.
- **Result:** Sharpe -0.47 and -32.9% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 100%; rejected.

## The claim

In the English divisions, the bookmakers price a season's away teams from the long-run home advantage, and they follow a lasting change in it slowly. So when the away share of a division's last two seasons is well above the division's earlier mean, the away teams of the next season are priced too long, and one unit on each of them earns money.

## The mechanism

A division's home advantage moves over years: crowds, travel, referees and the spread of club budgets change slowly. E3's away share rose from 26.4% before 2005 to about 31% since. A bookmaker who sets a price from a long history of home and away results gives the away team less than its new share, and the bettor who backs the away team takes the difference from the bookmaker and from home bettors. The margin is about 5% a match at the best individual price, so the error must be larger than that.

## The sources

- E3's research report, `docs/tickers/E3.md`, section 8, the third idea ("The away team's share"), with `data_through: 2026-05-02`. The report read the full history up to that day, so the idea carries hindsight. It is a trial of the `football-low-home-share-away` family, as the report says, and the spec's `source` sets `sample_end: 2026-05-02`. The span after it is the 2026/27 season up to the data's end, which is short.
- Clarke, S. R. and Norman, J. M. (1995), home ground advantage of individual clubs in English soccer. Its literature issue is #2407, which is open. This unit does not rest on its dates.
- `football-low-home-share-away`, which bet the away teams of twelve divisions for a season after one season with a home share 3 points below the earlier mean, and which the project rejected. This trial differs in three points: it reads the away share, not the home share; it reads the mean of the last two seasons, not of one, so one season of chance moves it less; and it bets in the four English divisions only, where the report saw the change.

## What the dependency graph says

E3's report, section 4: `registry/graphs/all.json` and `registry/graphs/suggested-edges.json` have no edge into or out of E3. The graph reads daily series, and a match table is not one. The same holds for E0, E1 and E2. So this thesis uses no edge, and it agrees or disagrees with none.

## The exact rule

- Divisions: E0, E1, E2 and E3.
- A division's seasons are put in the order of their first match. A season's away share is the share of its played league matches that the away team won. A season has a share only when it has at least 100 played matches (`min_matches: 100`).
- For a fixture of season S, R is the division's last two seasons before S (`recent: 2`). E is every season of the division before R that has a share.
- The rule bets when both seasons of R have a share, E has at least 5 seasons (`min_seasons: 5`), and the mean share of R is at least 2 points above the mean share of E (`min_gap: 0.02`).
- The bet is one unit, 1% of the bankroll, on the away team, at the best pre-match price among the individual bookmakers in football-data's files (not the Avg or Max summaries, and not the Betfair exchange). Home teams and draws are not bet.
- The forecast for the scoring checks is the mean of 1 over the same bookmakers' odds, scaled to sum to 1.
- The benchmark is cash. The horizon is quarterly: the signal changes once a season.

## The result expected, and what refutes it

If the claim holds, the away bets after a high away share return more than 0 a unit after the margin, over 2005 to 2026, and more than the away bets of the same divisions in the other seasons. The report's own test: refuted if, from 2012/13 to 2024/25, the away return after a high away share is no higher than after a low one. A loss a bet near the margin, about −5%, or a verdict of `rejected`, refutes the claim as a strategy.

## The test

`uv run python scripts/backtest.py football-high-away-share-england` ran the betting evaluator on E0 to E3 from 12 August 2000 to 24 May 2026, over 4,760 match dates. The verdict is **rejected**. The rule placed 25,761 bets, one unit each, and lost 2.6% a stake (`roi` −0.0263). The bankroll fell 32.9% a year, with a Sharpe ratio of −0.47 and a drawdown of 100%, against bills' +1.9% a year. Its closing-line value was −2.2%: the away price shortened after the bet only 39% of the time. The deflated Sharpe ratio is 0.000 over the family's 2 trials, and StepM does not reject a zero alpha.

**The thesis did not hold.** The signal is on in most seasons: the earlier mean reads seasons from 1993/94, when home teams won more, so the recent away share was 2 points above it in 35 of the 52 division seasons from 2012/13 to 2024/25. So the rule is close to a bet on every away team, and it loses about the margin.

**The report's own test refutes it.** At Pinnacle's close, from 2012/13 to 2024/25, away bets after a high away share (a gap of 2 points or more) returned −3.8% a bet (17,271 bets, standard error 1.3%). After a low one (a gap below 0) they returned −1.9% (552 bets, standard error 6.4%), and in between −1.1% (8,365 bets, standard error 1.8%). The away return after a high share is no higher than after a low one. A script outside the repo computed these from the local football-data store; they are not a harness trial.

**After the source.** The split is the report's `data_through`, 2 May 2026. Before it, the Sharpe ratio a period was −0.44 over 4,749 periods. After it there are 11 periods, too short to read (Sharpe −3.07).

## What the unit had to do without

- The best pre-match price among the individual bookmakers, not the Betfair exchange close that the E3 report names for a live test. The exchange prices cover only about two seasons.
- No measure of why the away share moved, such as crowds or travel. The rule reads the results only.

## Datasets that would make it better

None is recorded. The `football-match-attendance` entry of `football-low-home-share-away` covers the one dataset that would tell a lasting change in the home advantage from a chance one, and this rule's failure does not depend on it: the market already priced the higher away share.

## Literature

Clarke and Norman (1995) has its open literature issue, #2407. No new source was read, so no new literature issue was opened.
