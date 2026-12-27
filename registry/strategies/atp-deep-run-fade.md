# Fade the ATP player who won at least four matches the week before

Draw `draw-1225151943`: an explore draw for a weekly strategy in the sports betting market. This thesis was written before any test on prices. It is this registry's first strategy on tennis. The ATP tour runs in weeks: most tournaments start on a Monday and end on a Sunday. So the rule's clock is the calendar week.

## In brief

- **Claim:** An ATP player who won four matches the week before starts the new week tired, and the closing odds leave out part of that.
- **Rule:** Back his opponent in the player's first match of the week, when that opponent won at most one match the week before.
- **Result:** Sharpe +0.04 and +1.0% a year, against bills' +1.7% a year, from 2007 to 2026, with a drawdown of 42%; rejected.

## The claim

A player who won at least four matches in one week starts the next week tired, and the closing odds leave out part of that. So his opponent in his first match of the new week is priced too long, when that opponent had a light week. A bet on the opponent returns more than 0 per unit staked.

## The mechanism

Four wins in a week put a player in the final at most tour events. He has played four or five matches in about six days. Then he often travels, and changes the court, the ball or the altitude. His first match of the new week can come two or three days after the final. His opponent won at most one match the week before, so he is rested or arrived early.

Two groups of bettors could keep the price wrong:

- Bettors who follow recent winners. A title is the week's most visible news, and it draws money to the player who won it.
- Bettors who read the title only as a sign of form. They raise the player's rating, and forget what the title cost him.

They lose to the rule. The bookmaker has no need to correct a price that its customers like.

The counter-claim is strong for three reasons:

- The schedule is public, and a bookmaker can price it. The closing price is also the sharpest price of the match.
- A deep run is a true sign of form, and maybe of more form than the price holds. Then the rule bets on the wrong side.
- The same idea lost elsewhere in this registry. `football-rest-advantage`, `football-rest-match-load` and `afl-short-break-fade` backed the rested team, and `football-winning-streak-fade` backed the opponent of a team in form. All were rejected. Tennis differs in one way: a single player carries the whole load, and no squad can rotate.

## The sources

- `docs/literature/football-betting-efficiency.md` (Angelini and De Angelis, 2019): most football leagues are close to efficient at mean odds, which supports the counter-claim.
- `docs/literature/favourite-longshot-bias.md` (Snowberg and Wolfers, 2010): prices overrate longshots. The rested opponent is often the longshot, so this bias works against the rule.
- `docs/literature/kelly-parameter-uncertainty.md` (Baker and McHale, 2013): a model of ATP matches on ranking points forecast worse than the bookmaker. So this rule uses no rating, only the schedule.
- The rule is this unit's own. No source gives it, so the spec has no `source`, and the backtest is not split at a date. The run was unattended, so no web search was made. The statements on the tour's calendar and on bettors are general knowledge, not cited findings.

**The dependency graph.** ATP has no ticker report in `docs/tickers/`, and match tables are not price series, so the thesis uses no graph edge.

## The exact rule

- Ticker: ATP. The results are ESPN's, and the prices are tennis-data.co.uk's.
- The week: Monday to Sunday, by the match's UTC date.
- A player's wins in a week: the matches that he won on court. A win by retirement or disqualification counts. A walkover doesn't, because nobody played.
- The tired player: he won at least `min_wins: 4` matches in the week before, and has played no match yet in this week.
- The rested opponent: he won at most `rested_max: 1` match in the week before. This also leaves out most matches inside a two-week event, where both players won matches in the first week.
- Bet: one unit, 1% of the bankroll, on the rested opponent (`unit_stake: 0.01`).
- Price: Pinnacle's closing price, or bet365's when Pinnacle has none. tennis-data has only closing prices, so the rule decides at the start of the match.
- Benchmark: cash.
- No other value of any parameter is run on prices.

**How the values were chosen.** They were set by hand. I counted the matches that each value selects, and read no result or return of those matches. Four wins, not three, for two reasons. Four is the mark of a finalist at most events. ESPN's rows also include qualifying rounds from 2022, which raise the number of players with three wins by about 45% but hardly change the number with four.

## The result expected, and what refutes it

Expected: about 1,076 bets from 2007 to 2026, or 55 a year, and a return per unit staked above 0. The standard error is about 4 points, so even a true edge of 4% could be missed.

The claim is refuted if the return per unit staked is at or below 0, or if the deflated Sharpe ratio is below the harness's level. If the return is negative but clearly above that of random bets at the same prices, then the odds do leave out some tiredness, but less than the margin.

**One check fixed now.** Whatever the result, the rule is run once more outside the harness on the tired players' second matches of the week. If tiredness is the cause, the first match, which is closest to the final, must return more than the second.

## The result

