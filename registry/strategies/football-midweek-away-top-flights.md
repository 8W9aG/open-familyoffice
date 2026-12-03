# Back the away team in midweek matches, in the top divisions of Germany, Italy and Spain

Draw `draw-1203075248`: a revise draw for a weekly strategy in the sports betting market, of `football-midweek-away`. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The weekly horizon is the rule's clock: it reads only the day of the week of each match.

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
