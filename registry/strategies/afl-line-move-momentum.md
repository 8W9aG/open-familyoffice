# Back for a quarter the AFL team whose opening price has been too long

Draw `draw-1227141910`: an explore draw for a quarterly strategy in the sports betting market. This thesis was written before any test on prices. The rule's clock is the calendar quarter: it makes one record of each team at the start of each quarter, and the record holds until the next.

## The claim

An AFL team whose price shortened between the open and the close over its last ten matches is priced too long at the open again in the next quarter. So a bet on it at the opening price, against a team with a clearly lower record, returns more than 0 per unit staked.

## The mechanism

A bookmaker opens a match some days before it starts, mostly from its own rating of the two teams. Bettors who rate the teams better then take the wrong prices, and the price moves toward their view until the start. So one move is a sign of what the bookmaker's rating left out. When the price of the same team moves the same way in match after match, the rating of that team is wrong, and it is slow to change. The next opening price then carries the same error.

A mean over ten matches takes out most of what belongs to one match only, such as an injury in the week. The AFL suits the test. It has only 18 teams, so each team's record rests on many matches against the same opponents. Its opening prices move a lot: the standard deviation of a move is 6.3 points of win probability.

The loser is the bookmaker that opens with a slow rating.

The counter-claim is strong for three reasons:

- The bookmaker sees its own closing prices, and can set the next opening price from them. Then no error is left to repeat.
- The margin, about 4% at the open, must be beaten.
- Part of each move is team news of one match, which can't repeat.

## The sources

- `docs/literature/football-data.md`: the closing price holds more information than an earlier one. The rule reads the closing price as the better estimate.
- `docs/literature/shin-betting-odds.md` (Štrumbelj, 2014): how to take the margin out of odds. The rule uses plain scaling, because the difference of two prices on one match loses most of the method's error.
- The rule is this unit's own. No source gives it, so the spec has no `source`, and the backtest is not split at a date. The run was unattended, so no web search was made. The statements on bookmakers and bettors are general knowledge, not cited findings. Issue #1952 already asks for a review of a paper on line moves in American sports.

**What was known before.** `football-line-move-momentum` tested a like idea on football, over 31 days. It was rejected: +0.06% per unit staked, and the backed teams' prices did not keep shortening. `football-line-move-reversal` found that a team whose price lengthened kept lengthening. So the evidence from football is mixed, and the prior here is low. This rule differs in three ways: a longer record, a comparison of the two teams' records, and opening prices days ahead, not football-data's late pre-closing ones. No AFL unit here reads past line moves. `afl-conversion-luck` measured a mean closing line value of -5.8% over every opening price.

**The dependency graph.** The graph has no edge into or out of `AFL`, because a match table is not a price series. The thesis uses no graph edge.

## The exact rule

- Ticker: AFL. The results are AFL Tables', and the prices are aussportsbetting's.
- A team's move in a match: its win probability at the closing price less that at the opening price, at one bookmaker. Each is the two inverse prices, scaled to sum to 1. The bookmaker is Pinnacle before 2 April 2018, and bet365 from that day. A match without all four prices has no move.
- The record: on the first match date of a calendar quarter, the mean move over the team's last 10 matches with a move, in this season or an earlier one (`window: 10`). A team with fewer has none.
- Bet: when the two teams' records differ by at least 2 points of win probability (`min_gap: 0.02`), one unit, 1% of the bankroll, on the team with the higher record, home or away (`unit_stake: 0.01`).
- Price: the opening price. A dead heat pays half the stake at the price.
- Benchmark: cash.
- No other value of any parameter is run on prices.

**How the values were chosen.** They were set by hand. I read the size of the moves and counted the matches at five gaps from 0.5 to 3 points. I read no result, no return, and nothing on whether a move repeats. The gap of 2 points is close to the median gap (2.25 points), so it keeps the more distinct half of the matches.

## The result expected, and what refutes it

Expected: about 1,500 bets from 2013 to 2026, or 115 a season. The standard error of the return should be about 2.5 points, so only an edge of 5% or more would show clearly.

The claim is refuted if the return per unit staked is at or below 0, or if the deflated Sharpe ratio is below the harness's level.

**One check fixed now.** The closing line value tells more than the return, because its error is much smaller. If the opening error repeats, the backed teams' prices must shorten again. So the bets' mean closing line value must be above that of the other side of the same matches. If it is not, the mechanism is refuted, whatever the return is. If it is, but the return is still negative, the error repeats by less than the margin.
