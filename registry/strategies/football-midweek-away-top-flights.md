# Back the away team in midweek matches, in the top divisions of Germany, Italy and Spain

Draw `draw-1203075248`: a revise draw for a weekly strategy in the sports betting market, of `football-midweek-away`. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The weekly horizon is the rule's clock: it reads only the day of the week of each match.

## In brief

- **Claim:** The home advantage is smaller in midweek in the top divisions of Germany, Italy and Spain, where a midweek round is rare, so the away team is too long.
- **Rule:** Bet one unit on the away team at the best pre-match price in each D1, I1 and SP1 match on a Tuesday, a Wednesday or a Thursday.
- **Result:** Sharpe -0.18 and -3.7% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 76%; rejected.

## The claim

The rule of `football-midweek-away` failed in England: -4.7% per unit staked, with a deflated Sharpe ratio of 0.00. Its write-up named the league as the first thing it did without. The source's evidence is the Bundesliga, where nearly every match is at the weekend and a midweek round is rare. In England, the Championship and Leagues One and Two play full Tuesday rounds all season, so a midweek match there is routine. This revision runs the same rule, with no change, on the top divisions where a midweek round is the exception: the Bundesliga (D1), the source's own league, and Serie A (I1) and La Liga (SP1). The claim: in these divisions, the away team in a match played on a Tuesday, a Wednesday or a Thursday is priced too long, and backing it at the best price returns more than 0 per unit staked.

## The mechanism

The mechanism is the parent's. Krumer and Lechner (2018) find that the home advantage disappears in Bundesliga matches played in the middle of the week. Midweek matches have fewer spectators, and the players have less time to recover and prepare, which takes away the routine of a home week. Fischer and Haucap (2022) find that the odds were slow to price a change in the home advantage. In a top division with a midweek round only a few times a season, the market sees few midweek matches, and it is likely to price one home advantage for every match from the season's average. Then the home team is too short and the away team too long in midweek. The ones who lose to the rule are the bettors who back the home team in midweek at a price that assumes a weekend.

## The sources

- Krumer, A. and Lechner, M. (2018), "Midweek effect on soccer performance: Evidence from the German Bundesliga", Economic Inquiry 56(1), 193 to 207, doi:10.1111/ecin.12465. Published in January 2018, given as 2018. Its data are Bundesliga matches from the 2007–2008 season to the 2016–2017 season, so its sample end is given as 2017. Literature issue #1475.
- Fischer, K. and Haucap, J. (2022), "Home advantage in professional soccer and betting market efficiency: The role of spectator crowds", Kyklos 75(2), 294 to 316, doi:10.1111/kykl.12291. Literature issue #1476.
- `football-midweek-away`, the parent: the same rule on E0 to E3, rejected. Its diagnostic found midweek prices worse for both sides in England, so the rule paid a larger margin there.

## The exact rule

- Tickers: D1, I1 and SP1 from football-data.co.uk, on pre-closing odds. They were chosen before the test, as the top divisions in the registry, outside England, where a midweek round is the exception. Greece (G1) is left out: its crowds and its fixtures follow other patterns, and the source says nothing of it. The second divisions are left out: like England's, they play more midweek rounds.
- Midweek: a match whose date is a Tuesday, a Wednesday or a Thursday (`first_day: 1` to `last_day: 3`, with Monday as 0), as in the parent.
- Best price: the highest odds among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange, as in the parent.
- Bet: one unit, 1% of the bankroll, on the away team of every midweek match, at its best price. Home teams, draws and weekend matches are not bet.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `first_day: 1`, `last_day: 3`, `unit_stake: 0.01`, the parent's. No other value is run.

## The result expected, and what refutes it

Expected, from the paper: a return per unit staked above 0 on midweek away bets in the three divisions, both before and after 2017. A weaker result that still supports the mechanism: midweek away bets lose less than weekend away bets in these divisions, which the parent did not find in England. D1 alone, the source's league, is reported as a diagnostic, not as a second trial.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened if the return is above 0 before 2017 but not after it.

