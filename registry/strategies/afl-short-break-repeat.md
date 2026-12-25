# Back the rested AFL team when the team on a short break has had another one just before

Draw `draw-1225205217`: a revise draw for a daily strategy in the sports betting market. It revises `afl-short-break-fade`, which was rejected. This thesis was written before any test of the new rule. The rule runs on each match date, and reads only the dates of earlier matches.

## In brief

- **Claim:** A second short break close to the first costs an AFL team more than the odds say, because fatigue adds up.
- **Rule:** Back a team with 7 to 10 days of rest against one with at most 6 whose last two breaks held another short one.
- **Result:** Sharpe +0.33 and +3.6% a year, against bills' +1.8% a year, from 2013 to 2026, with a drawdown of 12%; rejected.

## The claim

An AFL team can recover from one break of 6 days or fewer, but not from two that come close together. The odds look at the break before the match and leave out the ones before it. So backing a rested team against a team on its second short break in three returns more than 0 per unit staked at the opening price.

## What failed before, and what changes

`afl-short-break-fade` backed the rested team against every team on a short break. It returned -0.6% per unit staked over 789 bets, with a standard error of 4.7 points. Random bets at the same prices returned -5.4%. So any mispricing was smaller than the bookmaker's margin of 4.3%. Its drawdown was 60%, over the cap of 50%.

`afl-short-break-travel` kept only the matches in which the tired team had flown. It returned +7.2% over 478 bets, with a standard error of 6.5 points, and one season made the profit. It was rejected too.

This revision goes back to the first rule and makes two changes:

- **It bets only when the short break is a repeat.** The tired team must also have had a short break in one of the two breaks before this one. If fatigue adds up, the first rule diluted it with teams that had one short week after normal ones. The flights of the second rule play no part.
- **It stakes 1% of the bankroll, not 2%,** as the second rule does. The stake does not change the return per unit staked. It makes the drawdown smaller.

## The mechanism

The normal cycle in the AFL is a match a week. A team on one short break can leave out a training session and still recover. A second short break comes before the lost recovery is made up, so soreness and small injuries carry over. The coach must also rest players or play them tired.

The league sets the fixture, so a run of short breaks is not a sign of a team's strength. The break before a match is easy to see, and the news names it. The breaks before that one need a look back through the fixture. The ones who lose to the rule are the bettors who back the tired team at a price that allows for this week's break only.

The counter-claim is strong for three reasons:

- The fixture is public weeks before, and a bookmaker can count short breaks as easily as this rule does.
- Teams change their line-ups in a run of short breaks, so the cost may be small.
- It is the third rule on the same matches, and a filter on a rejected rule can win by luck. The deflated Sharpe ratio counts all three trials.

## The sources

- `afl-short-break-fade` and `afl-short-break-travel` in this registry: the rule revised here, and its first revision. Their tests used the same matches, so this test is not out of sample.
- `docs/literature/football-betting-efficiency.md` (Angelini and De Angelis, 2019): most football leagues are close to efficient at mean odds. A rule against the market needs a reason, which the mechanism gives.
- The rule is this unit's own. No source gives it, so the spec has no `source`, and the backtest is not split at a date. No web search was made, because the run was unattended. The statements on recovery and on the news are general knowledge, not cited findings.

**The dependency graph.** AFL has no ticker report in `docs/tickers/`, and match tables are not price series, so the thesis uses no graph edge.

## The exact rule

- Ticker: AFL. The results are AFL Tables', and the prices are aussportsbetting's.
- Break: for each team, the days from one match to its next in the same season, finals included. A team's first match of a season has no break before it, and is not bet.
- Tired team: a break of at most `tired_max: 6` days before this match. Rested team: a break from `rested_min: 7` to `rested_max: 10` days. Both are as in the first rule.
- Repeat: of the tired team's `lookback: 2` breaks before this one, at least one was also of at most 6 days. When the season has given it fewer earlier breaks, the rule reads those that there are.
- Bet: one unit, 1% of the bankroll, on the rested team to win, home or away, when the tired team's break is a repeat. There is no other bet. The rested team's own earlier breaks are ignored.
- Price: the bookmaker's opening head-to-head price, which is Pinnacle's before 2 April 2018 and bet365's from that day. Prices start on 22 March 2013. A dead heat pays half the stake at the price.
- Forecast for the scoring checks: the same opening prices, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `tired_max: 6`, `rested_min: 7`, `rested_max: 10`, `lookback: 2`, `unit_stake: 0.01`. No other value is run.

**What was seen before the choice.** The write-ups of the two earlier rules were read, with their splits. None of the splits is by earlier breaks. The dates alone were then counted, with no result and no price. Of the 790 matches of the first rule, this rule keeps 297, with the rested team at home in 156. These other filters were counted too:

| Filter on the tired team | Matches |
| --- | --- |
| The break just before was short too | 86 |
| At least 1 of the 3 breaks before was short | 429 |
| Its last 3 breaks were at least 2 days shorter in total than the rested team's | 121 |
| It had played at least 8, 10, 12 or 14 matches in the season | 509, 441, 372, 316 |

The first and the third leave too few matches to test. The second reaches back about a month, when most of the fatigue should be gone. The last one is a different claim, about the length of the season.

## The result expected, and what refutes it

Expected: about 21 bets a season, a return per unit staked above 0, and a mean closing line value above that of every opening price, -5.8%.

The claim is refuted if the return per unit staked is at or below 0, or if the deflated Sharpe ratio is below the harness's level. With about 297 bets, the standard error of the return is about 7 to 8 points, so only a very large edge can pass.

**One check fixed now.** The first rule's other bets, about 493 in which the short break was not a repeat, are scored outside the harness at the same prices. The mechanism says that they return less than this rule's bets. If they return as much or more, fatigue that adds up is not what matters, whatever this rule returns.

## The result

Rejected. Run on 2013-03-22 to 2026-09-26, 1,293 match dates, with 297 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | +8.6%, standard error 6.9 points | Price-matched random bets: -5.6%, p = 0.017; the favourite: -4.4% |
| Mean bookmaker margin | 4.3% | — |
| Mean closing line value | -4.6% | Every opening price, both sides: -5.8% (`afl-conversion-luck`) |
| Bets that beat the closing price | 33.3% | — |
| Bankroll Sharpe ratio | +0.33 | `afl-short-break-fade`: -0.04; `afl-short-break-travel`: +0.30 |
| Return a year | +3.6% | Bills: +1.8% |
| Max drawdown | -12.0% | Cap: 50% |
| Deflated Sharpe ratio | 0.73 | Level 0.95, over 3 trials |

The return a year, the Sharpe ratio and the drawdown are net of the bookmaker's margin and before UK tax.

- **The claim is refuted by the rule set before the test.** The return is above 0, but the deflated Sharpe ratio is 0.73, below 0.95. The return is 1.2 standard errors above 0.
- **A few bets make the profit.** Without the five largest wins, at odds of 4.5 to 8.0, the return is +0.5%. Without the 2014 season, it is +3.4%.
- **The last two seasons lost.** The return per unit was -32.8% in 2025 and -20.6% in 2026. Nine of the 14 seasons were above 0.
- **The closing price agrees only a little.** The closing line value is 1.2 points above that of every opening price, and still far below 0.

**The check fixed before the test.** The first rule's other bets were scored outside the harness, at the same opening prices.

| Bets | Number | Rested team's return | Its chance at the opening price | Its share of wins |
| --- | --- | --- | --- | --- |
| The short break is a repeat (this rule) | 297 | +8.6% ± 6.9 | 51.3% | 57.2% |
| The short break is not a repeat | 492 | -6.2% ± 6.2 | 52.5% | 50.4% |

The gap is 14.7 points, with a standard error of 9.3. Its sign is the one that the mechanism names, so this check does not count against the thesis. At 1.6 standard errors, it does not show the effect either.

**Splits read after the test.** No rule was changed for them, and each is a hint at most.

| Bets | Number | Return per unit staked |
| --- | --- | --- |
| A repeat, and the tired team flew | 178 | +12.9% ± 8.7 |
| A repeat, with no flight | 119 | +2.2% ± 11.4 |
| Not a repeat, and the tired team flew | 300 | +3.8% ± 9.0 |
| Neither | 192 | -21.7% ± 7.2 |
| Season 2020 only | 30 | +40.7% ± 17.6 |
| Every season but 2020 | 267 | +5.0% ± 7.4 |

- **The two revisions are not two separate findings.** They share 178 bets, which is 60% of this rule's.
- **Most of what both filters do is to leave out one group.** The 192 matches with neither a repeat nor a flight lost 21.7% per unit staked. No mechanism here says why a rested team should do that badly. Luck in one group would make both revisions look better than the first rule.
- **The 2020 season is unusual.** The league played a compressed fixture that year, so short breaks were common for every team.

The thesis did not hold.

## What it did without

- **Line-ups.** A coach can rest players in a run of short breaks. The match rows have no team lists, so the rule can't tell a tired team from a changed one.
- **Independent matches.** All three rules of the family read the same 789 bets. Only new seasons can test this one out of sample, at about 21 bets a season.
- **The rested team's own earlier breaks.** They are ignored, because the stricter rule on both teams left only 121 matches.
- **The time of the opening price.** The sheet gives none. The fixture was public, so the breaks were known whenever the price opened.
- **More than one bookmaker.** Each match has one bookmaker's opening price, so the rule can't take the best of several.
- **A live test.** The terms of aussportsbetting's file say that no wagering decision may rest on it. The unit stays prelive.

## Literature

No new issue was opened. The page in `docs/literature/` that this thesis cites is already reviewed, and the unattended run made no search.
