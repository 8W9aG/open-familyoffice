# Fade for a quarter the ATP player who retired hurt in the quarter before

Draw `draw-1227044555`: an explore draw for a quarterly strategy in the sports betting market. This thesis was written before any test on prices. The rule's clock is the calendar quarter: it makes one list of players at the start of each quarter, and the list holds until the next.

## In brief

- **Claim:** An ATP player who retired from a match in one quarter carries part of the injury into the next, and the closing odds leave out part of that.
- **Rule:** Through each quarter, back the opponent of each player who lost a match by retirement in the quarter before.
- **Result:** Sharpe -1.11 and -29.4% a year, against bills' +1.7% a year, from 2007 to 2026, with a drawdown of 99.9%; rejected.

## The claim

An ATP player who retired from a match in one quarter carries part of the injury into the next quarter, and the closing odds leave out part of that. So a bet on each of his opponents through that next quarter returns more than 0 per unit staked.

## The mechanism

A player who stops in the middle of a match gives up the prize money and the ranking points of a win, so most retirements are a real injury or illness. Many injuries take weeks to heal, and some come back. A player still has reasons to return early: his ranking points expire after a year, and a main draw pays its first-round losers. So some listed players start matches below their usual level.

The bettors who lose to the rule rate a player by his ranking and his past results, which were earned when he was healthy. News of an injury is loud on the day of the retirement. Weeks later, it is a detail that a casual bettor does not look up.

The counter-claim is strong for three reasons:

- A retirement is public, and the closing price is the sharpest price of the match.
- The list is coarse. It holds a player with a cramp beside one with a torn muscle, and it holds players who healed long before the quarter's end. The worst injured don't play at all, so the rule can't bet against them.
- The bookmaker's margin of 2% to 3% at Pinnacle, and about 5% to 7% at bet365, must be beaten.

## The sources

- `docs/literature/favourite-longshot-bias.md` (Snowberg and Wolfers, 2010): prices overrate longshots. An opponent who is a longshot starts with this bias against the rule.
- `docs/literature/kelly-parameter-uncertainty.md` (Baker and McHale, 2013): a model of ATP matches on ranking points forecast worse than the bookmaker. So this rule uses no rating, only the retirements.
- `docs/literature/betting-returns-accuracy.md` (Wunderlich and Memmert, 2020): returns on a small number of bets say little, so a rule that places many bets is easier to judge.
- The rule is this unit's own. No source gives it, so the spec has no `source`, and the backtest is not split at a date. The run was unattended, so no web search was made. The statements on injuries, ranking points and bettors are general knowledge, not cited findings.

**What was known before.** `docs/tickers/ATP.md` (`data_through: 2026-12-13`) counts 1,779 retirements in 58,709 matches. It gives the returns of the matches that ended in a retirement, not those of the player's later matches. None of its four ideas is this one. `atp-deep-run-fade` backed the opponent of a tired player and was rejected, with a return that couldn't be told from 0.

**The dependency graph.** The graph has no edge into or out of `ATP`, because a match table is not a price series. The thesis uses no graph edge.

## The exact rule

- Ticker: ATP. The results are ESPN's, and the prices are tennis-data.co.uk's.
- The quarter: a calendar quarter, by the match's UTC date.
- The list: on the first match date of a quarter, each player who lost at least one match by retirement in the quarter before (`min_retirements: 1`). A walkover and a disqualification don't count, because their reasons vary more.
- Bet: in each match of the quarter with exactly one listed player, one unit, 1% of the bankroll, on his opponent (`unit_stake: 0.01`). A match between two listed players gets no bet.
- Price: Pinnacle's closing price, or bet365's when Pinnacle has none. tennis-data has only closing prices, so the rule decides at the start of the match. A bet that the bookmaker voids gets its stake back.
- Benchmark: cash.
- No other value of any parameter is run on prices.

**How the values were chosen.** They were set by hand. I counted the matches that the list selects, and read no result or return of those matches.

## The result expected, and what refutes it

Expected: about 10,500 bets from 2007 to 2026, or 540 a year, on about 20 listed players a quarter. The standard error of the return should be 1 to 2 points, so a true edge of 4% would show.