## The result

Rejected. Run on 2000-08-11 to 2026-05-24, 3,589 match dates, with 2,417 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -3.9% | Random bets: -7.3%; the favourite at the average price: -3.0% |
| Mean closing line value | -2.9% | 39.1% of bets beat the closing line |
| Bankroll Sharpe ratio | -0.18 | Bills: +1.9% a year |
| Max drawdown | -76.0% | — |
| Deflated Sharpe ratio | 0.12 | Level 0.95, over the family's 2 trials |
| Sharpe ratio to 2017 / after 2017 | +0.01 / -0.25 | — |

A diagnostic outside the harness took every match of the three divisions with a best price and found the return per unit staked of each side by day, as in the parent. Midweek is Tuesday to Thursday, the weekend is Saturday and Sunday. Its midweek away bets are the unit's 2,417 bets. The counts of bets are in brackets.

| Away at the best price | Midweek, to 2017 / after | Weekend, to 2017 / after |
| --- | --- | --- |
| D1, I1 and SP1 | -1.4% (1,492) / -7.8% (925) | -6.9% (15,918) / -3.7% (6,933) |
| D1 | +32.3% (309) / -17.1% (136) | -4.6% (4,691) / -0.6% (2,195) |
| I1 | -15.3% (670) / +2.6% (362) | -11.3% (5,491) / -1.6% (2,402) |
| SP1 | -3.4% (513) / -13.8% (427) | -4.6% (5,736) / -8.7% (2,336) |

- **It loses.** The away team in midweek, at the best price, loses 3.9% per unit staked. That is better than random bets (-7.3%), but worse than the favourite (-3.0%), and the best price makes most of the gap to random bets.
- **The source's league had the effect in its own years, and lost it after.** In the Bundesliga to 2017, midweek away bets returned +32.3% on 309 bets, about 3.5 standard errors above 0, while weekend away bets lost 4.6%. These years hold the source's sample, so they are not a test of it. After 2017, the same bets lost 17.1% on 136 bets. That is the pattern of an effect that was found in a sample and then priced, or one that was partly chance.
- **The other two divisions never had it.** In Serie A and La Liga, midweek away bets lost more than weekend away bets over all years (-9.0% against -8.4%, and -8.1% against -5.8%).
- **The weak form holds only before 2017.** Over all years, midweek away bets in the three divisions lose less than weekend away bets (-3.9% against -5.9%), which the parent did not find in England. All of that is the Bundesliga before 2017. After 2017, midweek away bets lose more (-7.8% against -3.7%).
- Its closing line value is -2.9%, and only 39.1% of its bets beat the closing odds. As in England, the price of the midweek away team lengthens toward kickoff.
- **After the source's date** it does not hold: the Sharpe ratio is -0.25 after 2017, against +0.01 before.
- The thesis did not hold. The return is not above 0, and the deflated Sharpe ratio is 0.12, below 0.95.

The family's rerun moved the parent's recorded Sharpe ratio from -0.53 to -0.59 and its deflated Sharpe ratio from 0.004 to 0.000, now over 2 trials. Its verdict is still rejected.

## What it did without

- **The crowd.** The rule reads the day, not the attendance. A midweek match in these divisions may not have a smaller crowd at all. Attendance is recorded under `wanted`.
- **Rest.** Cup and European matches are not in football-data's league files, so a team's days since its last match can't be measured. A list of fixtures in all competitions is recorded under `wanted`.
- **The divisions.** Only D1 is the source's league. I1 and SP1 were added before the test, for power, on the reasoning that a midweek round is rare there too. D1 alone has only 136 midweek away bets after 2017.
- **The exchange.** The Betfair exchange is left out, as in the parent, because of its commission.

## Literature issues

No new source. Krumer and Lechner (2018) is issue #1475, and Fischer and Haucap (2022) is issue #1476.
