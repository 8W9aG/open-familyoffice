# Back each month the AFL team that lost more of its close matches

Draw `draw-0102163624`: an explore draw for a monthly strategy in the sports betting market. This thesis was written before any test on prices. The rule's clock is the calendar month: it makes each team's record at the start of a month, and the record holds until the next.

## In brief

- **Claim:** An AFL team's record in close matches is mostly luck, but bettors read it as strength, so its opponent is priced too long.
- **Rule:** Each month, back the team with fewer net close wins over twelve months, when the two teams differ by at least 3.
- **Result:** Sharpe -0.27 and -2.4% a year, against bills' +1.8% a year, from 2013 to 2026, with a drawdown of 43%; rejected.

## The claim

An AFL team's record in close matches is mostly luck, and bettors read it as strength. So when one team has won many more of its close matches than its opponent, the opponent is priced too long at the open. A bet on that opponent returns more than 0 per unit staked.

## The mechanism

About a quarter of AFL matches end within 12 points, which is two goals. The standard deviation of a match's margin is about 26 to 45 points, by how it is measured. So one kick, one free kick or one bounce can decide a close match. A win by 1 point and a loss by 1 point say almost the same about a team. But the ladder gives 4 points for the first and none for the second, and the news calls one team a finisher and the other a side that can't close out a match.

A bettor who reads the ladder then rates the first team too high. Its luck doesn't carry on, so its price is too short, and its opponent's price is too long. The ones who lose to the rule are the bettors who back the team with the close wins.

The counter-claim is strong for four reasons:

- Margins are free and public. The AFL's own ladder separates teams on equal points by percentage, which is points scored over points conceded. So even a casual bettor sees part of the truth.
- A bookmaker's rating model is likely to use margins, and then it gives a close win little weight already.
- Winning close matches may be partly a skill, such as fitness or calm late in a match.
- The bookmaker's margin of about 4.3% at the open must be beaten first.

## The sources

- `docs/literature/football-betting-efficiency.md` (Angelini and De Angelis, 2019): most football leagues are close to efficient at mean odds, which supports the counter-claim.
- `docs/literature/betting-returns-accuracy.md` (Wunderlich and Memmert, 2020): returns on a small number of bets say little.
- The rule is this unit's own. No source gives it, so the spec has no `source`, and the backtest is not split at a date. The run was unattended, so no web search was made. The statements on bettors, the news and the ladder are general knowledge, not cited findings.

**What was known before.** Seven rules on AFL matches were tested, and all were rejected. Two are close to this one:

- `afl-conversion-luck` backs the team whose last five margins were hurt by conversion. It asks whether the margin overstates a team. This rule takes the margin as the truth, and asks whether the wins overstate it. A team can have luck of one kind without the other. That rule returned +1.8% a unit, with a standard error of 5.4 points.
- `afl-weekly-rating-value` bets on a rating made from margins. It bets wherever the rating and the price differ, for any reason, and lost. This rule bets on one named reason only.

In football, `football-goal-difference-table` backed the team with the better goal difference and the fewer points, and was rejected. So the prior is low. The claim differs from each of these, so this rule starts its own family.

**The dependency graph.** AFL has no ticker report in `docs/tickers/`, and a match table is not a price series, so the thesis uses no graph edge.

## The exact rule

- Ticker: AFL. The results are AFL Tables', and the prices are aussportsbetting's.
- Close match: a match won by 1 to 12 points (`close_max: 12`). A drawn match is not a win or a loss.
- Record: a team's close wins less its close losses, over the 12 calendar months before the month (`window: 12`), finals included. So the record at the start of a season reads the season before. A team with fewer than 15 matches in those months has no record (`min_matches: 15`).
- The clock: the records are made on the first match date of each calendar month, from matches of earlier months only. They hold for the whole month.
- Bet: when both teams have a record and the two differ by at least 3 (`min_gap: 3`), one unit, 1% of the bankroll, on the team with the lower record to win, home or away (`unit_stake: 0.01`).
- Price: the bookmaker's opening head-to-head price, which is Pinnacle's before 2 April 2018 and bet365's from that day. Prices start on 22 March 2013. A dead heat pays half the stake at the price.
- Forecast for the scoring checks: the same opening prices, as probabilities scaled to sum to 1.
- Benchmark: cash.
- No other value of any parameter is run on prices.

**What was seen before the choice.** I counted the fixtures that the rule selects, for a close margin of 6 or 12 points and a gap of 2 to 5. I read no price, and no result of a selected match. From 22 March 2013 to 26 September 2026, the values above select 1,293 matches, or about 95 a season. The season of 2020 gives only 11, because its break leaves most teams with fewer than 15 matches. I chose two goals as the plain meaning of a close match, and the gap of 3 as the widest one that keeps more than 1,000 bets.

