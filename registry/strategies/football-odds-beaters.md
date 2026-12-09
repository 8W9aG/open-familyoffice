# Back this month the teams that beat their odds over the last half-season

Draw `draw-1209190104`: an explore draw for a monthly strategy in the sports betting market. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The monthly horizon is the rule's clock: the list of teams to back is made once, on the first match date of each calendar month, and does not change until the next month.

## In brief

- **Claim:** A team that beat its odds over half a season keeps beating them the next month.
- **Rule:** Each month, back to win at the best price each team that beat its odds by 0.4 points a match over 19 matches.
- **Result:** Sharpe -1.28 and -37.2% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 100%; rejected.

## The claim

A team that got many more points than its odds said, over its last 19 league matches, keeps beating its odds in the next month. So on the first match date of each month, list the teams whose points over their last 19 league matches beat the points that the odds of those matches implied by at least 0.4 points a match. Through that month, back each listed team to win each of its league matches, one unit, at the best pre-match price among individual bookmakers. Over the twelve registered divisions, the return per unit staked is above 0.

## The mechanism

A team's strength can change for lasting reasons: a new manager, new players, the loss of players, or promotion. A bookmaker's rating of a team, and most bettors' views of it, rest on a long record and on the club's name, and they change slowly. When a team has beaten its odds for half a season, part of that is luck, but part may be a change in strength that the odds have not yet priced. If the odds learn slowly, the team stays too long for some weeks more. The ones who lose to the rule are the bettors who back the opponent or the draw at prices that still reflect the team's old strength.

This is the opposite side of the `football-cod-overreaction` family, which backs teams after a short run below their odds and expects the market to overreact. That family was rejected in each of its trials. This unit asks the other question on a longer window: does the market underreact to a long run above the odds?

The counter-claim is strong. Over 19 matches, the standard deviation of a team's points a match about its expected points is about 1.2, so the standard error of the mean is about 0.28. A gap of 0.4 is less than 1.5 standard errors, so most listed teams may be lucky, and luck does not persist. Bookmakers see the same results, and a team that wins often attracts bettors, which can shorten its price.

## The sources

- Wheatcroft, E. (2020), "Profiting from overreaction in soccer betting odds", the source of `football-cod-overreaction`, finds an overreaction to a team's recent results in its odds. That would make this rule lose. It is not yet reviewed in `docs/literature/`, and this unit takes no rule or date from it.
- `docs/literature/football-betting-efficiency.md` (Angelini and De Angelis, 2019): with mean odds, the eleven leagues are close to efficient. A rule that bets against the market needs a reason, and the mechanism above is the reason given here.
- `docs/literature/beating-the-bookies.md` (Kaunitz, Zhong and Kreiner, 2017): a bet at the best price among many bookmakers can beat the consensus. That is the price taken here.
- The rule is this unit's own. No source gives it, so the spec has no `source`, and the backtest is not split at a date.

## The exact rule

- Tickers: E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2 and G1 from football-data.co.uk, on pre-closing odds.
- A team is known by its name in the files. Its record is its last `window: 19` league matches before the date, home or away, in any of the twelve divisions and any season.
- A match's expected points for a team: 3 times its chance of a win plus its chance of a draw, from the best pre-match prices of that match, scaled to sum to 1 (the probabilities of `football-cod-overreaction`). Its actual points: 3 for a win, 1 for a draw and 0 for a loss.
- A team's excess: the mean of its actual points minus its expected points over its record. A team with fewer than 19 matches, or with a match without prices among its last 19, has none.
- The list: on the first match date of each calendar month, before that date's matches, the teams whose excess is at least `min_excess: 0.4`. The list holds until the first match date of the next month.
- Bet: in each league match of the month in which a listed team plays, one unit, 1% of the bankroll, on that team to win, at its best price. When both teams are listed, both are bet. The draw is not bet.
- Best price: the highest odds among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`).
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `window: 19`, `min_excess: 0.4`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0, and a mean closing line value above 0, because a slow market would move toward the listed team before kickoff.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened if the return is above 0 but the closing line value is below 0: then the gain is not the market learning, and may be luck.

## The result

Rejected. Run on 2000-08-11 to 2026-05-31, 6,312 days, with 17,081 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -6.5% | Price-matched random bets: -8.9%; the favourite: -5.7% |
| Mean bookmaker margin | 7.5% | — |
| Mean closing line value | -2.3% | 37.5% of 9,507 bets with a closing price beat it |
| Log score, mean odds against closing odds | 1.0136 against 1.0095 | Diebold–Mariano z = +13.5 |
| Bankroll Sharpe ratio | -1.28 | — |
| Return a year | -37.2% | Bills: +1.9% |
| Max drawdown | -100.0% | — |
| Deflated Sharpe ratio | 0.00 | Level 0.95, over 1 trial |

- **The listed teams lose about the margin.** A unit on a listed team at the best price returns -6.5%, a little better than price-matched random bets (-8.9%, p = 0.016) and a little worse than backing the favourite (-5.7%). The listed teams are often the favourites, so most of the gain over random bets is the price range, not the list. Even with the standard deviation of a bet at odds 3.6, about 1.6 units, the standard error of the return over 17,081 bets is about 1.2 points, so -6.5% is far below 0.
- **The market did not move toward the listed teams.** Only 37.5% of the bets beat the closing price, and the mean closing line value is -2.3%. If the odds learned slowly, the price of a listed team would shorten before kickoff. It did not.
- **The bankroll is ruined.** Across twelve divisions, the listed teams play often: the mean stake out is 2.7% of the bankroll. At -6.5% a unit, the bankroll falls to zero.
- The thesis did not hold. The return per unit staked is below 0, the closing line value is below 0, and the deflated Sharpe ratio is 0.00, below 0.95. Half a season of points above the odds is luck that the odds already price, not a change in strength that they miss. With `football-cod-overreaction`, this says the market is about right on a team's form at both one month and half a season.

## What it did without

- **Strength from goals or chances.** Points above the odds is a noisy measure of a change in strength: a gap of 0.4 a match is less than 1.5 standard errors over 19 matches. Expected goals for and against would measure a change in strength with less luck. They are not registered, and `football-goal-difference-table` already records `understat-xg` as wanted.
- **The news.** A change of manager or of players is the cause that the mechanism names. The files do not record it, so the rule reads only results.
- **The prices.** The bet is at the Friday pre-closing price. Closing prices exist for every bookmaker only from 2019/20, so the closing line value covers 9,507 of the 17,081 bets.
- **The exchange.** The Betfair exchange is left out, as in the sibling units, because of its commission.

## Literature

- Wheatcroft (2020) is in open literature issue #1467. No new issue was opened: the two pages in `docs/literature/` that this thesis cites are already reviewed.
