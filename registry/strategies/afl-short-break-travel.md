# Back the rested AFL team when the team on a short break has also flown between states

Draw `draw-1225011511`: a revise draw for a daily strategy in the sports betting market. It revises `afl-short-break-fade`, which was rejected. This thesis was written before any test of the new rule. The rule runs on each match date, and reads only the dates and the teams of earlier matches.

## The claim

An AFL team on a break of 6 days or fewer pays for it mostly when a flight between states takes part of that break. The odds treat all short breaks much the same. So backing a rested team against a team that is on a short break and has flown returns more than 0 per unit staked at the opening price.

## What failed before, and what changes

`afl-short-break-fade` backed the rested team in every such match. It returned -0.6% per unit staked over 789 bets, with a standard error of 4.7 points. Random bets at the same prices returned -5.4%. So any mispricing was smaller than the margin. Its drawdown was 60%, over the cap of 50%. Its write-up named travel as the first thing that it did without.

This revision makes two changes:

- **It bets only when the tired team has flown.** A short break after a match in the same city, before another one there, costs a day of training. With a flight, it costs that day and a day of travel. If the effect sits in these matches, the first rule diluted it.
- **It stakes 1% of the bankroll, not 2%.** The first write-up found that its reason for 2% was wrong. The stake does not change the return per unit staked. It makes the drawdown smaller.

## The mechanism

The normal cycle in the AFL is a match a week, with some days of recovery and then training. A team that plays away in another state flies out before the match and flies home after it. When the next match is 6 days later or sooner, the travel falls on the days that the team needs for recovery. The same holds when the next match is itself in another state, because the team must leave a day early.

The league sets the fixture, so the breaks and the flights are not a sign of a team's strength. The ones who lose to the rule are the bettors who back the tired team at a price that allows for the home ground and for the break, but not for the two together.

The counter-claim is strong for three reasons:

- The fixture is public weeks before, and a bookmaker can price both facts.
- The home advantage in the odds already holds the cost of the flight to this match. Only the cost beyond that is left for the rule.
- A smaller sample makes the test weaker than the first one, and a filter on a rejected rule can win by luck. The deflated Sharpe ratio counts both trials.

## The sources

- `afl-short-break-fade` in this registry: the rule revised here. Its test used the same matches, so this test is not out of sample.
- `docs/literature/football-betting-efficiency.md` (Angelini and De Angelis, 2019): most football leagues are close to efficient at mean odds. A rule against the market needs a reason, which the mechanism gives.
- The rule is this unit's own. No source gives it, so the spec has no `source`, and the backtest is not split at a date. No web search was made, because the run was unattended. The statements on recovery and travel are general knowledge, not cited findings.

**The dependency graph.** AFL has no ticker report in `docs/tickers/`, and match tables are not price series, so the thesis uses no graph edge.

## The exact rule

- Ticker: AFL. The results are AFL Tables', and the prices are aussportsbetting's.
- Rest: for each team, the days from its last match of the same season to this match, finals included. A team's first match of a season has no rest, and is not bet.
- Tired team: rest of at most `tired_max: 6` days. Rested team: rest from `rested_min: 7` to `rested_max: 10` days. Both are as in the first rule.
- Flight: a team flies for a match when it is the away team and its opponent comes from another state. The states are those of `afl-weekly-rating-value`: a team that is not from South Australia, Western Australia, Queensland or New South Wales is from Victoria.
- Bet: one unit, 1% of the bankroll, on the rested team to win, home or away, when the tired team flies for this match or flew for its last one. There is no other bet.
- Price: the bookmaker's opening head-to-head price, which is Pinnacle's before 2 April 2018 and bet365's from that day. Prices start on 22 March 2013. A dead heat pays half the stake at the price.
- Forecast for the scoring checks: the same opening prices, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `tired_max: 6`, `rested_min: 7`, `rested_max: 10`, `unit_stake: 0.01`. No other value is run.

**What was seen before the choice.** Two things:

- The first rule's write-up splits its bets by the ground: +0.7% per unit staked with the rested team at home, and -2.0% with it away. A flight for this match needs the rested team at home, so that split is a hint that favours this rule. It was read before this rule was chosen.
- The dates and the teams were counted, with no result and no price. Of the 790 matches of the first rule, the tired team flew in 479: for this match in 245, for its last match in 259, and for both in 25. A stricter rule, in which the tired team must have flown more often than the rested team, leaves 172. That is too few to test, so the rule ignores the rested team's flights.

## The result expected, and what refutes it

Expected: about 35 bets a season, a return per unit staked above 0, and a mean closing line value above that of every opening price, -5.8%.

The claim is refuted if the return per unit staked is at or below 0, or if the deflated Sharpe ratio is below the harness's level. With about 479 bets, the standard error of the return is about 6 points, so only a very large edge can pass.

**One check fixed now.** The first rule's other bets, about 310 in which the tired team did not fly, are scored outside the harness at the same prices. The mechanism says that they return less than this rule's bets. If they return as much or more, the flight is not what matters, whatever this rule returns.
