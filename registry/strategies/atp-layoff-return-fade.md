# Back the opponent of an ATP player in his first match after three weeks away

Draw `draw-1227191227`: an explore draw for a daily strategy in the sports betting market. This thesis was written before any test on prices. The rule's clock is the day: on each match date it reads how long ago each player last played.

## The claim

An ATP regular who has played no tour match for at least three weeks is short of match play in his first match back, and the closing odds leave out part of that. So his opponent, who played within the last two weeks, is priced too long. A bet on the opponent returns more than 0 per unit staked.

## The mechanism

Practice doesn't copy a match. A player who comes back has lost some timing and some match fitness, and he may still carry the injury that kept him away. His opponent has played on this part of the season's surface, and often at this event.

A price rests mainly on what the two players did when they last played. A player who is away has no new results, so his rating stands still while his level may fall. Bettors also know the names of the regulars better than they know their calendars. If bettors give the absence too little weight, the opponent is priced too long. The bettors who lose to the rule are those who back the returning player on his rating or his name.

The counter-claim is strong for four reasons:

- The date of a player's last match is public, and the closing price is the sharpest price of the match.
- An absence is also rest. A planned break can leave a player fresher than an opponent who has played for weeks.
- Bettors may fear the absence too much, and then the opponent is priced too short.
- The bookmaker's margin of 2% to 3% at Pinnacle, and about 5% to 7% at bet365, must be beaten.

## The sources

- `docs/literature/football-betting-efficiency.md` (Angelini and De Angelis, 2019): most football leagues are close to efficient at mean odds, which supports the counter-claim.
- `docs/literature/favourite-longshot-bias.md` (Snowberg and Wolfers, 2010): prices overrate longshots. About half of the opponents are longshots, so this bias works against the rule on those bets.
- `docs/literature/shin-betting-odds.md` (Štrumbelj, 2014): Shin's method takes the margin out of odds. The write-up uses it to compare the bets' wins with their prices.
- `docs/literature/betting-returns-accuracy.md` (Wunderlich and Memmert, 2020): returns on a small number of bets say little.
- The rule is this unit's own. No source gives it, so the spec has no `source`, and the backtest is not split at a date. The run was unattended, so no web search was made. The statements on match play, injuries and bettors are general knowledge, not cited findings.

**What was known before.** Four rules on ATP matches were tested, and all were rejected. `atp-deep-run-fade` and `atp-three-set-fade` backed the rested player against a tired one. This rule takes the other side of rest: it says that too much of it hurts. `atp-retirement-quarter-fade` backed the opponents of a player for the quarter after he retired hurt. Some of its bets are also bets here, but its trigger is the retirement, not the absence, and it bets on every match of the quarter. So this rule has its own trigger and starts its own family. The prior is low. `docs/tickers/ATP.md` (`data_through: 2026-12-13`) names the load of the days before as one thing that bears on the price. It gives no return by the length of an absence, and none of its four ideas is this one.

**The dependency graph.** The graph has no edge into or out of `ATP`, because a match table is not a price series. The thesis uses no graph edge.

## The exact rule

- Ticker: ATP. The results are ESPN's, and the prices are tennis-data.co.uk's.
- A player's last match: his latest match in the table on an earlier UTC date. A walkover isn't a match, because nobody played.
- The returning player: his last match was at least 21 days ago (`absent_min: 21`). He is also a regular: in the 365 days that ended on that last match, he played at least 15 matches, with the last one counted (`regular_min: 15`). The table has no Challenger matches, so a player who divides his time between the two tours looks absent when he isn't. The limit leaves most of them out.
- The active opponent: his last match was at most 14 days ago (`active_max: 14`).
- Bet: one unit, 1% of the bankroll, on the active opponent (`unit_stake: 0.01`). When both players return, or neither does, there is no bet.
- Price: Pinnacle's closing price, or bet365's when Pinnacle has none. tennis-data has only closing prices, so the rule decides at the start of the match. A bet that the bookmaker voids gets its stake back.
- Benchmark: cash.
- No other value of any parameter is run on prices.

**How the values were chosen.** They were set by hand. I counted the matches and read the prices that absences of 21, 28 and 42 days select, with at least 15 or 20 matches in the year. I read no result or return of those matches. I took 21 days and 15 matches because they give the most bets.

## The result expected, and what refutes it

Expected: about 4,630 bets from 2007 to 2026, or 230 a year, at a median price of 2.07. The standard error of the return should be about 2.2 points, so only a true edge of 5% or more would show clearly.

The claim is refuted if the return per unit staked is at or below 0, or if the deflated Sharpe ratio is below the harness's level. If the opponents win more often than their margin-free odds say, but the return is still negative, then the odds do leave out some of the absence, by less than the margin.

**One check fixed now.** Whatever the result, the bets are split once outside the harness by the length of the absence: 21 to 41 days, and 42 days or more. If a lack of match play is the cause, the longer absence must return more than the shorter one, against bets at the same prices.