Rejected. Run on 2007-01-01 to 2026-12-13, 5,692 match dates, with 1,086 bets. The returns, the Sharpe ratio and the drawdown are net of the bookmaker's margin and before UK tax.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | +1.3%, standard error 7.2 points | Harness's random bets: -7.2%, p = 0.008; the favourite: -3.8% |
| Bankroll Sharpe ratio | +0.04 | — |
| Return a year | +1.0% | Bills: +1.7% |
| Max drawdown | -42.5% | Cap: 50% |
| Deflated Sharpe ratio | 0.58 | Level 0.95, over 1 trial |
| Monthly Sharpe ratio over bills, against the benchmark's | +0.0125, p = 0.42 | Level 0.10 |

- **The claim is refuted by the test set before the run.** The return per unit staked is above 0, but the deflated Sharpe ratio is 0.58, below 0.95. The return can't be told from 0, and the bankroll earned less than bills.
- **The standard error is 7.2 points, not the 4 that I expected.** I had not looked at the prices of the bets. Their median price is 3.5 and their mean 5.7, so the returns vary much more than at even money.
- **Three bets carry the return.** They won at prices of 36, 25 and 22.7. Without them the return is -6.1%.
- **The opponents won slightly more than the odds said.** They won 32.4% of the bets that stood. The odds, with the margin removed by Shin's method, gave them 31.0%. The gap is 1.4 points with a standard error of 1.3, which is about what chance gives.
- **There is no closing line value.** The bets are at the closing price, so the measure that needs the fewest bets isn't available.

The harness's scores of the forecast (log loss 0.5726 against 0.5723) say nothing about the rule. The forecast is the closing price itself, with the margin removed in a simpler way.

**The check on the second match.** The thesis fixed this before the test. It ran outside the harness, with the same limits on the two players' wins.

| The tired player's match of the week | Bets | Return per unit staked | Random bets at the same prices |
| --- | --- | --- | --- |
| First (the rule) | 1,086 | +1.3% ± 7.2 | -8.7%, p = 0.05 |
| Second | 629 | -16.4% ± 6.0 | -6.9%, p = 0.91 |

The order is the one that tiredness predicts. The gap is 17.8 points with a standard error of 9.3, so it is 1.9 standard errors wide. Tiredness isn't the only reading: a tired player who plays a second match has mostly won his first, so the second row holds the players who were not very tired.

**The random bets.** The harness draws its random bets from every price between the rule's lowest and highest, here 1.01 to 71. That is nearly every ATP price, and their median is 1.94. This rule's bets have a median of 3.5, and longshots lose more. So I drew random bets again after the test, each from the 200 outcomes nearest in price at the same bookmaker. All outcomes at the last price that is let in stay in the pool. The random bets lose 8.7%, and 5% of the draws reach the rule's return. This is weak evidence that the odds leave something out, and the same three longshots are in it. The gap in wins, which they hardly move, is only 1.1 standard errors.

**Correction, 2026-12-27 (#4461).** The first version of this page said that these random bets lose 14.5% (p = 0.005) and, for the second match, 14.3% (p = 0.59). It called the first figure the best sign that the odds leave something out. Both figures were wrong. The outcomes were sorted by price and then by payoff, and many outcomes share one price. So the 200 nearest held too many of the losing bets at that price. The table and the paragraph above now give the figures without that fault. With ties in random order, over 40 orders, the random bets lose 8.9% and 7.1%, so the order of the ties no longer matters much. The rule, its return and the verdict don't change. The check is outside the harness, so the record doesn't hold it.

**Splits read after the test.** No rule was changed for them, and each is a hint at most.

| Bets | Number | Return per unit staked |
| --- | --- | --- |
| 2007 to 2016 | 554 | +5.4% ± 11.7 |
| 2017 to 2026 | 532 | -2.9% ± 8.2 |
| At odds below 2 | 206 | +5.2% ± 4.9 |
| At odds from 2 to 5 | 510 | -3.3% ± 6.4 |
| At odds of 5 or more | 370 | +5.6% ± 19.0 |

None of them can be told from 0. A revision that bets only on favourites would be chosen after seeing this table, so it would count as another trial.

The thesis did not hold. The data lean towards it, but not by enough to bet on.

## What it did without

- **An early price.** tennis-data has closing prices only. A price from before the draw's first day would be softer, and would give the bets a closing line value. It is under `wanted` in the spec.
- **The tournament and the surface.** ESPN's rows have the tournament, but the betting replay doesn't carry it. So the rule can't tell a player who has changed event from one in the second week of a long event. The limit on the opponent's wins removes most of the second kind.
- **The time on court.** Four wins in straight sets tire a player less than four in deciding sets. The replay doesn't carry the games of each set.
- **The local date.** The week uses the UTC date, so a Sunday night final in the Americas can fall on Monday. It then counts as the player's first match of the new week.
- **Pinnacle in every year.** It has no prices in 2009 and few in 2026, so 118 bets are at bet365's price.

## Literature

No new issue was opened. The pages in `docs/literature/` that this thesis cites are already reviewed, and the unattended run made no search.
