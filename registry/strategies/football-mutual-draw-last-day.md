# Back the draw on the last day when a draw keeps both teams up

A new unit, drawn as `draw-1211173336`: an explore draw in sports betting, at a monthly horizon (#610). It is the first trial of its own family.

## The claim

On the last day of a league season, two teams that can both still be relegated sometimes meet in a match where a draw keeps both of them up for certain. In such a match, the draw comes in more often than its best pre-match price implies. Backing the draw at the best price returns more than 0 per unit staked.

## The mechanism

A draw that saves both teams is the outcome both of them can accept. Neither team needs to take a risk to win, and a goal for one side puts the other side in danger again. So both teams have a reason to keep the score level late in the match, with no agreement between them. With an agreement, the draw is the easiest result to arrange, because neither club loses anything. László Csató's work on last-round matches in tournaments (arXiv:2206.03961) shows how a rule can make one result good for both teams, and the 1898 test match between Stoke and Burnley is the classic case of a 0–0 that promoted both.

A bookmaker that prices the match from the teams' form and ratings prices the draw at a normal rate, near 27%. If the bookmakers price the shared interest only in part, the draw is too long. The people who lose to the rule are the bettors who back either team to win.

The market may already know. These matches are easy to see from the table, and a bookmaker may cut the draw price or take the match off. That is the risk to the thesis, and the test measures it.

## The sources

- Elaad, G., Kantor, J. and Krumer, A. (2018), "Corruption and Sensitive Soccer Games: Cross-Country Evidence", Journal of Law, Economics, and Organization 34(3), 364 to 394. Their sample is 827 last-day matches from 2001 to 2013. They study the case where one team needs a result and the other has nothing at stake. This rule takes their table and their test of danger, from `football-relegation-sensitive-games`, but bets a case they do not study: both teams in danger, and a draw enough for both. The paper is not this rule's source, so the spec gives no `source` and no split date.
- Csató, L., "Collusion in last-round games" (arXiv:2206.03961), on tie-breaking rules that make one last-round result good for two teams. It studies tournament groups, not leagues, and gives no betting test. It is background only.
- No source states this rule with betting odds. So no sample end or publication date is given, and the whole span is in sample.

## What the dependency graph says

Nothing. The football divisions have no daily bars, so the graph has no edges into them (`docs/tickers/D1.md`, section 4). The rule uses no edge.

## The exact rule

- Tickers: E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2 and P1 from football-data.co.uk, on pre-closing odds. G1 is left out, because its play-off format since 2019/20 doesn't decide relegation on the table's last day.
- The table: before each match date, the rule builds the division's table for the season from the season's earlier results, as `football-relegation-sensitive-games` does. A win gets 3 points and a draw 1 point. Point deductions aren't in the data. The number of teams `n` is the number of teams seen in the season, and each team plays `2(n − 1)` matches.
- The match: it is the last match of the season for both teams.
- Both in danger: each team can still finish in the bottom `R` places, and can still finish above them. A level total counts as possible both ways, because the rule doesn't apply the tie-breaks.
- A draw is enough for both: for each team X, with Y its opponent, a draw gives X its points plus 1. The teams that can reach that total or more are each other team whose highest total (its points and a win in each match left) reaches it, and Y if Y's points plus 1 reach it. Fewer than `n − R` such teams means that X stays up for certain with a draw. The test must hold for both teams.
- Bet: one unit, 1% of the bankroll, on the draw, at the best pre-match price among the individual bookmakers in football-data's files (not the `Avg` or `Max` summaries, and not the Betfair exchange).
- Relegated places `R` (a play-off place counts as a place in which a team can go down):
  - E0: 3. E1: 3. E2: 4. E3: 2.
  - D1: 3 (two directly and the 16th in a play-off from 2008/09; three directly before). D2: 3.
  - I1: 3, and 4 in an 18-team season. I2: 4, and 3 in the 19-team season.
  - SP1: 3. SP2: 4. F2: 3.
  - P1: 3 in an 18-team season, and 2 in a 16-team season.
- Parameters: `rounds_left: 1`, the `R` values above, and `unit_stake: 0.01`. Nothing is fitted.

## The result expected, and what refutes it

The rule should find a few matches a season across the twelve divisions, perhaps 50 to 100 bets from 2000 to 2026. The thesis expects the draw to come in well above its implied rate, so that the return per unit staked is above 0, and the record's verdict is better than rejected.

The thesis is refuted if the draws come in at or below their implied rate, or if the return per unit staked is at or below 0. With so few bets, a positive return within one standard error of 0 is not support either.
