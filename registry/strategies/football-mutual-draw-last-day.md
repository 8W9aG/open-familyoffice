# Back the draw on the last day when a draw keeps both teams up

A new unit, drawn as `draw-1211173336`: an explore draw in sports betting, at a monthly horizon (#610). It is the first trial of its own family.

## In brief

- **Claim:** On the last day, a draw that keeps two teams in danger both up comes in more often than its best price says.
- **Rule:** When both teams play their last match, both can still go down, and a draw saves both, back the draw at the best price.
- **Result:** Sharpe -0.39 and +1.7% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 1.5%; rejected.

## The claim

On the last day of a league season, two teams that can both still be relegated sometimes meet in a match where a draw keeps both of them up for certain. In such a match, the draw comes in more often than its best pre-match price implies. Backing the draw at the best price returns more than 0 per unit staked.

## The mechanism

A draw that saves both teams is the outcome both of them can accept. Neither team needs to take a risk to win, and a goal for one side puts the other side in danger again. So both teams have a reason to keep the score level late in the match, with no agreement between them. With an agreement, the draw is the easiest result to arrange, because neither club loses anything. Csató (2025) shows how a tie-breaking rule can make one last-round result good for both teams in a four-team group, and the 1898 test match between Stoke and Burnley is the classic case of a 0–0 that promoted both.

A bookmaker that prices the match from the teams' form and ratings prices the draw at a normal rate, near 27%. If the bookmakers price the shared interest only in part, the draw is too long. The people who lose to the rule are the bettors who back either team to win.

The market may already know. These matches are easy to see from the table, and a bookmaker may cut the draw price or take the match off. That is the risk to the thesis, and the test measures it.

## The sources

- Elaad, G., Kantor, J. and Krumer, A. (2018), "Corruption and Sensitive Soccer Games: Cross-Country Evidence", Journal of Law, Economics, and Organization 34(3), 364 to 394. Their sample is 827 last-day matches from 2001 to 2013. They study the case where one team needs a result and the other has nothing at stake. This rule takes their table and their test of danger, from `football-relegation-sensitive-games`, but bets a case they do not study: both teams in danger, and a draw enough for both. The paper is not this rule's source, so the spec gives no `source` and no split date.
- Csató, L. (2025), "On head-to-head results as tie-breaker and consequent opportunities for collusion", IMA Journal of Management Mathematics 36(2), 215 to 230, doi:10.1093/imaman/dpae016 (arXiv:2206.03961, first version 8 June 2022). Crossref finds no retraction. It simulates four-team groups based on the 2024 European Championship, not leagues, and uses no betting odds. It is background only.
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

## The test

`uv run python scripts/backtest.py football-mutual-draw-last-day`, on the twelve divisions' football-data files from 2000 to May 2026. The record is `backtests/football-mutual-draw-last-day.json`.

## The result

The rule is rejected, and the thesis is not supported. The test is too small to refute it either.

- **Few matches.** In 26 years and twelve divisions, the rule found 4 matches with prices. The thesis expected 50 to 100. Matches with both teams in danger on the last day are common, but a draw saves both of them for certain in few of them. The test of "for certain" is strict, because it counts each other team's win in its last match, and it ignores goal difference.
- **The bets.** Each bet lost, so the return is −100% per unit staked:

  | Date | Division | Match | Draw price | Result |
  | --- | --- | --- | --- | --- |
  | 2003-05-25 | D2 | Ahlen v Oberhausen | 2.50 (B365) | not a draw |
  | 2016-05-14 | D1 | Augsburg v Hamburg | 3.70 (PS) | not a draw |
  | 2017-05-21 | D2 | Fortuna Düsseldorf v Erzgebirge Aue | 1.80 (IW) | not a draw |
  | 2022-05-22 | SP1 | Elche v Getafe | 3.00 (IW) | not a draw |

- **The market knew.** The best draw prices imply a mean chance of about 0.39, against about 0.27 for a usual draw. In two of the four matches, the best draw price was 2.50 or less. So the bookmakers saw the shared interest and cut the draw price before the rule could bet it. That is the risk that the thesis named. The mean closing line value was −3.4%, so the price moved further against the bets before kick-off.
- **The record.** With 4 bets of 1% each, the bankroll held bills almost all the time. So it earned +1.7% a year against bills' +1.9%, with a drawdown of 1.5%. The Sharpe ratio of −0.39 measures the small gap to bills, not a strategy.

## What the unit had to do without

- **The true table.** Point deductions, goal difference and the tie-breaks are not in the data. With them, the rule could find more matches in which a draw is enough, and it would drop false ones.
- **The play-off places.** One value of `R` stands for each division in every season, also where the number of places changed.
- **Exchange prices.** Pre-match prices from bookmakers show that the draw was cut. Exchange prices before kick-off would show how far the market moved, and give a price with no bookmaker margin.

## Literature

- Elaad, Kantor and Krumer (2018) is open as #1499.
- Csató (2025) is opened as #2718.