## The result expected, and what refutes it

Expected: about 1,290 bets, and a return per unit staked above 0. At prices near 2, the standard error of the return should be 3 to 5 points. So a true edge of a few percent can't pass alone.

The claim is refuted if the return per unit staked is at or below 0, or if the deflated Sharpe ratio is below the harness's level. If the return is below 0 but better than random bets at the same prices, then close-match luck is mispriced by less than the bookmaker's margin.

**One check fixed now.** The bets are split once outside the harness, by the two teams' mean margin over the same 12 months. In the first group, the backed team has the better mean margin, so the ladder and the margins disagree. In the second group it has the worse one, or the same. If bettors read wins and leave out margins, the first group must return more than the second. If it returns less, the prices already hold the margins.

## The result

Rejected. Run on 2013-03-22 to 2026-09-26, 1,293 match dates, with 1,293 bets. The two counts are equal by chance.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -3.6%, standard error 3.5 points | Price-matched random bets: -5.6%, p = 0.25; the favourite: -4.4% |
| Mean bookmaker margin | 4.3% | — |
| Mean closing line value | -5.5% | Every opening price, both sides: -5.8% (`afl-conversion-luck`) |
| Bets that beat the closing price | 34.6% | — |
| Bankroll Sharpe ratio | -0.27 | — |
| Return a year | -2.4% | Bills: +1.8% |
| Max drawdown | -43.0% | Cap: 50% |
| Deflated Sharpe ratio | 0.16 | Level 0.95, over 1 trial |

The return a year, the Sharpe ratio and the drawdown are net of the bookmaker's margin and before UK tax.

- **The claim is refuted by both rules set before the test.** The return per unit staked is below 0, and the deflated Sharpe ratio is below 0.95.
- **The opening price was close to right.** The backed teams won 45.4% of the matches, with a dead heat as half a win. The opening prices, scaled to sum to 1, gave them 44.7%. The gap is 0.8 points, with a standard error of 1.3.
- **There is no sign of a smaller edge under the margin.** The rule did 2.0 points better than random bets at the same prices, and chance alone does that in one run of four.
- **Later money did not favour the bets.** Their closing line value is about that of every opening price, so the close does not say that the open overrated close wins.
- **Most seasons lost.** The return was above 0 in 5 of the 14 seasons, and below 0 in each season from 2022.

**The check fixed before the test.** The bets were split outside the harness, by the two teams' mean margin over the same 12 months.

| The backed team's mean margin | Bets | Return per unit staked | Its chance at the opening price | Its share of wins |
| --- | --- | --- | --- | --- |
| Better than its opponent's | 566 | -2.4% ± 3.6 | 61.0% | 61.4% |
| Worse, or the same | 727 | -4.5% ± 5.6 | 31.9% | 33.0% |

The mechanism needs the first group to return more, and it did, by 2.1 points. The standard error of that gap is about 6.7, so it is no evidence. Both groups lost money. The prices tell more. Where the margins and the close wins disagree, the market made the team with the better margins the favourite, at 61.0%, and it won 61.4%. So the price already looks past the close wins.

**Splits read after the test.** No rule was changed for them, and each is a hint at most.

| Bets | Number | Return per unit staked |
| --- | --- | --- |
| March and April | 344 | +2.1% ± 7.0 |
| From May on | 949 | -5.6% ± 4.1 |
| Records 3 or 4 apart | 759 | -0.8% ± 4.5 |
| Records 5 or more apart | 534 | -7.6% ± 5.7 |
| The backed team is at home | 656 | +3.0% ± 4.8 |
| The backed team is away | 637 | -10.4% ± 5.2 |
| Opening odds below 2 | 534 | -8.2% ± 3.1 |
| Opening odds of 2 or more | 759 | -0.3% ± 5.6 |

A wider gap in luck should give a larger edge, and it gave a larger loss. That also goes against the mechanism, inside chance.

The thesis did not hold.

## What it did without

- **A larger sample.** At this standard error, only a true return of about 7% per unit would stand out at two standard errors. So the test can't rule out a small mispricing that the margin hides.
- **The state of a close match.** The rule reads the final margin only. A team that led by 40 points and won by 5 counts the same as one that kicked the last goal after the siren.
- **More than one bookmaker.** Each match has one bookmaker's opening price, so the rule can't take the best of several. Timed prices from several bookmakers are under `wanted` in the spec.
- **The time of the opening price.** The sheet gives none. The records use only earlier months, so only the prices of a month's first round can have opened before the last match that a record reads.
- **A live test.** The terms of aussportsbetting's file say that no wagering decision may rest on it. The unit stays prelive.

## Literature

No new issue was opened. The pages in `docs/literature/` that this thesis cites are already reviewed, and the unattended run made no search.
