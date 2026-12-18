# Back a named bookmaker's price when it beats the bookmakers' consensus

Draw `draw-1218011400`: a revise draw for a daily strategy in the sports betting market, of `football-odds-dispersion`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-odds-dispersion`).

## What failed before

The family has two members. Both use Kaunitz, Zhong and Kreiner's (2017) rule, and both bet at football-data's `Max` price: the best price across all the bookmakers that the site's source follows, with no bookmaker named.

- `football-odds-dispersion` (E0 to E3) placed 598 bets and lost 1.6% per unit staked. Rejected.
- `football-odds-dispersion-all-divisions` (twelve divisions) placed 1,962 bets and returned +4.9% per unit staked, with a standard error of 3.1%. Rejected: its deflated Sharpe ratio was 0.818, and its mean exposure was 0.39% of the bankroll. In the 2005/06 and 2006/07 seasons, 768 bets lost 10.1% per unit and caused a 59% drawdown. Betbrain's `BbMx` gave up to 14 bets a day in those seasons.

Both write-ups name the same weakness. The data do not say which bookmaker set each `Max`. So the test cannot remove a stale quote, a wrong quote, or a boosted offer from a small bookmaker. Those quotes are the most likely cause of the early losses. And a live trader may not get such a price. The second member put "historical pre-match odds of each bookmaker, with the bookmaker named" under `wanted`.

football-data's files do name some bookmakers: each match row has the prices of up to 14 large bookmakers, such as Bet365, Bet&Win, Interwetten, Pinnacle, William Hill and VC Bet. This revision uses those prices. It keeps the consensus, α = 0.05, the stake and the twelve divisions unchanged. It changes one thing: the bet price is the best price among the named bookmakers, not the anonymous `Max`. The early-season split of the parent was found after its test. This revision does not use it: it keeps every season.

## The claim

The average of the bookmakers' pre-match odds is a well-calibrated forecast of a football match. When a large, named bookmaker's price on an outcome is far above that forecast, a bet at that price has a positive expected return. Across the twelve registered divisions, the rule's return per unit staked is above 0, after the price paid, and above the random-bet and favourite benchmarks.

## The mechanism

The bookmakers' own prices hold the forecast, and the margin α absorbs its small bias. A large bookmaker that is slow to move, or that sets its price on its own book of bets, sometimes offers odds above the consensus. That bookmaker loses to the rule. An anonymous maximum over 30 to 50 bookmakers holds more such prices. But it also holds more quotes that are stale or wrong in the data, and prices from bookmakers that a trader can't use. A maximum over at most 14 named, large bookmakers gives fewer bets. Each of them is at a price that a trader can see and identify, and fewer of them come from wrong quotes. If the wrong quotes caused the family's losses, the return per unit staked goes up.

The risks are as before. The outlier price can be right, and the consensus wrong. And bookmakers limit the accounts of a winner, except Pinnacle, which says that it does not.

## The sources

- Kaunitz, Zhong and Kreiner (2017), "Beating the bookies with their own numbers - and how the online sports betting market is rigged", arXiv:1710.02824, reviewed in `docs/literature/beating-the-bookies.md`. Its rule: the consensus probability is `pcons = 1/mean(Ω)`, and a bet is placed when the best odds `ω > 1/(pcons − α)`, with `α = 0.05`. Its data are closing odds of 479,440 games in 818 leagues from 2005 to 2015, and the strategy "yielded a 3.5% return over the analysis period". Sample end: 2015. Published: 2017. The review notes that α = 0.05 was tuned on the same data, and that the paper gives no results by bookmaker.
- `football-odds-dispersion` and `football-odds-dispersion-all-divisions`, rejected, with the results given above.
- `football-favourites-best-price`: the list of the named bookmakers in football-data's files (`BOOKS`). The Betfair exchange is not in it, because it charges commission on winnings.
- `football-favourites-pinnacle-value`: football-data says that Pinnacle's odds are out of date from 23 July 2025 (`PINNACLE_STALE_FROM`).

## What the dependency graph says

Nothing. The graph reads daily bars, and a football division has none. The reports `docs/tickers/D1.md`, `docs/tickers/I1.md` and `docs/tickers/SP1.md` have no numbers block for that reason, and the other nine divisions have no report. The rule reads only the day's prices. The thesis uses no edge of the graph.

## The exact rule

- Tickers: E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2 and G1 from football-data.co.uk, on pre-closing odds (Friday afternoon for a weekend match, Tuesday afternoon for a midweek match).
- Consensus: for each outcome, `pcons = 1 / Avg`, with `Avg` the mean pre-closing odds across the bookmakers that the site follows (Betbrain's `BbAv` before 2019/20), as in the parent.
- Best named price: for each outcome, the highest pre-closing price among the bookmakers in `football_favourites_best_price.BOOKS` that have all three prices. From 23 July 2025, Pinnacle (`PS`) is left out.
- Bet: one unit, 1% of the bankroll, on each outcome with `pcons > α` and a best named price above `1 / (pcons − α)`, with `α = 0.05`. The bet is at that price, with that bookmaker.
- No bet on a match without `Avg`, or with no named bookmaker that has all three prices.
- The forecast for the scoring checks is the consensus probabilities, `1 / Avg`, scaled to sum to 1, as in the parent.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: fewer bets than the parent's 1,962, perhaps 500 to 1,500, as the named bookmakers are a subset of those behind `Max`. A return per unit staked above the parent's +4.9%, above 0 by more than two standard errors, and above the random-bet and favourite benchmarks. A loss in 2005/06 and 2006/07 smaller than the parent's -10.1% per unit.

Refuted if the return per unit staked is at or below 0, or not above the parent's +4.9%. Then the wrong quotes in `Max` were not what cost the family its edge. The verdict can also fail on the deflated Sharpe ratio, which counts three trials, and on position: with fewer bets at 1% each, the mean exposure stays under 1%. The return per unit staked and its standard error then decide whether the thesis held.
