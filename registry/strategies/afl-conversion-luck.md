# Back each month the AFL team with the worse luck in front of goal

Draw `draw-1222234502`: an explore draw for a monthly strategy in the sports betting market. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The monthly horizon is the rule's clock: each team's luck is measured once, on the first match date of each calendar month, and does not change until the next month.

## In brief

- **Claim:** The market overrates AFL teams whose recent margins came from straight kicking, so their opponents are priced too long.
- **Rule:** Each month, back the team with the lower five-match conversion luck when the two teams differ by 10 points a match.
- **Result:** Sharpe +0.09 and +2.2% a year, against bills' +1.8% a year, from 2013 to 2026, with a drawdown of 27%; rejected.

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

## The result

Rejected. Run on 2013-03-22 to 2026-09-26, 1,293 match dates, with 858 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | +1.8%, standard error 5.4 points | Price-matched random bets: -5.9%, p = 0.028; the favourite: -4.4% |
| Mean bookmaker margin | 4.3% | — |
| Mean closing line value | -7.6% | Every opening price, both sides: -5.8% |
| Bets that beat the closing price | 30.7% | — |
| Log score, opening odds against closing odds | 0.5777 against 0.5655 | Diebold–Mariano z = +5.1 |
| Bankroll Sharpe ratio | +0.09 | — |
| Return a year | +2.2% | Bills: +1.8% |
| Max drawdown | -27.0% | Cap: 50% |
| Deflated Sharpe ratio | 0.63 | Level 0.95, over 1 trial |

- **The return is above 0, but not by a measurable amount.** The +1.8% per unit is a third of its standard error. The deflated Sharpe ratio is 0.63, below 0.95, and that refutes the claim by the rule set before the test.
- **The bets beat random bets at the same prices.** The gap is about 7.6 points, with p = 0.028. This is the pattern the thesis named for a mispricing smaller than the margin. One test at this level is weak evidence.
- **The closing price does not agree.** If sharper money corrected the opening price, the closing line value would be above that of a bet with no information. It is -7.6%, and the mean over every opening price is -5.8%. The backed teams' mean chance was 40.5% at the open and 40.1% at the close, and they won 43.2% of matches. So either both prices underrate these teams, or the extra wins are luck. The closing line value favours luck.
- **The last two seasons lost.** The return per unit was -38.6% in 2025 and -8.2% in 2026. Before them, seven of the twelve seasons were above 0. The split by season was read after the test, and no rule was changed for it.
- **More bets than expected.** The rule placed about 61 bets a season, not 40. More pairs of teams were 10 points apart than the thesis assumed.

The thesis did not hold.

## What it did without

- **Shot quality.** A behind from the boundary and a behind from in front count the same. A rushed behind, which a defender concedes, counts as a scoring shot. AFL Tables has no shot locations, so they are recorded as wanted.
- **The time of the opening price.** The sheet gives none. The rule uses matches up to the day before a month's first match date. If a bookmaker opened its price before the last of those matches ended, the bet could not have used that match.
- **More than one bookmaker.** Each match has one bookmaker's opening price, so the rule can't take the best of several.
- **A live test.** The terms of aussportsbetting's file say that no wagering decision may rest on it. The unit stays prelive.

## Literature

No new issue was opened. The two pages in `docs/literature/` that this thesis cites are already reviewed, and the unattended run made no search.
