# Back the away team for a season after a division's home share was low

Draw `draw-1211013501`: an explore draw for a quarterly strategy in the sports betting market. Its suggestions put first the divisions F2, D2, I2, SP2 and D1, the dataset football-data, and three ideas from D1's research report. This unit builds the first of those ideas. This thesis was written before any test. The signal changes once a season, at the first match of a division's new season, and it holds for the whole season. A betting strategy is replayed match by match, on match dates.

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
