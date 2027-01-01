# Football favourite–longshot calibration at the second-best price, in five leagues that the family never read

Draw `draw-0101135240`: a revise draw for a quarterly strategy in the sports betting market, of `football-flb-calibration-second-best-portugal`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-flb-calibration`).

## In brief

- **Claim:** The favourite–longshot bias that paid in Portugal at the second-best price also pays in five other first divisions.
- **Rule:** Bet 1% on a home or away team at the second-best price when the 95% lower edge of its league's margin-free curve is above 1 / that price.
- **Result:** Sharpe −0.47 and +0.8% a year, against bills' +1.5% a year, from 2008 to 2026, with a drawdown of 11%; rejected.

## What failed before

`football-flb-calibration-second-best-portugal` bet in the Portuguese Primeira Liga (`P1`) at a price that at least two bookmakers offered. It returned +4.17% per unit staked over 815 bets, but it was rejected. Two things held it back:

- **It bet too little.** It read one league, and its first bets came in 2012. Its mean gross exposure was 0.30%, and its deflated Sharpe ratio was 0.500 over fourteen trials.
- **Its sample was not blind.** The family had read the same matches before. Its write-up says that only new matches can test what it found.

This trial changes one thing: the leagues. It keeps the price, the curve, the threshold and the stake, and it applies them to five leagues that no trial of the family has read. That gives the rule more matches, and it makes the test out of sample by league.

## The claim

The favourite–longshot bias that the rule found in Portugal is not special to Portugal. In the other first divisions of Europe, a causal margin-free curve finds home and away bets that earn more than zero at a price that at least two bookmakers offer.

## The mechanism

Bookmakers set wider margins on longshots, to guard against insiders (Shin 1991, 1993), and some bettors like a large payout. So the favourite's price is closer to fair than the longshot's. Portugal has a few large clubs that win most of their matches, so many of its matches have a very short favourite, and there the bias can exceed the margin. Scotland, the Netherlands, Belgium, Turkey and France also have a few large clubs. The losers are the bettors who back small clubs against them.

## The sources

- Angelini, G. and De Angelis, L. (2019). Efficiency of online football betting markets. *International Journal of Forecasting* 35(2), 712–721. Reviewed in `docs/literature/football-betting-efficiency.md`. Its data end in February 2017 (sample end 2017); it was published in 2019. It tests eleven European leagues, and finds a significant slope at the best odds only in Italy, Portugal and Greece.
- Shin, H. S. (1991, 1993), reviewed in `docs/literature/shin-betting-odds.md`.

**The source argues against this claim.** It found no significant slope outside Italy, Portugal and Greece, and at mean odds it calls all its leagues efficient. But a slope that is not significant is not a slope of zero.

**How the leagues were chosen.** They are every first division in the `football-all-divisions` basket that no trial of the family has read: `SC0`, `F1`, `N1`, `B1` and `T1`. I left none out. I checked only how many of their matches have prices, and did not look at their results.

**Hindsight.** Other families have read these leagues, such as `football-odds-dispersion-22-divisions`, which bets prices far above the market's average. `football-strong-favourites-other-divisions` backed strong favourites at Pinnacle's price in twelve divisions and lost outside Portugal. None of its divisions is one of these five, but its result lowers what I expect.

## What the dependency graph says

Nothing. The graph has no series of a football division, and these leagues have no research report. The rule uses no edge of the graph.

## The exact rule

- Tickers: `SC0`, `F1`, `N1`, `B1` and `T1` (`football-data`).
- Price: for each match and each of the three outcomes, the second-highest pre-match odds among the individual bookmakers that quote all three outcomes. A match with fewer than two such bookmakers is not in the fit and gets no forecast. p = 1 / second-best odds.
- Margin removed: S = the sum of p over the home, draw and away outcomes, and q = p / S.
- Fit: for each league alone, the weighted least-squares regression of y − q on q, with weights q(1 − q), over the home and away outcomes of every completed earlier match of that league with a price. Standard errors are clustered by match.
- Refit: every 90 calendar days (`refit_days: 90`), once the league has 1,000 matches (`min_matches: 1000`).
- Bet: one unit, 1% of the bankroll (`unit_stake: 0.01`), on the home or the away team at its second-best price, when q + α + βq − 1.96 · SE(α + βq) > p for that side (`z_score: 1.96`). Draws are not bet.
- Benchmark: `cash` (`DTB3`).
- All parameters are the revised unit's. None is tuned.

The five leagues' prices start in 2005, so the first curves are fitted from 2008 to 2009.

## The result expected, and what refutes it

I expect a return per unit near zero, between −2% and +3%, with most of the bets on a few large clubs. A league whose slope is small makes no bets, so some of the five may make none.

The claim is refuted if any of these holds:

- The return per unit staked over the five leagues is at or below zero, or the rule makes no bets.
- The deflated Sharpe ratio is below 0.95, or StepM doesn't reject against `cash`.
- The mean excess return after 2017 is at or below zero.

I will also report each league alone, as a description and not as a rule to bet. As in the revised unit, a negative closing line value is reported but is not a refutation.

## The result

The test: `scripts/backtest.py football-flb-calibration-second-best-five-leagues`, on `SC0`, `F1`, `N1`, `B1` and `T1` (`football-data`). The harness replayed 17 February 2008 to 27 December 2026, and scored 21,367 forecasts against closing prices. The returns, Sharpe ratio and drawdown are net of costs and before UK tax.

**Verdict label: rejected.** It failed the deflated Sharpe ratio (0.000 over 15 trials, against a level of 0.95), StepM against `cash`, the excess over bills after costs and tax, the betting benchmarks, the pool-candidate check, and the log and Brier scores against Shin's closing odds. Both score differences are significant. It passed the drawdown cap and the closing line value, which has only 20 bets behind it.

| Measure | This unit, five leagues | `football-flb-calibration-second-best-portugal` |
| --- | --- | --- |
| Bets | 50 | 815 |
| Return per unit staked | −22.58% | +4.17% |
| Random bets at the same prices; the favourite | −3.59%; −3.81% | −2.08%; −3.38% |
| Mean closing line value | +0.77% (60.0% of 20 bets beat it) | −1.36% |
| Bankroll, a year | +0.8% | +3.2% |
| Bills (`DTB3`), a year | +1.5% | +1.7% |
| Max drawdown | −11.5% | −5.2% |
| Log score | 0.9752, against closing 0.9709 (DM `z = +7.06`) | 0.9243, against 0.9183 |
| Brier score | 0.5804, against closing 0.5777 (DM `z = +6.82`) | 0.5428, against 0.5422 |

The Portuguese figures are from that unit's write-up.

I replayed the rule outside the harness to split its bets. The replay gives the harness's 50 bets and −22.58%, and Portugal's 815 bets and +4.17%. The slopes below use all the data to December 2026, so they describe the leagues and are not a test. The booksum is the mean sum of the three second-best prices since 2012. The next column is the share of matches since 2012 in which a team's second-best price is below 1.50.

| League | Bets | Slope β (t) | Booksum | Matches with a price below 1.50 | All teams priced below 1.50: return per unit (t) |
| --- | --- | --- | --- | --- | --- |
| `N1`, the Netherlands | 48 | +0.034 (+1.50) | 1.043 | 27.2% | −3.38% (−2.49) |
| `SC0`, Scotland | 1 | +0.051 (+1.82) | 1.043 | 21.9% | −1.89% (−1.13) |
| `T1`, Turkey | 1 | +0.138 (+4.94) | 1.048 | 13.7% | +0.79% (+0.43) |
| `F1`, France | 0 | +0.050 (+1.91) | 1.034 | 14.3% | −0.96% (−0.50) |
| `B1`, Belgium | 0 | +0.081 (+2.78) | 1.047 | 15.1% | +1.89% (+0.98) |
| `P1`, Portugal, for comparison | 815 | +0.150 (+7.05) | 1.046 | 26.6% | +1.17% (+0.92) |

- **One early curve made the bets.** The Dutch league made 48 of the 50 bets, all from August 2010 to May 2013. On the matches before August 2010 its slope was +0.145 (t = +2.98), close to Portugal's. By June 2013 it was +0.060 (t = +1.61), and it has fallen since. So the rule bet on a slope that did not last, and lost 21.6% a unit on it (t = −1.92).
- **Five leagues did not give more bets.** I expected more matches to mean more bets. But in four of the leagues the slope was too small, or its band too wide, to clear a booksum of 1.03 to 1.05. Large clubs are not enough: the Netherlands has as many short favourites as Portugal, and its favourites lost.
- **The bias has the same sign everywhere.** All five slopes are positive, so favourites win more often than their margin-free price says. In Portugal the bias is larger than the margin. Here it is not.
- **Turkey is the nearest to Portugal.** Its slope is now almost as steep, but it became so only after 2018 (t = +2.14 before then). I saw this after the test, so it is not evidence for a bet there.
- **After the source.** Only 2 bets came after 2017: one won at odds of 1.08, and one lost. The mean excess over bills was −0.006% a period to 2017 and −0.001% after it.

The thesis is refuted on all three of its terms. The return per unit is far below zero, and below the range that I expected. With 50 bets its size says little, but its direction gives no support. The source's own finding, no significant slope at the best odds outside Italy, Portugal and Greece, fits this result for bets, and Portugal's return now looks like a fact about one league and not a general rule. That makes it more likely that its size is partly luck.

The run also refreshed the records of the family's fourteen earlier trials, so each counts fifteen trials. Twelve of the records now also hold the matches from August to December 2026, which were not in the store at the last run, so their figures moved by up to 0.2 points a year. Their returns on the earlier days are the same, and no verdict changed. `football-flb-calibration-portugal` fell from a deflated Sharpe ratio of 0.933 to 0.864, and `football-flb-calibration-second-best-portugal` from 0.500 to 0.356.

## What it did without

- **Executable prices.** Two bookmakers must offer the price, but the files don't say when each quote was taken or how large a stake each would accept. The `exchange-executable-odds` entry in `wanted` covers this.
- **Prices before 2005.** The five leagues have no prices before the 2005/06 season, so each curve starts on few matches and its band is wide for years.

## Literature issues opened

None. The thesis cites only Angelini and De Angelis (2019) and Shin (1991, 1993), which `docs/literature/football-betting-efficiency.md` and `docs/literature/shin-betting-odds.md` already review.
