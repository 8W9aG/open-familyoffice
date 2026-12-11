# Back the away team for a season after a division's home share was low

Draw `draw-1211013501`: an explore draw for a quarterly strategy in the sports betting market. Its suggestions put first the divisions F2, D2, I2, SP2 and D1, the dataset football-data, and three ideas from D1's research report. This unit builds the first of those ideas. This thesis was written before any test. The signal changes once a season, at the first match of a division's new season, and it holds for the whole season. A betting strategy is replayed match by match, on match dates.

## In brief

- **Claim:** A division's home advantage moves from season to season and the odds follow it late, so after a season with a low home share its away teams are too long.
- **Rule:** Bet one unit at the best pre-match price on every away team of a division's season when its last season's home share was 3 points or more below its earlier mean.
- **Result:** Sharpe -1.23 and -65.1% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 100%; rejected.

## The claim

The home advantage in a division moves from season to season, and the bookmakers price that movement slowly. So when a division's home teams won clearly fewer matches in the last completed season than in the division's history, its away teams are too long in the next season. When a division's home-win share in its last completed season is at least 3 points below the mean home-win share of all its earlier seasons, back the away team in every match of the division's next season, one unit, at the best pre-match price among the individual bookmakers. On the twelve registered divisions (E0 to E3, D1, D2, I1, I2, SP1, SP2, F2 and G1), the return per unit staked is above 0.

## The mechanism

The bookmakers set a match's price from the two teams' strengths and a home advantage. If they take the home advantage from a long history, or move it only a little from one season to the next, a lasting change in it reaches the price late. Winkelmann, Deutscher and Ötting (2021) find this in the ghost games: the bookmakers priced the lost home advantage slowly. D1's report shows the home share is not fixed even with full crowds: 46.1% over 33 seasons, 39.9% in the ghost games, then 38.6% in 2024/25. Causes that can last for a season are referees' habits, video review, schedules, travel and the style of play in a division. When the home advantage is low and the price keeps a larger one, the home team is too short and the away team too long. The ones who lose to the rule are the bettors who back the home team at a price that still holds the old home advantage.

The counter-claim is strong. A home share in one season is noisy: with about 300 matches, its standard error is near 3 points, so a fall of 3 points is often chance, and chance reverts in the next season. The home share fell across Europe over decades, and the bookmakers have seen that trend for as long. In this registry, `football-ghost-games-away` got a Sharpe of +0.17 in the one span where the change was largest and known in advance, and `football-team-home-advantage`, which backs teams with a large home advantage of their own, got −0.71. The margin is paid on every bet, and away teams lose more than the margin at Pinnacle's close in D1 (−4.5% a bet from 2012 to 2025).

## The sources

- D1's research report, `docs/tickers/D1.md`, section 8, the first idea ("The ghost-game home share, out of sample"), with `data_through: 2026-05-16`. The report read the full history up to that day, so the idea carries hindsight: it is counted as a trial, and the spec's `source` sets `sample_end: 2026-05-16`. The span after it is the 2026/27 season up to the data's end, which is short.
- Winkelmann, D., Deutscher, C. and Ötting, M. (2021). Bookmakers mispriced the lost home advantage of the ghost games. Its literature issue is #1565. This unit does not rest on its dates, because the rule here is not the ghost-game window.
- `football-ghost-games-away` and `football-team-home-advantage`, in this registry.

## What the dependency graph says

D1's report, section 4: `registry/graphs/all.json` has no edge into or out of D1. The graph reads daily series, and a match table is not one. The same holds for the other eleven divisions. So this thesis uses no edge, and it agrees or disagrees with none.

## The exact rule

