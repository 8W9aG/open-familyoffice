# Back each month the AFL team that lost more of its close matches

Draw `draw-0102163624`: an explore draw for a monthly strategy in the sports betting market. This thesis was written before any test on prices. The rule's clock is the calendar month: it makes each team's record at the start of a month, and the record holds until the next.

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
