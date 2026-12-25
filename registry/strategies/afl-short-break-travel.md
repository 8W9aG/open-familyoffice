# Back the rested AFL team when the team on a short break has also flown between states

Draw `draw-1225011511`: a revise draw for a daily strategy in the sports betting market. It revises `afl-short-break-fade`, which was rejected. This thesis was written before any test of the new rule. The rule runs on each match date, and reads only the dates and the teams of earlier matches.

## In brief

- **Claim:** A short break costs an AFL team most when a flight between states takes part of it, and the odds leave out part of that.
- **Rule:** Back a team with 7 to 10 days of rest against one with at most 6 that flies for this match or flew for its last.
- **Result:** Sharpe +0.30 and +4.0% a year, against bills' +1.8% a year, from 2013 to 2026, with a drawdown of 17%; rejected.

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

## The result

Rejected. Run on 2013-03-22 to 2026-09-26, 1,293 match dates, with 478 bets. One of the 479 matches has no opening price.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | +7.2%, standard error 6.5 points | Price-matched random bets: -5.3%, p = 0.014; the favourite: -4.4% |
| Mean bookmaker margin | 4.3% | — |
| Mean closing line value | -5.2% | Every opening price, both sides: -5.8% (`afl-conversion-luck`) |
| Bets that beat the closing price | 34.3% | — |
| Bankroll Sharpe ratio | +0.30 | `afl-short-break-fade`: -0.04 |
| Return a year | +4.0% | Bills: +1.8% |
| Max drawdown | -17.5% | Cap: 50% |
| Deflated Sharpe ratio | 0.75 | Level 0.95, over 2 trials |

The return a year, the Sharpe ratio and the drawdown are net of the bookmaker's margin and before UK tax.

- **The claim is refuted by the rule set before the test.** The return is above 0, but the deflated Sharpe ratio is 0.75, below 0.95. The return is about one standard error above 0.
- **One season makes the profit.** The bets returned +92% per unit staked in 2014. Without that season, the other 442 bets returned +0.3%. Seven of the 14 seasons were above 0.
- **Five bets on longshots make it too.** Without the five largest wins, at odds of about 6 to 16, the return is -1.8%.
- **The closing price hardly agrees.** The closing line value is only 0.6 points above that of every opening price. So later money saw little that the opening price had missed.

**The check fixed before the test.** The first rule's other bets were scored outside the harness, at the same opening prices.

| Bets | Number | Rested team's return | Its chance at the opening price | Its share of wins |
| --- | --- | --- | --- | --- |
| The tired team flew (this rule) | 478 | +7.2% ± 6.5 | 52.8% | 56.4% |
| The tired team did not fly | 311 | -12.6% ± 6.3 | 50.8% | 47.7% |

The gap is 19.8 points, with a standard error of 9.0. Its sign is the one that the mechanism names, so this check does not count against the thesis. It is weaker evidence than it looks. The mechanism says that a short break with no flight costs a little, so the rested team should do about as well as its price or slightly better. It did worse than its price. Nothing in the thesis explains that, and it makes about half of the gap. Luck in how the matches divide explains both halves.

**Splits read after the test.** No rule was changed for them, and each is a hint at most.

| Bets | Number | Return per unit staked |
| --- | --- | --- |
| The tired team flies for this match only | 220 | +11.8% ± 9.7 |
| It flew for its last match only | 233 | +2.7% ± 9.5 |
| It flew for both | 25 | +8.9% ± 16.4 |
| Season 2020 only | 28 | +45.9% ± 17.4 |
| Every season but 2020 | 450 | +4.8% ± 6.8 |

The 2020 season is a warning. In that season the league moved many teams into shared bases in other states, so a team's home state often does not say whether it flew. The rule still had its second-best season there.

The thesis did not hold.

## What it did without

- **The venue.** The rule takes a flight from the teams' home states. It misses a "home" match that a team plays in Tasmania, Darwin or Canberra, and most of the moves of 2020. The match rows have the venue, but the betting replay does not carry it.
- **The length of the flight.** Melbourne to Perth and Melbourne to Adelaide count the same.
- **The rested team's own flights.** They are ignored, because the stricter rule left only 172 matches.
- **The time of the opening price.** The sheet gives none. The fixture was public, so the rest and the flights were known whenever the price opened.
- **More than one bookmaker.** Each match has one bookmaker's opening price, so the rule can't take the best of several.
- **A live test.** The terms of aussportsbetting's file say that no wagering decision may rest on it. The unit stays prelive.

## Literature

No new issue was opened. The page in `docs/literature/` that this thesis cites is already reviewed, and the unattended run made no search.
