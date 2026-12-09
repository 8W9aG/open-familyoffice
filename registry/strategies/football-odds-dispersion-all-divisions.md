# Back the best price when it beats the bookmakers' consensus, in all twelve divisions

Draw `draw-1209220436`: a revise draw for a daily strategy in the sports betting market, of `football-odds-dispersion`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-odds-dispersion`).

## What failed before

`football-odds-dispersion` applied Kaunitz, Zhong and Kreiner's (2017) rule to the four English divisions (E0 to E3) only. Over 2005 to 2026 it placed 598 bets and lost 1.60% per unit staked, against -7.55% for random bets and -5.02% for the favourite. Its deflated Sharpe ratio was 0.385, and its mean gross exposure was 0.15% of the bankroll. With odds near 2, the standard error of the return per unit over 598 bets is about 4 points. So -1.6% does not tell the rule from a small edge of either sign. Inside the paper's sample (to 2015) its Sharpe ratio was -0.10. After the paper's sample it was +1.15. The paper's own test used 818 leagues, not four.

This revision keeps the rule and its parameters unchanged: the `Avg` and `Max` columns, α = 0.05 and a stake of 1% of the bankroll. So nothing is fitted to the parent's result. It changes one thing: it runs on all twelve registered divisions, which gives approximately three times as many matches. The aim is a sample in which the return per unit staked can be told from 0.

## The claim

The average of the bookmakers' pre-match odds is a well-calibrated forecast of a football match. When the best price on an outcome is far above that forecast, a bet at that price has a positive expected return. Across the twelve registered divisions (E0 to E3, D1, D2, I1, I2, SP1, SP2, F2 and G1), the rule's return per unit staked is above 0 after the price paid, and above the random-bet and favourite benchmarks.

## The mechanism

The bookmakers' own prices hold the forecast. Their average is close to the true probability, and the margin α absorbs its small bias. A bookmaker that is slow to move, or that offers a promotional price, gives odds above the consensus. That bookmaker loses to the rule. Slow prices should be more frequent in the less-followed divisions (I2, SP2, F2, G1, D2), where less money moves the market, than in the English divisions. The risks are that the outlier price is right and the consensus is wrong, and that bookmakers limit the accounts of a winner.

## The sources

- Kaunitz, Zhong and Kreiner (2017), "Beating the bookies with their own numbers - and how the online sports betting market is rigged", arXiv:1710.02824. Its rule: the consensus probability is `pcons = 1/mean(Ω)`, and a bet is placed when the odds `ω > 1/(pcons − α)`, with `α = 0.05`. Its data are closing odds of 479,440 games in 818 leagues from 2005 to 2015. The paper says that the strategy "yielded a 3.5% return over the analysis period". Sample end: 2015. Published: 2017.
- `football-odds-dispersion`, rejected: the same rule on E0 to E3, with the result given above.
- `docs/literature/football-betting-efficiency.md`, `docs/literature/shin-betting-odds.md`: reviews of the betting market and its margins.

## The exact rule

- Tickers: E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2 and G1 from football-data.co.uk, on the pre-closing odds (Friday afternoon for a weekend match, Tuesday afternoon for a midweek match).
- Odds: the `Avg` and `Max` columns, the mean and the best price across the bookmakers that the site follows. From 2005/06 to 2018/19 these are Betbrain's `BbAv` and `BbMx`, which the parser reads as `Avg` and `Max` (#1443).
- Consensus: for each outcome, `pcons = 1 / Avg`, less `α = 0.05`.
- Bet: one unit, 1% of the bankroll, on each outcome with `Max > 1 / (pcons − α)`, at the `Max` price.
- The forecast for the scoring checks is the consensus probabilities, `1 / Avg`, scaled to sum to 1.
- Benchmark: cash.
- The code is `football-odds-dispersion`'s step, unchanged.

## The result expected, and what refutes it

Expected: a return per unit staked above 0, and above the random-bet and favourite benchmarks, with a positive closing line value, on approximately 1,500 or more bets.

Refuted if the return per unit staked is at or below 0, or if the deflated Sharpe ratio is below the harness's level. The verdict can also fail on position: with a stake of 1% and few bets a day, the mean exposure can stay under 1% even with three times the bets. The return per unit staked and its standard error then decide whether the thesis held. Even if the thesis holds, the `Max` price is the best of many bookmakers, and some of them limit winning accounts. So a live trader may not get it.
