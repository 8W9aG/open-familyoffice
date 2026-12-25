# Fade the ATP player who won at least four matches the week before

Draw `draw-1225151943`: an explore draw for a weekly strategy in the sports betting market. This thesis was written before any test on prices. It is this registry's first strategy on tennis. The ATP tour runs in weeks: most tournaments start on a Monday and end on a Sunday. So the rule's clock is the calendar week.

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
