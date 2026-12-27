# Back the fresher opponent of an ATP player who played three sets the day before

Draw `draw-1227145259`: an explore draw for a daily strategy in the sports betting market. This thesis was written before any test on prices. The rule's clock is the day: it reads yesterday's matches and bets on today's.

## The claim

An ATP player who played at least three full sets yesterday is tired today, and the closing odds leave out part of that. So his opponent is priced too long when that opponent played at most two full sets yesterday. A bet on the opponent returns more than 0 per unit staked.

## The mechanism

Most tour events are best-of-three, and a player who stays in often plays on two days in a row. A match that goes to a deciding set lasts about half as long again as one in straight sets. The player then has one night to recover. His opponent won in two sets, or had the day off.

Bettors see that both players won. The price of today's match rests mainly on their ratings, and yesterday's length is a small detail beside them. If bettors leave it out, or give it too little weight, the fresher player is priced too long. The bettors who lose to the rule are those who back the tired player on his rating or his name.

The counter-claim is strong for three reasons:

- The score of yesterday's match is public, and the closing price is the sharpest price of the match.
- A win in two sets is also a sign of form. Bettors may give it too much weight, and then the fresher player is priced too short.
- The bookmaker's margin of 2% to 3% at Pinnacle, and about 5% to 7% at bet365, must be beaten.

## The sources

- `docs/literature/football-betting-efficiency.md` (Angelini and De Angelis, 2019): most football leagues are close to efficient at mean odds, which supports the counter-claim.
- `docs/literature/favourite-longshot-bias.md` (Snowberg and Wolfers, 2010): prices overrate longshots. The fresher player is more often the favourite, so this bias doesn't work against the rule.
- `docs/literature/shin-betting-odds.md` (Štrumbelj, 2014): Shin's method takes the margin out of odds. The write-up uses it to compare the bets' wins with their prices.
- The rule is this unit's own. No source gives it, so the spec has no `source`, and the backtest is not split at a date. The run was unattended, so no web search was made. The statements on the tour, on recovery and on bettors are general knowledge, not cited findings.

**What was known before.** `atp-deep-run-fade` backed the rested opponent of a player with four wins in the week before. It was rejected: its return was +1.3% per unit, with a standard error of 7.2 points. Its write-up said that three sets tire a player more than two, and that the rule could not see it. This rule tests that load directly, over one night and not over a weekend, and with about six times as many bets. It is a different claim with its own trigger, so it starts its own family. `football-rest-advantage`, `football-rest-match-load` and `afl-short-break-fade` backed the rested team, and all were rejected. So the prior is low. `docs/tickers/ATP.md` (`data_through: 2026-12-13`) names the load of the days before as one thing that bears on the price. It gives no return by that load, and none of its four ideas is this one.

**The dependency graph.** The graph has no edge into or out of `ATP`, because a match table is not a price series. The thesis uses no graph edge.

## The exact rule

- Ticker: ATP. The results are ESPN's, and the prices are tennis-data.co.uk's.
- A player's load: the full sets that he played on the calendar day before the match, by UTC date. A full set is one played to its end. A set cut short by a retirement doesn't count, and a walkover has none.
- The tired player: his load is at least 3 (`tired_min: 3`). A best-of-five match won in three sets counts too, because the load is what matters.
- The fresher player: his load is at most 2 (`fresh_max: 2`). A player with no match the day before has a load of 0.
- Bet: one unit, 1% of the bankroll, on the fresher player (`unit_stake: 0.01`). When both players are tired, or neither is, there is no bet.
- Price: Pinnacle's closing price, or bet365's when Pinnacle has none. tennis-data has only closing prices, so the rule decides at the start of the match. A bet that the bookmaker voids gets its stake back.
- Benchmark: cash.
- No other value of any parameter is run on prices.

**How the values were chosen.** They were set by hand. Three sets is the full length of a best-of-three match. I counted the matches that limits of 3 and 4 select and read their prices, and read no result or return of those matches.

## The result expected, and what refutes it

Expected: about 6,360 bets from 2007 to 2026, or 320 a year, at a median price of 1.63. The standard error of the return should be about 1.3 points, so a true edge of 4% would show.

The claim is refuted if the return per unit staked is at or below 0, or if the deflated Sharpe ratio is below the harness's level. If the fresher players win more often than their margin-free odds say, but the return is still negative, then the odds do leave out some tiredness, by less than the margin.

**One check fixed now.** Whatever the result, the rule is run once more outside the harness on players with a day off between. There the load is that of two days before, and neither player had a match the day before. That selects about 4,170 priced matches. If tiredness is the cause, one night's rest must return more than two nights' rest, against bets at the same prices. If the two are the same, the cause is what a three-set win says about form.
