# Back the opponent of an AFL team that comes back from a bye

Draw `draw-0102160304`: an explore draw for a daily strategy in the sports betting market. This thesis was written before any test on prices or results. The rule's clock is the day: on each match date it reads how long ago each team last played.

## In brief

- **Claim:** Bettors overrate the rest that a bye gives an AFL team, so its opponent is priced too long at the open.
- **Rule:** Back a team with at most 10 days since its last match against one with at least 11.
- **Result:** Sharpe +0.03 and +1.9% a year, against bills' +1.8% a year, from 2013 to 2026, with a drawdown of 11.6%; rejected.

## The claim

Bettors overrate the rest that a bye gives an AFL team. So its opponent, which played in a normal week, is priced too long at the open. A bet on that opponent returns more than 0 per unit staked.

## The mechanism

Each AFL team has a week off in the middle of the season, and the better teams can have one in the finals. The week off helps sore players. It also breaks the weekly cycle of matches, and training doesn't copy a match. The team can start its first match back slowly.

The rest is easy to see, and the news names it as an advantage. The lost rhythm is harder to see. If bettors count the first and leave out the second, they back the team off the bye, and its opponent is priced too long. Those bettors lose to the rule.

The counter-claim is strong for four reasons:

- The fixture is public for months, and a bookmaker can measure the effect of byes as easily as this rule does.
- Rest may be a real help that the odds leave out. Then the rule takes the wrong side.
- The bookmaker's margin of about 4.3% at the open must be beaten first.
- `atp-layoff-return-fade` made the same kind of claim for tennis players, and was rejected.

## The sources

- `docs/literature/football-betting-efficiency.md` (Angelini and De Angelis, 2019): most football leagues are close to efficient at mean odds, which supports the counter-claim.
- `docs/literature/betting-returns-accuracy.md` (Wunderlich and Memmert, 2020): returns on a small number of bets say little.
- The rule is this unit's own. No source gives it, so the spec has no `source`, and the backtest is not split at a date. The run was unattended, so no web search was made. The statements on rhythm, the news and bettors are general knowledge, not cited findings.

**What was known before.** Six rules on AFL matches were tested, and all were rejected. Three of them are the family of `afl-short-break-fade`. It backs a team with 7 to 10 days of rest against one with at most 6. Its thesis left out every team from a bye as "a separate question". So none of its bets is a bet here. The claims differ too: that family says that a short break hurts, and this rule says that a long one doesn't help as much as the odds say. This rule starts its own family. The prior is low.

**The dependency graph.** AFL has no ticker report in `docs/tickers/`, and a match table is not a price series, so the thesis uses no graph edge.

## The exact rule

- Ticker: AFL. The results are AFL Tables', and the prices are aussportsbetting's.
- Break: for each team, the days from its last match of the same season to this one, finals included. A team's first match of a season has no break, and is not bet.
- Team off a bye: a break of at least `bye_min: 11` days.
- Opponent: a break of at most `played_max: 10` days. When both teams come from a bye, or neither does, there is no bet.
- Bet: one unit, 1% of the bankroll, on the opponent to win, home or away (`unit_stake: 0.01`).
- Price: the bookmaker's opening head-to-head price, which is Pinnacle's before 2 April 2018 and bet365's from that day. Prices start on 22 March 2013. A dead heat pays half the stake at the price.
- Forecast for the scoring checks: the same opening prices, as probabilities scaled to sum to 1.
- Benchmark: cash.
- No other value of any parameter is run.

**What was seen before the choice.** I counted the fixtures by their dates, and read no result and no price. From 22 March 2013 to 26 September 2026, 243 matches have one team off a bye and an opponent with at most 10 days: 211 in the regular season and 32 in the finals. In 71 of them the opponent has a break of at most 6 days. I kept those matches, because leaving them out would take away 29% of a small sample.

## The result expected, and what refutes it

Expected: about 243 bets, or 17 a season, and a return per unit staked above 0. At prices near 2, the standard error of the return should be 6 to 8 points. So only a very large edge can pass, and a rejection will not show that the effect is absent.