The claim is refuted if the return per unit staked is at or below 0, or if the deflated Sharpe ratio is below the harness's level. If the return is negative but clearly above that of random bets at the same prices, then the odds do leave out some of the injury, but less than the margin.

**One check fixed now.** Whatever the result, the rule is run once more outside the harness on a stale list: the players who retired two quarters before, and not in the quarter before. If a lasting injury is the cause, the fresh list must return more than the stale one.

## The result

Rejected. Run on 2007-01-01 to 2026-12-13, 5,692 match dates, with 10,514 bets. The returns, the Sharpe ratio and the drawdown are net of the bookmaker's margin and before UK tax.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -6.1%, standard error 1.2 points | Harness's random bets: -7.4%, p = 0.12; the favourite: -3.8% |
| Bankroll Sharpe ratio | -1.11 | — |
| Return a year | -29.4% | Bills: +1.7% |
| Max drawdown | -99.9% | Cap: 50% |
| Deflated Sharpe ratio | 0.00 | Level 0.95, over 1 trial |
| Monthly Sharpe ratio over bills, against the benchmark's | -0.33, p = 1.00 | Level 0.10 |

- **The claim is refuted by the test set before the run.** The return per unit staked is below 0 by five standard errors.
- **The odds already hold the injury.** The opponents won 47.4% of the bets that stood. The odds, with the margin removed by Shin's method, gave them 47.3%. The gap is 0.1 points with a standard error of 0.4. So there is no smaller edge under the margin either.
- **The loss is the margin, and more of it on longshots.** The bets at odds of 5 or more lost 32.1%, and the rest lost 2.7%.
- **There is no closing line value.** The bets are at the closing price, so that measure isn't available.

The harness's scores of the forecast (log loss 0.5726 against 0.5723) say nothing about the rule. The forecast is the closing price itself, with the margin removed in a simpler way.

**The check on the stale list.** The thesis fixed this before the test. It ran outside the harness. The random bets here are each drawn from the 200 outcomes nearest in price at the same bookmaker, 4,000 times, because the harness draws from every price between the rule's lowest and highest (1.00 to 86).

| The list | Bets | Return per unit staked | Random bets at the same prices |
| --- | --- | --- | --- |
| Retired in the quarter before (the rule) | 10,514 | -6.1% ± 1.2 | -4.6%, p = 0.89 |
| Retired two quarters before, not in the last | 8,612 | -2.3% ± 1.6 | -4.6%, p = 0.06 |

A lasting injury predicts that the fresh list returns more. It returned 3.9 points less, with a standard error of 2.0. So the order is the wrong way round. The stale list lost money too, so it is no rule to bet on. The listed players retired again in 2.1% of the fresh list's matches and in 2.3% of the stale list's, so the fresh list doesn't mark players who are more likely to stop.

**Splits read after the test.** No rule was changed for them, and each is a hint at most.

| Bets | Number | Return per unit staked |
| --- | --- | --- |
| 2007 to 2016 | 5,981 | -4.9% ± 1.7 |
| 2017 to 2026 | 4,533 | -7.7% ± 1.7 |
| At Pinnacle | 9,312 | -5.5% ± 1.3 |
| At bet365 | 1,202 | -11.2% ± 3.4 |
| At odds below 2 | 4,841 | -1.7% ± 1.0 |
| At odds from 2 to 5 | 4,453 | -3.8% ± 2.1 |
| At odds of 5 or more | 1,220 | -32.1% ± 6.1 |
| First month of the quarter | 4,393 | -5.0% ± 1.9 |
| Second month | 3,758 | -6.1% ± 2.0 |
| Third month | 2,363 | -8.2% ± 2.5 |

Every split lost money. The thesis did not hold.

## What it did without

- **The kind of injury.** A retirement has no reason in the rows, so a cramp counts like a torn muscle. Injury reports are under `wanted` in the spec.
- **The players who stayed away.** A player who is too hurt to play has no match to bet on, so the list keeps the ones who felt fit enough.
- **An early price.** tennis-data has closing prices only, so the rule bets at the sharpest price of the match.
- **Pinnacle in every year.** It has no prices in 2009 and few in 2026, so 1,202 bets are at bet365's price, with a wider margin.

## Literature

No new issue was opened. The pages in `docs/literature/` that this thesis cites are already reviewed, and the unattended run made no search.