- Tickers: E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2 and G1 from football-data.co.uk, on pre-closing odds.
- Seasons: a division's seasons are put in the order of their first match. A season is complete when a later season of the division has a match before the fixture's date.
- Home share: in a complete season of a division, the share of its played league matches that the home team won. A season with fewer than `min_matches: 100` played matches has no home share.
- Signal: for a fixture of a division's season S, take the division's last complete season before S (P), and the home shares of all its complete seasons before P. When P and at least `min_seasons: 5` of those earlier seasons have a home share, and P's home share is at least `min_gap: 0.03` below the mean of the earlier home shares, the rule bets in S. A division with no earlier seasons in the data, or too few, is not bet.
- Bet: one unit on the away team of each match of season S that the signal allows. Home teams and draws are never bet.
- Price: the best price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`). Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities, scaled to sum to 1.
- Benchmark: cash.
- Parameters: `min_matches: 100`, `min_seasons: 5`, `min_gap: 0.03`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.
- The ghost-game season 2020/21 is not removed. It makes 2021/22 a season with a signal in many divisions, in which the crowds came back. That season is a fair part of the test: a rule that cannot tell a lasting change from a passing one should pay for it.

## The result expected, and what refutes it

Expected: a return per unit staked near 0, from −3% to +2%, with many seasons bet. The margin of the best price is near 2% to 3%, so the rule must find an error larger than that.

Refuted if the return per unit staked over all bets is not above 0, or if its closing line value is not above 0: a rule that is right about the home advantage should see the away price shorten before kick-off. A positive return with a negative closing line value would be luck, not a price that is late.

## The test

`uv run python scripts/backtest.py football-low-home-share-away`, run once with the parameters above. The record is `backtests/football-low-home-share-away.json`.

- **Verdict:** rejected. From August 2000 to May 2026 (6,312 match dates), the bankroll returned −65.1% a year with a Sharpe of −1.23, and it lost all of it (drawdown 100%). Bills returned +1.9% a year.
- **Bets:** 38,892 away bets. The signal held in many division-seasons, because the home share fell across Europe for decades, and a falling share is often below the mean of the earlier seasons.
- **Return per unit staked:** −5.55%. A price-matched random bet returned −8.89% (p = 0.001), and a bet on the favourite −5.69%. So the rule lost less than a random bet at the same prices, but it lost much more than 0, and the mean margin it paid was 7.49%.
- **Closing line value:** −2.83% over 28,658 bets with a closing price, and 37.7% of bets beat the close. The away price lengthened before kick-off more often than it shortened. So the market did not move toward the rule's view.
- **Scores:** the mean-odds forecast's log score (1.0136) and Brier score (0.6073) are worse than the close's (1.0095 and 0.6047). The forecast is the market's, not the rule's, so this only says the pre-closing odds are less accurate than the closing odds.
- **After the source:** only 9 match dates follow D1's report (16 May 2026), too few to judge. The store ends on 31 May 2026, so the 2026/27 season that the report named as the out-of-sample test is not in it yet.

The thesis did not hold. Both of its refutation tests failed: the return per unit staked is not above 0, and the closing line value is not above 0. A low home share in one season did not make the next season's away teams too long by more than the margin. The expected range (−3% to +2% a unit) was too kind: the result is −5.55%.

## What the unit had to do without

- **The new season.** The idea in D1's report asked for 2026/27, the season after 2024/25's low home share in D1. The store has no match of it yet (#2612). Until it does, the after-the-source check cannot judge the rule.
- **A cause.** The rule reads only the home share, which is noisy in a season of about 300 matches. It cannot tell a fall with a lasting cause (crowds, referees, video review) from chance.
- **Pinnacle's close for all years.** The best individual price pays a margin of about 7.5% a bet here. The rule is judged on that price, so a smaller edge at a sharper book cannot be seen.

## Datasets that would make it better

Recorded under `wanted` in the YAML:

- `football-match-attendance`: each match's crowd, so the rule backs away teams only when a season's low home share came with low crowds, a cause that can last.

## Literature

The thesis cites Winkelmann, Deutscher and Ötting (2021), whose literature issue #1565 is open, and D1's research report. No new literature issue was opened.
