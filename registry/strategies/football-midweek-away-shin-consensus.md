# Back the away team in midweek matches when the best price beats the market's Shin fair odds

Draw `draw-1227131704`: a revise draw for a weekly strategy in the sports betting market, of `football-midweek-away-top-flights`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-midweek-away`), the third. A betting strategy is replayed match by match, so the run is on match dates. The weekly horizon is the rule's clock: it reads the day of the week of each match.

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
