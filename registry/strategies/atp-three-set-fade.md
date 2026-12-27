# Back the fresher opponent of an ATP player who played three sets the day before

Draw `draw-1227145259`: an explore draw for a daily strategy in the sports betting market. This thesis was written before any test on prices. The rule's clock is the day: it reads yesterday's matches and bets on today's.

## In brief

- **Claim:** An ATP player who played three full sets yesterday is tired today, and the closing odds leave out part of that.
- **Rule:** Back his opponent when that opponent played at most two full sets yesterday.
- **Result:** Sharpe -0.63 and -11.0% a year, against bills' +1.7% a year, from 2007 to 2026, with a drawdown of 92.3%; rejected.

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

## The result

Rejected. Run on 2007-01-01 to 2026-12-13, 5,692 match dates, with 6,362 bets. The returns, the Sharpe ratio and the drawdown are net of the bookmaker's margin and before UK tax.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -3.7%, standard error 1.3 points | Harness's random bets: -7.4%, p = 0.004; the favourite: -3.8% |
| Bankroll Sharpe ratio | -0.63 | — |
| Return a year | -11.0% | Bills: +1.7% |
| Max drawdown | -92.3% | Cap: 50% |
| Deflated Sharpe ratio | 0.002 | Level 0.95, over 1 trial |
| Monthly Sharpe ratio over bills, against the benchmark's | -0.18, p = 1.00 | Level 0.10 |

- **The claim is refuted by the test set before the run.** The return per unit staked is below 0 by almost three standard errors.
- **The odds don't leave out the tiredness.** The fresher players won 57.1% of the bets that stood. Their odds, with the margin removed by Shin's method, gave them 57.4%. The gap is -0.3 points with a standard error of 0.6. So there is no sign of a smaller edge under the margin either. This doesn't say that three sets don't tire a player. It says that the price already holds what they do.
- **The harness's random bets flatter the rule.** They come from every price between the rule's lowest and highest (1.00 to 51), so they hold more longshots than the rule does. Against random bets at the rule's own prices (below), it did no better than chance.
- **There is no closing line value.** The bets are at the closing price, so that measure isn't available.

The harness's scores of the forecast (log loss 0.5726 against 0.5723) say nothing about the rule. The forecast is the closing price itself, with the margin removed in a simpler way.

**The check with a day off between.** The thesis fixed this before the test. It ran outside the harness. Each random bet is drawn from at least 200 outcomes nearest in price at the same bookmaker, with every outcome of a tied price in the draw, 2,000 times.

| The three sets were played | Bets | Return per unit staked | Random bets at the same prices | Won, less priced |
| --- | --- | --- | --- | --- |
| One day before (the rule) | 6,362 | -3.7% ± 1.3 | -3.2%, p = 0.64 | -0.3 ± 0.6 points |
| Two days before, with a day off | 4,166 | -4.9% ± 1.6 | -3.5%, p = 0.78 | -1.2 ± 0.7 points |

If tiredness is mispriced, one night's rest must return more than two. It returned 1.2 points more, with a standard error of 2.1, so chance explains the gap. Neither row beat random bets at its own prices.

**Splits read after the test.** No rule was changed for them, and each is a hint at most.

| Bets | Number | Return per unit staked | Random bets at the same prices |
| --- | --- | --- | --- |
| The fresher player played the day before | 3,721 | -3.7% ± 1.7 | -3.1% |
| The fresher player had the day off | 2,641 | -3.6% ± 1.9 | -3.2% |
| 2007 to 2016 | 3,191 | -2.8% ± 1.8 | -3.1% |
| 2017 to 2026 | 3,171 | -4.5% ± 1.8 | -3.3% |
| At Pinnacle | 5,659 | -3.3% ± 1.4 | -2.7% |
| At bet365 | 703 | -6.2% ± 3.6 | -6.5% |
| At odds below 2 | 4,169 | -2.6% ± 1.0 | -2.2% |
| At odds from 2 to 5 | 1,924 | -4.0% ± 3.1 | -4.2% |
| At odds of 5 or more | 269 | -17.6% ± 12.9 | -11.3% |

Every split lost money, and none is more than one standard error from random bets at its own prices. The thesis did not hold.

## What it did without

- **An early price.** tennis-data has closing prices only, so the rule bets at the sharpest price of the match. If the odds leave out a long match, it is more likely in the first quotes on the evening before. Timed quotes are under `wanted` in the spec.
- **The time on court.** The load counts sets, not minutes or games. Three sets can last 90 minutes or more than three hours. The rows hold the games of each set, but the replay doesn't carry them.
- **The local date.** The day is the UTC date. An evening match in the Americas can fall on the next UTC date. Then a day off can look like none, or two matches on two days like two on one.
- **Pinnacle in every year.** It has no prices in 2009 and few in 2026, so 703 bets are at bet365's price, with a wider margin.

## Literature

No new issue was opened. The pages in `docs/literature/` that this thesis cites are already reviewed, and the unattended run made no search.
