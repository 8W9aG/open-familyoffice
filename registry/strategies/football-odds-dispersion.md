# Back the best price when it beats the bookmakers' consensus

Draw `draw-1202145747`: an explore draw for a daily strategy in the sports betting market. This thesis was written before any test.

## The claim

The average of many bookmakers' odds is a well-calibrated forecast of a football match. So when one bookmaker's price on an outcome is far above what that forecast justifies, backing it at that price has a positive expected return. For each match in the four English divisions (E0 to E3), take the consensus probability of each outcome as 1 over the average pre-match odds, less a margin α = 0.05. Bet one fixed unit on an outcome when the best available odds are above 1 over that adjusted probability. The return per unit staked is above 0, after the price paid, while the `dixon-coles-football` model and random bets lose.

## The mechanism

No forecasting model is needed: the bookmakers' own prices hold the forecast. Their average is close to the true probability, with a small bias that the margin α absorbs. A single bookmaker that is slow to move, or that sets a promotional price, offers odds above the consensus. The ones who lose are those slow bookmakers. The risk to the claim is that the best price is the outlier because it is right, not slow, and that bookmakers limit the accounts of anyone who wins this way.

## The sources

- Kaunitz, Zhong and Kreiner (2017), "Beating the bookies with their own numbers - and how the online sports betting market is rigged", arXiv:1710.02824. Read from the arXiv PDF. Its rule: the consensus probability is `pcons = 1/mean(Ω)`, the mean over bookmakers of the odds on an outcome, and a bet is placed when the odds `ω > 1/(pcons − α)`, with `α = 0.05`. On closing odds of 479,440 games in 818 leagues from 2005 to 2015, "our betting strategy reached an accuracy of 44.4% and yielded a 3.5% return over the analysis period". With real money, they made "a profit of $2,086 in 672 bets, equivalent to a return of 6.2%", and then "bookmakers started to severely limit our accounts".
- `dixon-coles-football`, rejected: a score-based model that lost 7.74% per unit staked, against 6.74% for random bets and 5.21% for backing the favourite. The comparison here uses the same divisions and match replay.
- `docs/literature/football-betting-efficiency.md`, `docs/literature/shin-betting-odds.md`: earlier reviews of the betting market and its margins.

## The exact rule

- Tickers: E0, E1, E2 and E3 from football-data.co.uk, on its pre-closing odds, taken on Friday afternoon for a weekend match.
- Odds: the `Avg` and `Max` columns, the mean and the best price across the bookmakers the site follows. The parser reads these names only from 2019/20; earlier files call them `BbAv` and `BbMx`, which it does not read. So the test covers 2019/20 on, all after the paper's sample.
- Consensus: for each outcome, `pcons = 1 / Avg`, less `α = 0.05`.
- Bet: one unit, 1% of the bankroll, on each outcome with `Max > 1 / (pcons − α)`, at the `Max` price.
- The forecast for the scoring checks is the consensus probabilities, `1 / Avg`, scaled to sum to 1.
- Benchmark: cash, as for `dixon-coles-football`.

## The result expected, and what refutes it

Expected: a return per unit staked above 0, and above the random-bet and favourite benchmarks, with a positive closing line value.

Refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. Even if it is confirmed, the `Max` price is the best of many bookmakers, some of whom limit winning accounts, so a live trader may not get it.
