# Back for a quarter the AFL team whose opening price has been too long

Draw `draw-1227141910`: an explore draw for a quarterly strategy in the sports betting market. This thesis was written before any test on prices. The rule's clock is the calendar quarter: it makes one record of each team at the start of each quarter, and the record holds until the next.

## In brief

- **Claim:** An AFL team whose price kept shortening after the open is priced too long at the open again in the next quarter.
- **Rule:** Each quarter, back the team with the higher ten-match mean move from open to close, when the two teams differ by 2 points.
- **Result:** Sharpe -0.11 and -0.0% a year, against bills' +1.8% a year, from 2013 to 2026, with a drawdown of 39.5%; rejected.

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

## The result

Rejected. Run on 2013-03-22 to 2026-09-26, 1,293 match dates, with 1,528 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -1.1%, standard error 2.8 points | Price-matched random bets: -5.5%, p = 0.053; the favourite: -4.4% |
| Mean bookmaker margin | 4.3% | — |
| Mean closing line value | -3.3% | Every opening price, both sides: -5.8% |
| Bets that beat the closing price | 36.1% | The other side of the same matches: 29.0% |
| Bankroll Sharpe ratio | -0.11 | — |
| Return a year | -0.0% | Bills: +1.8% |
| Max drawdown | -39.5% | Cap: 50% |
| Deflated Sharpe ratio | 0.34 | Level 0.95, over 1 trial |

The return a year, the Sharpe ratio and the drawdown are net of the bookmaker's margin and before UK tax. The closing line value compares the price taken with the closing price after Shin's method takes its margin out.

- **The claim is refuted by the rule set before the test.** The return per unit staked is below 0, and the deflated Sharpe ratio is below 0.95.
- **The mechanism passed its check.** The opening error does repeat, but by less than the margin.

**The check fixed before the test.** The backed teams' mean closing line value was -3.3%, against -8.5% for the other side of the same matches. The gap is 5.2 points, with a standard error of 0.8.

That gap flatters the rule. The backed team was the favourite more often than not, and a favourite's closing line value is higher anyway. So I added a stricter control after the test. It compares each bet with the 200 sides nearest in opening price, at the same bookmaker and at the same ground, home or away. The standard errors allow for bets in the same quarter that share records.

| Measure | The bets | Sides at the same price | Gap |
| --- | --- | --- | --- |
| Move from open to close, in points of win probability | +0.70 | -0.14 | +0.84 ± 0.16 |
| Closing line value | -3.3% | -5.2% | +1.9 ± 0.4 points |
| Return per unit staked | -1.1% | -5.3% | +4.3 ± 2.8 points |

The first two gaps are more than four standard errors from 0. So a past move does say something about the next one in the AFL. In football, `football-line-move-momentum` found that the backed prices did not keep shortening. But a gain of 1.9 points does not pay a margin of 4.3%. The gap in the return itself is only 1.5 standard errors, so the return alone shows nothing.

**Splits read after the test.** No rule was changed for them, and each is a hint at most.

| Bets | Number | Return per unit staked | Move, less sides at the same price |
| --- | --- | --- | --- |
| At Pinnacle, to 1 April 2018 | 375 | -7.1% ± 6.1 | +0.07 ± 0.24 |
| At bet365, from 2 April 2018 | 1,153 | +0.9% ± 3.1 | +1.08 ± 0.21 |
| Records at least 4 points apart | 686 | +0.7% ± 3.9 | +1.36 ± 0.25 |

- **The effect is all at bet365.** At Pinnacle, the move did not repeat. From 2018 to 2026, the move gap was above 0 in every season. A bookmaker that opens with slower ratings would give this. But the bookmaker and the years change on the same day, so the data can't tell one from the other.
- **No split shows a profit.** The two returns above 0 are well within one standard error of it.

The thesis held in its mechanism and failed in its claim.

## What it did without

- **More than one bookmaker.** Each match has one bookmaker's opening price. An error of about 2% could pay at the best of several opening prices, where the margin is smaller. That is the most useful next test.
- **The time of each price.** The sheet gives none. So the rule can't tell a slow rating from team news near the start. The first opening prices of a quarter may also have come out before the last match that the record reads. That could affect only the first round of each quarter.
- **A live test.** The terms of aussportsbetting's file say that no wagering decision may rest on it. The unit stays prelive.

## Literature

No new issue was opened. The pages in `docs/literature/` that this thesis cites are already reviewed, and the unattended run made no search.