The claim is refuted if the return per unit staked is at or below 0, or if the deflated Sharpe ratio is below the harness's level.

**One check fixed now.** The bets are split once outside the harness, by the opponent's break: at most 6 days, and 7 to 10 days. An opponent on a short break is tired, and the gap in rest is what bettors see. If they overrate that gap, the first group must return more than the second. If the first group returns less, tiredness is the better account.

## The result

Rejected. Run on 2013-03-22 to 2026-09-26, 1,293 match dates, with 243 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | +1.2%, standard error 8.2 points | Price-matched random bets: -5.2%, p = 0.20; the favourite: -4.4% |
| Mean bookmaker margin | 4.3% | — |
| Mean closing line value | -7.6% | Every opening price, both sides: -5.8% (`afl-conversion-luck`) |
| Bets that beat the closing price | 25.9% | — |
| Bankroll Sharpe ratio | +0.03 | — |
| Return a year | +1.9% | Bills: +1.8% |
| Max drawdown | -11.6% | Cap: 50% |
| Deflated Sharpe ratio | 0.55 | Level 0.95, over 1 trial |

The return a year, the Sharpe ratio and the drawdown are net of the bookmaker's margin and before UK tax.

- **The claim is refuted by the rule set before the test.** The return is above 0, but the deflated Sharpe ratio is 0.55, below 0.95. The return is about a seventh of one standard error above 0. So the data can't rule out a real edge or a real loss of several percent.
- **The opening price was close to right.** The backed teams won 51.9% of the matches, with a dead heat as half a win. The opening prices, scaled to sum to 1, gave them 49.2%. The gap is 2.6 points, with a standard error of 2.9.
- **Later money went against the bets.** The closing line value is 1.8 points below that of every opening price. So the backed team's price tended to get longer after the open. If bettors overrated the bye, the close holds more of that error, not less. The simpler account is that the bets hold no information.
- **A few bets make the profit.** Without the five largest wins, at odds of 4.6 to 9.1, the return is -9.9%.
- **The last three seasons lost.** The return per unit was -13.9% in 2024, -32.3% in 2025 and -24.0% in 2026. Seven of the 14 seasons were above 0.

**The check fixed before the test.** The bets were split outside the harness, at the same opening prices.

| The opponent's break | Bets | Return per unit staked | Its chance at the opening price | Its share of wins |
| --- | --- | --- | --- | --- |
| At most 6 days | 71 | -5.1% ± 15.3 | 49.2% | 47.9% |
| 7 to 10 days | 172 | +3.8% ± 9.8 | 49.3% | 53.5% |

The mechanism needs the first group to return more, and it returned less. So the check goes against the thesis. The gap is 8.9 points, with a standard error of about 18, so it doesn't show that tiredness is the cause either.

**Splits read after the test.** No rule was changed for them, and each is a hint at most.

| Bets | Number | Return per unit staked |
| --- | --- | --- |
| Regular season | 211 | +1.8% ± 9.0 |
| Finals | 32 | -3.0% ± 20.3 |
| The backed team is at home | 130 | +6.7% ± 10.4 |
| The backed team is away | 113 | -5.2% ± 13.1 |
| Opening odds below 2 | 118 | +10.2% ± 6.1 |
| Opening odds of 2 or more | 125 | -7.3% ± 14.9 |

The thesis did not hold.

## What it did without

- **A large sample.** The league gives about 17 such matches a season. At this standard error, only a true return of about 16% per unit would stand out at two standard errors.
- **Line-ups.** Players often come back from injury after a bye. The match rows have no team lists, so the rule can't separate a rested team from a stronger one.
- **The kind of break.** The rule reads dates only. It can't tell a planned bye from a moved match, or from the week off that a team wins in the finals.
- **The time of the opening price.** The sheet gives none. The fixture was public, so the bye was known whenever the price opened.
- **More than one bookmaker.** Each match has one bookmaker's opening price, so the rule can't take the best of several.
- **A live test.** The terms of aussportsbetting's file say that no wagering decision may rest on it. The unit stays prelive.

## Literature

No new issue was opened. The pages in `docs/literature/` that this thesis cites are already reviewed, and the unattended run made no search.
