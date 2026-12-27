# Back the opponent of an ATP player in his first match after three weeks away

Draw `draw-1227191227`: an explore draw for a daily strategy in the sports betting market. This thesis was written before any test on prices. The rule's clock is the day: on each match date it reads how long ago each player last played.

## In brief

- **Claim:** An ATP regular is short of match play in his first match after three weeks away, and the closing odds leave out part of that.
- **Rule:** Back his opponent when that opponent played within the last 14 days.
- **Result:** Sharpe -0.05 and -1.6% a year, against bills' +1.7% a year, from 2007 to 2026, with a drawdown of 70.3%; rejected.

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

## The result

Rejected. Run on 2007-01-01 to 2026-12-13, 5,692 match dates, with 4,629 bets. The returns, the Sharpe ratio and the drawdown are net of the bookmaker's margin and before UK tax.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -0.5%, standard error 2.0 points | Harness's random bets: -7.5%, p = 0.001; the favourite: -3.8% |
| Bankroll Sharpe ratio | -0.05 | — |
| Return a year | -1.6% | Bills: +1.7% |
| Max drawdown | -70.3% | Cap: 50% |
| Deflated Sharpe ratio | 0.41 | Level 0.95, over 1 trial |
| Monthly Sharpe ratio over bills, against the benchmark's | -0.01, p = 0.58 | Level 0.10 |

- **The claim is refuted by the test set before the run.** The return per unit staked is below 0, and the deflated Sharpe ratio is far below its level. The return is within a quarter of a standard error of 0, so the data can't rule out a small gain or a loss of a few percent.
- **The odds do seem to leave something out, but less than the margin.** The opponents won 50.0% of the bets that stood. Their odds, with the margin removed by Shin's method, gave them 48.0%. The gap is +2.0 points with a standard error of 0.6. The thesis named this case before the test. This is the fifth rule tested on ATP matches, so one such gap is less rare than its standard error suggests.
- **It beat random bets at its own prices.** Those returned -4.6%, and 2.2% of the draws did as well as the rule. The harness's own random bets are a weaker test. They come from every price between the rule's lowest and highest (1.00 to 76), so they hold more longshots than the rule does.
- **A few long prices matter.** Without the three best bets, at prices of 17.65 to 22.73, the return is -1.7%.
- **There is no closing line value.** The bets are at the closing price, so that measure isn't available.

The harness's scores of the forecast (log loss 0.5726 against 0.5723) say nothing about the rule. The forecast is the closing price itself, with the margin removed in a simpler way.

**The check by the length of the absence.** The thesis fixed this before the test. It ran outside the harness. Each random bet is drawn from at least 200 outcomes nearest in price at the same bookmaker, with every outcome of a tied price in the draw, 2,000 times.

| Days away | Bets | Return per unit staked | Random bets at the same prices | Won, less priced |
| --- | --- | --- | --- | --- |
| 21 to 41 | 3,154 | +1.6% ± 2.6 | -4.6%, p = 0.005 | +2.2 ± 0.8 points |
| 42 or more | 1,475 | -5.0% ± 3.1 | -4.6%, p = 0.53 | +1.6 ± 1.1 points |

If a lack of match play is the cause, the longer absence must return more. It returned 6.6 points less, with a standard error of 4.0. So the check doesn't support the mechanism. The order is the wrong way round, though chance could explain the difference. The gap to the odds may have another cause. For example, the opponent may gain from being active, whoever he meets. This run did not test that.

**Splits read after the test.** No rule was changed for them, and each is a hint at most.

| Bets | Number | Return per unit staked | Random bets at the same prices |
| --- | --- | --- | --- |
| 2007 to 2016 | 2,269 | -0.1% ± 3.1 | -4.7% |
| 2017 to 2026 | 2,360 | -0.8% ± 2.6 | -4.5% |
| At Pinnacle | 4,150 | -0.8% ± 2.2 | -4.2% |
| At bet365 | 479 | +2.3% ± 5.9 | -7.7% |
| At odds below 2 | 2,215 | +2.3% ± 1.4 | -2.2% |
| At odds from 2 to 5 | 1,841 | +0.3% ± 3.2 | -4.2% |
| At odds of 5 or more | 573 | -13.5% ± 11.3 | -15.0% |
| In January | 586 | -17.8% ± 4.6 | -6.0% |
| In the other months | 4,043 | +2.0% ± 2.2 | -4.4% |

Both halves of the history look alike. January lost the most. Most players come back from the winter break then, and 580 of its 586 matches follow an absence of 42 days or more. A rule without January, or with favourites only, would be fitted to this table. Neither split is more than two standard errors above 0. Such a rule would be a new trial in this family, and only matches after 2026-12-13 could test it fairly. The thesis did not hold.

## What it did without

- **The matches below the tour.** The table has no Challenger, Davis Cup or exhibition match. So some of the returning players were not away. The limit of 15 tour matches in the year removes only part of them. These matches are under `wanted` in the spec.
- **The reason for the absence.** The rows don't say whether a player was hurt, ill or on a planned break.
- **An early price.** tennis-data has closing prices only, so the rule bets at the sharpest price of the match. A gap smaller than the margin at the close may be larger in the first quotes. Timed quotes are under `wanted` too.
- **The local date.** The days are counted between UTC dates, so an absence can be one day longer or shorter than the local count.
- **Pinnacle in every year.** It has no prices in 2009 and few in 2026, so 479 bets are at bet365's price, with a wider margin.

## Literature

No new issue was opened. The pages in `docs/literature/` that this thesis cites are already reviewed, and the unattended run made no search.
