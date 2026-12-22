# Back each month the AFL team with the worse luck in front of goal

Draw `draw-1222234502`: an explore draw for a monthly strategy in the sports betting market. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The monthly horizon is the rule's clock: each team's luck is measured once, on the first match date of each calendar month, and does not change until the next month.

## The claim

In Australian rules football, a kick between the inner posts is a goal, worth 6 points, and a near miss is a behind, worth 1 point. How many scoring shots a team makes says more about its strength than how many of them were goals. The market puts too much weight on points and wins, and so on conversion. So, when one team's recent margins were helped by conversion much more than its opponent's, the opponent is priced too long. Backing the opponent at the opening price returns more than 0 per unit staked.

## The mechanism

A team makes about 25 scoring shots in a match. If about half are goals, by chance alone, the standard deviation of its points from conversion is about 5 × 0.5 × √25 = 12.5 points. For a match's margin it is about 18 points, or 3 goals. That is large against the margins that decide a ladder place. Over five matches, the mean is still off by about 8 points a match for luck alone.

The ladder, the form guide and the news show wins and points. A bettor who reads them sees a team that kicked straight for a month as a strong team. If part of the price rests on this, the price falls back later, when conversion does. The ones who lose to the rule are the bettors who back the team that kicked straight, at a price that is too short.

The counter-claim is strong for three reasons:

- Scoring shots are free and public, and a bookmaker's own model may already use them.
- Conversion is partly skill and shot quality. A team that takes shots from far out or from the boundary scores more behinds for a lasting reason.
- The bookmaker's margin must be beaten. If a gap of 15 points a match in luck moves the price by a fifth of its size, the true edge is about 3 points of margin, or about 3 points of win probability. That is about the size of the margin on one side.

## The sources

- `docs/literature/football-betting-efficiency.md` (Angelini and De Angelis, 2019): most football leagues are close to efficient at mean odds. A rule against the market needs a reason, which the mechanism gives.
- `docs/literature/favourite-longshot-bias.md` (Snowberg and Wolfers, 2010): odds can misstate probabilities because bettors misjudge them. It says nothing about conversion.
- `football-goal-difference-table` in this registry asked a sibling question in association football, whether goal difference says more than points, and was rejected.
- The rule is this unit's own. No source gives it, so the spec has no `source`, and the backtest is not split at a date. No web search was made, because the run was unattended.

**The dependency graph.** AFL has no ticker report in `docs/tickers/`, and match tables are not price series, so the thesis uses no graph edge.

## The exact rule

- Ticker: AFL. The results, goals and behinds are AFL Tables', and the prices are aussportsbetting's.
- A match's scoring shots for a team are its goals plus its behinds. The league's conversion is all points divided by all scoring shots, over the matches of the 365 days before the month's first match date.
- A team's luck in a match: its points minus its scoring shots times the league's conversion, less the same number for its opponent. It is the part of its margin that came from conversion.
- A team's record: the mean luck of its last `window: 5` matches of the same season, finals included. A team with fewer than 5 has no record.
- The clock: the records are made on the first AFL match date of each calendar month, from matches before that date. They hold until the first match date of the next month.
- Bet: when both teams have a record and the two differ by at least `min_gap: 10` points a match, one unit, 1% of the bankroll, on the team with the lower record to win. There is no other bet.
- Price: the bookmaker's opening head-to-head price, which is Pinnacle's before 2 April 2018 and bet365's from that day. Prices start on 22 March 2013, so the bets do too. A dead heat pays half the stake at the price.
- Forecast for the scoring checks: the same opening prices, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `window: 5`, `min_gap: 10`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: about 40 bets a season. The return per unit staked is above 0, and the mean closing line value is above that of a bet with no information, because sharper money corrects the opening price.

The claim is refuted if the return per unit staked is at or below 0, or if the deflated Sharpe ratio is below the harness's level. With about 550 bets at odds near 2, the standard error of the return is about 4 to 5 points, so only a large edge can pass. If the return is negative but better than price-matched random bets, then conversion luck is mispriced by less than the margin.
