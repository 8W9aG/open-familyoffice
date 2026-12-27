# Back the away team in midweek matches when the best price beats the market's Shin fair odds

Draw `draw-1227131704`: a revise draw for a weekly strategy in the sports betting market, of `football-midweek-away-top-flights`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-midweek-away`), the third. A betting strategy is replayed match by match, so the run is on match dates. The weekly horizon is the rule's clock: it reads the day of the week of each match.

## In brief

- **Claim:** A midweek away team in the Bundesliga, Serie A or La Liga is worth a bet when a bookmaker's price beats the market's fair odds.
- **Rule:** Bet one unit on the away team, Tuesday to Thursday, when its best price is above the market average's Shin fair odds.
- **Result:** Sharpe -0.25 and -1.2% a year, against bills' +1.7% a year, from 2005 to 2026, with a drawdown of 53%; rejected.

## What failed before

`football-midweek-away-top-flights` backed the away team of every midweek match in the Bundesliga, Serie A and La Liga. It lost 3.9% per unit staked over 2,417 bets. Two things failed:

1. **The price.** The rule took the best price whatever it was, so it paid the margin on every bet. Its mean closing line value was -2.9%, and only 39.1% of its bets beat the closing line. The price of the midweek away team lengthened toward kickoff.
2. **The effect faded.** The parent's own split found +32.3% per unit in the Bundesliga to 2017 and -17.1% after it. A rule that bets on the day alone keeps betting after the market has priced the day.

This revision keeps the side, the days and the three divisions, and changes one thing, the price that it accepts. It bets only when a named bookmaker offers more than the market's fair odds. That addresses both faults: no bet is above cost by default, and the bets stop when no bookmaker is slow to price the day.

## The claim

In a midweek match of the Bundesliga, Serie A or La Liga, a bet on the away team returns more than its cost when its best price is above the fair odds of the market average, by Shin's method. The return is above that of the same price check on weekend away teams.

## The mechanism

Krumer and Lechner (2018) find that the home advantage disappears in Bundesliga matches played in midweek. A bookmaker that sets its line from ratings and one home advantage makes the midweek away team too long. Other bookmakers and their customers correct their prices, and the market average moves with them. The slow bookmaker's price is then above the average's fair odds. In midweek, that gap has a cause that the source names. At the weekend, it is more often noise. The loser is the slow bookmaker, and the bettors who back the home team there at a price that assumes a weekend.

The case against it. First, the check may do all the work, and the day adds nothing: the comparison with the weekend tests this. Second, if the whole market misprices the midweek away team, then the average is wrong too, and the check drops good bets with the bad ones.

**Why Shin's method.** An away team is often not the favourite. Scaling the implied probabilities to sum to 1 leaves a longshot with too high a probability, so a check on scaled odds passes longshots with no edge (`docs/literature/shin-betting-odds.md`). Shin's method takes more of the margin from the longshot. **Why the market average.** It starts in 2005/06 and still runs. Pinnacle's prices start in 2012/13 and go out of date on 23 July 2025, so they would leave fewer bets.

## The sources

- Krumer, A. and Lechner, M. (2018), "Midweek effect on soccer performance: Evidence from the German Bundesliga", Economic Inquiry 56(1), 193 to 207, doi:10.1111/ecin.12465. The parent gives its sample end as 2017 and its publication as 2018, and this unit keeps both. Literature issue #1475.
- Štrumbelj (2014) ([review](../../docs/literature/shin-betting-odds.md)): Shin's method against proportional scaling.
- `football-midweek-away` and `football-midweek-away-top-flights` (this repo, both rejected): the family. Their results were known before this thesis, and the family's trial count carries them.
- `football-favourites-shin-consensus` (this repo, rejected): the same price check on favourites in Italy and Greece returned +6.45% per unit on 461 bets. `football-odds-dispersion-named-books` (this repo, paper trade): a stricter check against the average returned +22.0% on 856 bets. Both were known before this thesis. So a return above 0 is no surprise here, and the comparison with the weekend is the test of the midweek effect.

## What the dependency graph says

Nothing. `registry/graphs/all.json` has no edge into or out of D1, I1 or SP1, as each one's report says: it reads daily series, and a match table is not one. The thesis uses no edge.

## The exact rule

- **Tickers:** D1, I1 and SP1 from football-data.co.uk, on pre-closing odds, as in the parent.
- **Midweek:** a match whose date is a Tuesday, a Wednesday or a Thursday (`first_day: 1` to `last_day: 3`, with Monday as 0), as in the parent.
- **Fair odds:** the market average's pre-closing home, draw and away odds (`Avg`, or Betbrain's `BbAv` before 2019/20), as probabilities by Shin's method. No bet when the average is missing or its implied probabilities sum to less than 1.
- **Best price:** the highest pre-closing price on the away team among the individual bookmakers, as in the parent. Pinnacle is left out from 23 July 2025.
- **Bet:** one unit, 1% of the bankroll, on the away team, when the best price times its fair probability is above 1 (`min_edge: 0`). Home teams, draws and all other days are not bet.
- **Forecast for the scoring checks:** the Shin probabilities of the average.
- **Benchmark:** cash.
- **Parameters:** `first_day: 1`, `last_day: 3`, `min_edge: 0.0`, `unit_stake: 0.01`. No other value is run.

## The result expected, and what refutes it

Expected: a few hundred bets from 2005/06 on, a return per unit staked from 0% to +6%, and a mean closing line value above 0. With so few bets at long prices, the standard error may be near 10%, so a pass on the deflated Sharpe ratio is unlikely.

The claim is refuted if any of these holds:

- The return per unit staked is at or below 0.
- The mean closing line value is at or below 0.
- The deflated Sharpe ratio, over the family's three trials, is below the harness's level.
- The return per unit staked is no higher than that of the same check on away teams on a Saturday or a Sunday, in the same divisions and seasons. Then the day adds nothing to the price check.

Two diagnostics are fixed now, and are not trials. One is the return to 2017 and after it. The other is the return of the bets at or under the market's maximum (`Max`) and above it: a named price above `Max` may not have been on offer when the average was taken, as `football-odds-dispersion-named-books` found.

## The result

Rejected. The test was `uv run python scripts/backtest.py football-midweek-away-shin-consensus --family`, run on 2005-08-05 to 2026-05-24, 3,085 match dates. The rule placed 446 bets, against the parent's 2,417.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -11.2% (standard error 11.1%) | Price-matched random bets: -8.0%; the favourite: -3.2%; the parent: -3.9% |
| Mean closing line value | -0.4% | 48.6% of 327 bets with closing odds beat the closing line. The parent: -2.9% and 39.1% |
| Mean excess of the price over the fair odds | +2.3% | — |
| Bankroll return a year | -1.2% | Bills: +1.7% |
| Bankroll Sharpe ratio | -0.25 | The parent: -0.18 |
| Max drawdown | -53.0% | Cap: 50%. The parent: -76.0% |
| Deflated Sharpe ratio | 0.10 | Level 0.95, over 3 trials |

The returns, the Sharpe ratio and the drawdown are net of costs and before UK tax. The rule also failed StepM, the excess after costs and tax, the betting benchmarks, and the log and Brier scores against the closing odds.

A diagnostic outside the harness replayed the same matches. It found the same 446 bets and the same -11.2%. It then ran the same price check on weekend away teams, over the same divisions and seasons. Standard errors are in brackets, and take the bets as independent.

| Away teams at the best price, from 2005/06 | Midweek: bets, return per unit | Weekend: bets, return per unit |
| --- | --- | --- |
| Above the Shin fair odds (midweek is the rule) | 446, -11.2% (11.1%) | 3,811, -4.0% (3.1%) |
| The same, to 2017 | 311, -11.1% (12.9%) | 2,841, -3.6% (3.4%) |
| The same, after 2017 | 135, -11.5% (21.9%) | 970, -5.4% (6.7%) |
| The same, D1 | 75, +0.5% (16.1%) | 1,012, -0.3% (5.5%) |
| The same, I1 | 239, -20.5% (14.0%) | 1,609, -6.4% (5.1%) |
| The same, SP1 | 132, -1.1% (26.4%) | 1,190, -4.0% (5.2%) |
| The same, at or under the market's maximum | 401, -16.8% (11.7%) | 3,369, -4.2% (3.3%) |
| The same, above the market's maximum | 45, +38.3% (34.6%) | 442, -2.8% (9.1%) |
| Not above the fair odds | 1,685, -4.3% (4.8%) | 14,349, -4.4% (1.6%) |
| Every match with an average, no check | 2,131, -5.7% (4.4%) | 18,160, -4.4% (1.4%) |

**The thesis did not hold.** All four of its refuting conditions are met:

- **The return per unit staked is below 0.** It is one standard error below 0, so the test can't tell it from 0, or from the +2.3% that the prices promised. It gives no sign of a profit.
- **The mean closing line value is below 0,** at -0.4%. The check took away most of the parent's -2.9%, but the prices it passed still didn't beat the close.
- **The deflated Sharpe ratio is 0.10,** far below the level.
- **The day adds nothing to the price check.** The same check at the weekend returned 7.2 points more. That gap is 0.6 of a standard error, so it doesn't show that midweek is worse. It gives no sign that midweek is better.

**What the check did not do.** It didn't pick better away teams on either set of days. At the weekend, the 3,811 bets that passed lost 4.0%, and the 14,349 that failed lost 4.4%. So a named price above the average's Shin fair odds carries little information for away teams, at a mean price near 5. The siblings that made money with a check like this one backed favourites, or asked for a larger gap to the average.

**After the source's date** it does not hold. The 135 bets after 2017 lost 11.5% per unit. The harness gives a Sharpe ratio of +0.08 in that span, which includes the interest on idle cash. The mean excess over bills is below 0.

**The two diagnostics fixed in advance.** The loss is the same to 2017 and after it. The 45 bets above the market's maximum, which may not have been on offer, returned +38.3%, and the other 401 lost 16.8%. So the doubtful prices flatter the result, if anything.

## The family

The family `football-midweek-away` now has three trials, and all three records count 3. No verdict changed: the two earlier trials are still rejected. The deflated Sharpe ratio of `football-midweek-away-top-flights` fell from 0.047 to 0.030. The midweek away team has now lost in England, in three other top divisions, and with a check on the price. More trials in this family need new data on the crowd or on rest, not another price rule.

## What the unit did without

- **The seasons before 2005/06.** The market average starts there, so the run is five years shorter than the parent's.
- **Power.** With 446 bets at a mean price near 6, the standard error is 11 points. The test could not have found an edge of a few percent.
- **The time of each quote.** The data don't say whether a named price and the average were on offer at the same moment.
- **The crowd and the rest days,** the channels of the mechanism, as in the parent.
- **Stake limits.** The test assumes that each bookmaker takes each bet at its quoted price.

## Datasets that would help

Recorded under `wanted` in the YAML: each bookmaker's odds with the time of each quote, and each match's attendance.

## Literature issues

None opened. Krumer and Lechner (2018) is issue #1475, and Štrumbelj (2014) is reviewed in `docs/literature/shin-betting-odds.md`.
