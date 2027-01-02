# Back the opponent of an AFL team that comes back from a bye

Draw `draw-0102160304`: an explore draw for a daily strategy in the sports betting market. This thesis was written before any test on prices or results. The rule's clock is the day: on each match date it reads how long ago each team last played.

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
