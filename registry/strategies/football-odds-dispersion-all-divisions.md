# Back the best price when it beats the bookmakers' consensus, in all twelve divisions

Draw `draw-1209220436`: a revise draw for a daily strategy in the sports betting market, of `football-odds-dispersion`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-odds-dispersion`).

## In brief

- **Claim:** The average of many bookmakers' odds is a good forecast, so a best price far above it returns more than its cost in any division.
- **Rule:** In twelve divisions, bet one unit on an outcome when the best odds are above 1 over the consensus probability, less a margin of 0.05.
- **Result:** Sharpe +0.35 and +5.6% a year, against bills' +1.8% a year, from 2005 to 2026, with a drawdown of 59%; rejected.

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

## The result

Rejected. The thesis is not confirmed: the return per unit staked is above 0, but not by enough to tell it from 0, and the deflated Sharpe ratio is under the harness's level. Run with `scripts/backtest.py` on 2005-07-29 to 2026-05-31, 5,071 match dates in the twelve divisions.

| Measure | Value | Reference |
| --- | --- | --- |
| Bets | 1,962 | The parent: 598 |
| Return per unit staked | +4.9% (standard error 3.1%) | Price-matched random bets: -8.3%; the favourite: -5.0% |
| Mean closing line value | +9.6% | 88.0% of 425 bets with closing odds beat the closing line |
| Bankroll return a year | +5.6% | Bills: +1.8% |
| Sharpe ratio | +0.35 | — |
| Maximum drawdown | 59% | — |
| Deflated Sharpe ratio | 0.818 over 2 trials | Level: 0.95 |
| Mean gross exposure | 0.39% | Least: 1% |
| Log loss of the consensus forecast | 1.0135 | Closing odds: 1.0095 |

- The checks that fail are the deflated Sharpe ratio, StepM, position (a mean exposure of 0.39%), the pool candidate check (an in-market PSR of 0.946 against 0.95), and the log and Brier scores against the closing odds. The excess over cash is above 0, and the rule beats price-matched random bets with p = 0.001. That comparison shows that the `Max` price beats a random price at the same odds. It does not show that the bets earn more than they cost.
- **Three times the bets did not settle the claim.** +4.9% is 1.6 standard errors from 0. The rule bets on few matches: 1,962 bets in approximately 68,000 matches.
- **The English divisions lose, the others win.** E0 to E3 give the parent's 598 bets at -1.6%. The other eight divisions give 1,364 bets at +7.7% (standard error 3.8%). SP1 (+26.7% on 126 bets) and E2 (+16.4% on 201) are the largest. No single division is more than 2 standard errors from 0. This agrees with the mechanism, which expects more slow prices in the less-followed divisions, but this split was found after the test. It is not evidence by itself.
- **The first two seasons lose, the rest win.** 2005/06 and 2006/07 have 768 bets at -10.1%, and they cause the 59% drawdown: at 1% a unit, 2005/06 alone loses 60 units. From 2007/08 on, 1,194 bets return +14.6% (standard error 4.1%). Betbrain's `BbMx` in those first seasons gives many more prices above the bound, on up to 14 bets a day. That looks like stale or wrong quotes in the early maximum, not a market that later became efficient. This split also was found after the test, and is reported only so that a later trial can test it with a rule set before the test.
- **After the source.** In the 2,595 periods after the paper's sample end (2015-12-31), the Sharpe ratio is +1.19 and the mean excess is +0.022% a period. The 268 bets after 2015 return +21.0% (standard error 7.2%). Inside the paper's sample, 1,694 bets return +2.3% (standard error 3.4%). The edge did not go away after publication. But the bets after 2015 are few: from 2018/19 on, 120 bets in eight seasons.
- The closing line value compares the price taken with the closing odds. The rule takes the best price of many bookmakers, so most of its bets beat a closing consensus partly by construction.

## What it did without

- The paper used closing odds. The harness gives a strategy only the pre-closing odds, because the closing odds are not known before kickoff. The closing `AvgC` and `MaxC` exist only from 2019/20.
- The data do not say which bookmaker set each `Max`. So the test cannot remove a stale quote, a boosted offer or a bookmaker that limits winning accounts. Those are the most likely causes of the 2005/06 losses and of the 2026 cluster that the parent found.
- The paper used 818 leagues. The store has twelve divisions.

## Literature issues

None opened. Kaunitz, Zhong and Kreiner (2017) was #67, which is closed.
