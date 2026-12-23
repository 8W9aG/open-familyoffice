# Back the AFL team with a full week of rest against one on a short break

Draw `draw-1223014148`: an explore draw for a daily strategy in the sports betting market. This thesis was written before any test. The rule runs on each match date, and reads only the days since each team's last match.

## The claim

An AFL team that plays again after 6 days or fewer has not fully recovered. When its opponent has had 7 to 10 days, the opponent wins more often than the odds say. So backing the rested team at the opening price returns more than 0 per unit staked.

## The mechanism

Australian rules football has long matches, much running and hard contact. A match a week is the normal cycle of recovery and training. A break of 6 days or fewer removes at least one day of it, and the day lost is a training day or a recovery day. The television schedule sets the breaks, so they are not a sign of a team's strength.

If the odds are set from strength, form and home advantage, they leave out part of this cost. The ones who lose to the rule are the bettors who back the tired team at a price that assumes a normal week.

The counter-claim is strong for three reasons:

- The fixture is public weeks before the match, and Australian news discusses short breaks often. A bookmaker can price them.
- One day less of rest may cost little. The effect must also beat a margin of about 4%.
- The sibling rule in association football, `football-rest-advantage`, was rejected. Its rested teams did better than its tired teams by 1.4 points per unit staked, which was within noise.

The AFL is still a separate test. It has no draws to speak of, no cup matches that hide a team's true rest, and a break that is often under a week. The football rule needed a gap of 3 days and could not see cup matches.

## The sources

- `docs/literature/football-betting-efficiency.md` (Angelini and De Angelis, 2019): most football leagues are close to efficient at mean odds. A rule against the market needs a reason, which the mechanism gives.
- `football-rest-advantage` in this registry: the same question in association football, rejected.
- The rule is this unit's own. No source gives it, so the spec has no `source`, and the backtest is not split at a date. No web search was made, because the run was unattended. The statements on recovery and on the news are general knowledge, not cited findings.

**The dependency graph.** AFL has no ticker report in `docs/tickers/`, and match tables are not price series, so the thesis uses no graph edge.

## The exact rule

- Ticker: AFL. The results are AFL Tables', and the prices are aussportsbetting's.
- Rest: for each team, the days from its last match of the same season to this match, finals included. A team's first match of a season has no rest, and is not bet.
- Tired team: rest of at most `tired_max: 6` days.
- Rested team: rest from `rested_min: 7` to `rested_max: 10` days, against a tired team. The upper bound leaves out a team that comes from a bye, which is a separate question.
- Bet: one unit, 2% of the bankroll, on the rested team to win, home or away. There is no other bet.
- Price: the bookmaker's opening head-to-head price, which is Pinnacle's before 2 April 2018 and bet365's from that day. Prices start on 22 March 2013. A dead heat pays half the stake at the price.
- Forecast for the scoring checks: the same opening prices, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `tired_max: 6`, `rested_min: 7`, `rested_max: 10`, `unit_stake: 0.02`. No other value is run.

**What was seen before the choice.** The dates alone were counted, with no result and no price. From 22 March 2013, 790 of 2,757 matches fit this rule, and the rested team is at home in 404 of them. A gap of at least 2 days (6 against 8) leaves 214 matches, and a tired team at 5 days or fewer leaves 17. Those are too few to test, so the rule uses the full week as its line. The stake is 2% and not 1%, because about 790 bets at 1% would hold less than the 1% mean exposure that the harness needs to judge a run.

## The result expected, and what refutes it

Expected: about 58 bets a season, a return per unit staked above 0, and a mean closing line value above that of a bet with no information.

The claim is refuted if the return per unit staked is at or below 0, or if the deflated Sharpe ratio is below the harness's level. With about 790 bets at odds near 2, the standard error of the return is about 4 points, so only a large edge can pass. If the return is negative but better than price-matched random bets, then the short break is mispriced by less than the margin.
