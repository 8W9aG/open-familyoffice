# Back the side that an Elo rating rates well above its odds, once the season has run ten rounds

Draw `draw-1204145145`: a revise draw for a daily strategy in the sports betting market, of `football-elo-disagreement`. This thesis was written before any test. It is a new trial in the family `football-elo-disagreement`.

## What failed in the unit it revises

`football-elo-disagreement` backed the side that a goal-based Elo rating rated 0.10 or more above the odds' expected home score, in D1, D2, SP1, SP2, F2 and G1. It lost 4.1% per unit staked, and its bets lost 1.9% on the closing line. Its write-up gives the likely cause: the odds know of transfers, new coaches and injuries, and a rating built from results doesn't. Where the two disagreed by much, the odds were more often right.

## The claim

Much of that gap comes from one place: the start of a season. Over the summer, teams buy and sell players and change coaches, and a rating carried over from last season knows none of it. The odds price the new squad from the first round. So early in the season a large gap between the rating and the odds is mostly the rating's error. After ten rounds of the current season, the rating has read ten results of the new squad, with a k that grows with the goal margin. Then a large gap is less often stale information. So the same rule, restricted to matches where each team has played at least 10 matches of the current season in its pool, has a return per unit staked above 0.

## The mechanism

The mechanism of the revised unit stays: in second divisions and smaller leagues, the bookmakers spend less effort on each match, so bettors' money shapes more of the odds, and a rating that reads only results doesn't chase a short run of form or a big name. The revision removes the largest known source of the rating's own error, the squad changes between seasons. Those who lose to the rule are the bettors whose money moved the odds away from the teams' record of this season.

The counter-claim: the gaps late in the season can still come from news that a rating can't see, such as injuries, suspensions, a winter transfer window and rotated line-ups. The revised unit's bets lost on the closing line, and a filter on the season's round doesn't touch that news.

## The sources

- Hvattum, L. M. and Arntzen, H. (2010), "Using ELO ratings for match result prediction in association football", International Journal of Forecasting 26(3), 460 to 470, doi:10.1016/j.ijforecast.2009.10.002. The same source as the revised unit. Its published year, 2010, is from its IDEAS/RePEc listing. Its sample end isn't known here, so the spec gives none. #1778 asks for the paper.
- `football-elo-disagreement`: the revised unit, whose write-up names team news as the cause of its losses.

## The exact rule

The rule of `football-elo-disagreement`, unchanged, with one more condition on each bet:

- Tickers: D1, D2, SP1, SP2, F2 and G1 from football-data.co.uk, on pre-closing odds. The same pools, entry ratings, home advantage, `k = k0 (1 + |goal difference|)` with `k0: 10`, and the market's expected home score `E_m = p_home + 0.5 p_draw` from the mean odds of the individual bookmakers.
- Bet: one unit on the home team if `E - E_m >= threshold`, on the away team if `E_m - E >= threshold`, `threshold: 0.10`. The draw is never bet.
- Burn-in: each team has at least `min_matches: 20` rated matches in its pool.
- **New:** each team has at least `season_matches: 10` rated matches in its pool in the match's season.
- Price: the best price among the individual bookmakers, not the `Avg` or `Max` summaries and not the Betfair exchange. Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities. Benchmark: cash.
- Parameters: `k0: 10`, `threshold: 0.10`, `min_matches: 20`, `season_matches: 10`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0, and a mean closing line value at or above 0.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened, but not refuted, if the return per unit staked and the closing line value are both clearly better than the revised unit's (-4.1% and -1.9%): then the start of the season was part of the error, but not all of it.
