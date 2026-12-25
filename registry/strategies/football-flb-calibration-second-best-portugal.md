# Football favourite–longshot calibration in Portugal, fitted and bet at the second-best price

Draw `draw-1225043011`: a revise draw for a quarterly strategy in the sports betting market, of `football-flb-calibration-portugal`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-flb-calibration`).

## In brief

- **Claim:** Portugal's favourite–longshot bias is wide enough to pay at a price that at least two bookmakers offer.
- **Rule:** Bet 1% on a home or away team in `P1` at the second-best price when the 95% lower edge of its margin-free curve is above 1 / that price.
- **Result:** Sharpe +0.48 and +3.2% a year, against bills' +1.7% a year, from 2003 to 2026, with a drawdown of 5%; rejected.

## What failed before

`football-flb-calibration-portugal` is the family's best trial. It bet 1,530 times in the Portuguese Primeira Liga (`P1`) and returned +6.45% per unit staked. It is rejected today, because its deflated Sharpe ratio is 0.940 over thirteen trials, below the level of 0.95. Its other weaknesses come from the price that it used, the best of up to 14 bookmakers' quotes:

- **One bookmaker gave much of the return.** Interwetten had the best price on 459 bets, which returned +12.8%. The other 1,071 bets returned +3.75% (t = +1.92). These figures are in the unit's paper, `papers/football-flb-calibration-portugal/`.
- **Some prices were likely stale.** The 115 bets with a booksum below 1 returned +21.7%.
- **The bets were worse than the closing price.** The mean closing line value was −0.68%.

A bettor can't count on one bookmaker's quote. It can be late, and that bookmaker can limit the stake.

Two other trials used the second-best price, `football-flb-calibration-pinnacle-second-best` in England and `football-flb-calibration-second-best-southern-europe` in Italy, Spain and Greece. They made 99 and 60 bets, and both lost money. But they also fitted the curve at Pinnacle, so they changed two things at once, and neither tested Portugal.

This trial changes one thing in `football-flb-calibration-portugal`. It replaces the best price with the second-best price, in the fit and in the bet.

## The claim

In the Portuguese Primeira Liga, the favourite–longshot bias is wide enough that a causal margin-free curve finds home and away bets that earn more than zero at a price that at least two bookmakers offer.

## The mechanism

Bookmakers set wider margins on longshots, to guard against insiders (Shin 1991, 1993). So the favourite's price is closer to fair. In Portugal, four large clubs win most of their matches, and the revised unit's paper found that they won more often than even the closing price said. If the bias is in the whole market's price, then the second-best quote has it too, and the edge doesn't need one late bookmaker. The losers are bettors who back longshots against the large clubs. If the edge was one bookmaker's slow quotes, this trial loses it.

## The sources

- Angelini, G. and De Angelis, L. (2019). Efficiency of online football betting markets. *International Journal of Forecasting* 35(2), 712–721. Reviewed in `docs/literature/football-betting-efficiency.md`. Its data end in February 2017 (sample end 2017); it was published in 2019. It finds Portugal's slope significant at the best odds (p = 0.014) and at the mean odds (p = 0.026).
- Shin, H. S. (1991, 1993), reviewed in `docs/literature/shin-betting-odds.md`.
- `football-flb-calibration-portugal` and its paper (this registry): the league, the rule and the causes of its weakness.

**Hindsight.** This trial isn't blind. The revised unit read the same matches to May 2026. Its paper also reports that its bets returned +3.72% (t = +2.35) at the average pre-match price. The second-best price is usually between the average and the best, so I expect a return above zero before I run the test. What I don't know is which bets the rule makes when the fit and the threshold use the second-best price, and whether they pass the evaluator. The deflated Sharpe ratio counts this as the family's fourteenth trial.

## What the dependency graph says

Nothing. `P1` has no ticker page and no research report, and the graph has no `P1` series. The rule uses no edge of the graph.

## The exact rule

- Ticker: `P1` (`football-data`).
- Price: for each match and each of the three outcomes, the second-highest pre-match odds among the individual bookmakers that quote all three outcomes (`BOOKS` of `football_favourites_best_price`). When two bookmakers tie at the highest odds, the second-best price is that price. The market summaries (`Avg`, `Max`) and the Betfair exchange are left out. A match with fewer than two such bookmakers is not in the fit and gets no forecast. p = 1 / second-best odds.
- Margin removed: S = p_home + p_draw + p_away of the three second-best prices, and q = p / S.
- Fit: the weighted least-squares regression of y − q on q, with weights q(1 − q), over the home and away outcomes of every completed earlier `P1` match with a price. Draws are not in the fit. Standard errors are clustered by match.
- Refit: every 90 calendar days (`refit_days: 90`), with at least 1,000 matches (`min_matches: 1000`).
- Bet: one unit, 1% of the bankroll (`unit_stake: 0.01`), on the home or the away team at its second-best price, when q + α + βq − 1.96 · SE(α + βq) > p for that side (`z_score: 1.96`). Draws are not bet.
- Forecast for the scoring checks: q + α + βq for the home and the away team, the draw takes the remainder, and the three are scaled to sum to 1.
- Benchmark: `cash` (`DTB3`).
- All parameters are the revised unit's. None is tuned.

## The result expected, and what refutes it

Expected: fewer bets than 1,530, because the second-best price has a larger booksum, and almost none with a booksum below 1. I expect a return per unit between +2% and +6%, mostly on the four large clubs. My prior that it passes every check is weak: a smaller return on fewer bets must clear a deflated Sharpe ratio over fourteen trials, where the best price reached 0.940 over thirteen.

The claim is refuted if any of these holds:

- The return per unit staked is at or below zero.
- The deflated Sharpe ratio is below 0.95, or StepM doesn't reject against `cash`.
- The mean excess return after 2017 is at or below zero.

I don't make a negative closing line value a refutation. The revised unit's paper found that Portugal's closing price keeps the bias, so the closing price isn't a fair measure of these bets. I report the value, and I expect it to be negative, because the second-best price is lower than the best.

## The result

The test: `scripts/backtest.py football-flb-calibration-second-best-portugal --family`, on `P1` (`football-data`). The harness replayed 3 November 2003 to 16 May 2026, and scored 4,147 forecasts against closing prices. The returns, Sharpe ratio and drawdown are net of costs and before UK tax.

**Verdict label: rejected.** It failed the deflated Sharpe ratio (0.500 over 14 trials, against a level of 0.95), StepM against `cash`, the closing line value, and the log and Brier scores against Shin's closing odds. Neither score's difference is significant. It passed the excess over bills after costs and tax, the drawdown cap, the betting benchmarks and the pool-candidate check.

| Measure | This unit, second-best price | `football-flb-calibration-portugal`, best price |
| --- | --- | --- |
| Bets | 815 | 1,530 |
| Return per unit staked | +4.17% | +6.45% |
| Random bets at the same prices; the favourite | −2.08%; −3.38% | −3.49%; −3.37% |
| Mean closing line value | −1.36% (34.7% of 804 bets beat it) | −0.68% (45.4%) |
| Bankroll, a year | +3.2% | +6.1% |
| Bills (`DTB3`), a year | +1.7% | +1.7% |
| Bankroll Sharpe ratio | +0.48 | +0.81 |
| Max drawdown | −5.2% | −12.1% |
| Mean gross exposure | 0.30% | 0.56% |
| Deflated Sharpe ratio | 0.500 (14 trials) | 0.933 (14 trials) |
| Log score | 0.9243, against closing 0.9183 (DM `z = +1.90`) | 0.9238, against 0.9181 |
| Brier score | 0.5428, against closing 0.5422 (DM `z = +0.67`) | 0.5427, against 0.5420 |
| Sharpe ratio to 2017 and after it | +0.62 and +1.49 | +0.83 and +1.50 |

I replayed the rule outside the harness to split its bets. The replay matches the record on each of its 2,717 days. I made these splits after the test, so they describe the bets. They are not rules to bet. The t-statistics treat bets as independent.

| Bets | Number | Return per unit staked |
| --- | --- | --- |
| All | 815 | +4.17% (t +2.33) |
| To 2017; after 2017 | 320; 495 | +2.26% (t +0.74); +5.41% (t +2.47) |
| Home; away | 555; 260 | +4.54% (t +2.28); +3.40% (t +0.92) |
| Odds below 1.50; 1.50 or more | 726; 89 | +5.47% (t +3.16); −6.37% (t −0.77) |
| Booksum of the second-best prices below 1.02; 1.02 to 1.04; 1.04 or more | 29; 490; 296 | —; +4.14% (t +1.69); +4.84% (t +1.92) |
| Porto; Benfica | 256; 252 | +3.27% (t +1.08); +3.49% (t +1.15) |
| Sporting; Braga | 184; 93 | +11.39% (t +3.38); +2.98% (t +0.46) |
| Other clubs | 30 | −22.9% (t −1.58) |

The next table compares the two units bet by bet.

| Bets | Number | Return per unit staked |
| --- | --- | --- |
| In both units, at the second-best price | 793 | +4.75% (t +2.65) |
| The same bets at the best price | 793 | +5.69% (t +3.14) |
| Only in the revised unit, at the best price | 737 | +7.27% (t +2.60) |
| The same bets at the second-best price | 737 | +5.44% (t +1.99) |
| All of the revised unit's bets, at the second-best price | 1,530 | +5.08% (t +3.15) |

- **The edge doesn't need the single best quote.** The revised unit's 1,530 bets still return +5.08% at the second-best price, against +6.45% at the best. So the last quote gave about a fifth of the return per bet, and not most of it.
- **This rule lost by betting less, not by betting worse.** It made 815 bets, and 793 of them are also in the revised unit. A second-best price has a larger booksum, so the curve's lower edge clears it less often. The 737 bets that it left out would have returned +5.44% at the second-best price. So the best price worked partly as a trigger.
- **No one bookmaker carries it.** Pinnacle gave 208 of the prices, Bwin 160, Interwetten 141 and Bet365 101. The bets at Interwetten returned +2.86%, against +12.8% in the revised unit.
- **The slope is as steep at this price.** On all the matches, α = −0.055 and β = +0.151 (t = +7.01), against −0.048 and +0.131 (t = +6.17) at the best price. These fits use all the data, so they are not a test.
- **It is still a bet on the large clubs.** Porto, Benfica, Sporting and Braga took 785 of the 815 bets, 96%.
- **The bets begin in 2012.** The curve's band was too wide to clear the second-best price before then. So the record holds about nine years of bills and 14 years of bets, and that lowers its Sharpe ratio over the full period.
- **After the source.** The mean excess over bills was +0.004% a period to 2017 and +0.025% after it. The return after Angelini and De Angelis's sample end is above zero.
- **The closing line value is negative, as expected.** The bets with a closing price returned +5.00% (t = +2.76) at the best closing price, so the closing price keeps the bias here too.

The thesis is refuted on its own terms: the deflated Sharpe ratio is far below 0.95, and StepM doesn't reject. Two of its parts held. The return per unit is above zero, inside the range that I expected, and it stayed above zero after 2017. So the test gives no proof of an edge at this price, but it answers the question about the revised unit: its return wasn't mainly one bookmaker's late quotes.

The comparison suggests another rule, which finds bets at the best price and takes the second-best. I saw that rule's return on this data before I named it, so a test on the same matches would prove nothing. Only new matches can test it.

The run also refreshed the records of the family's thirteen earlier trials, so each counts fourteen trials. Their returns are the same, and no verdict changed. `football-flb-calibration-portugal` fell from a deflated Sharpe ratio of 0.940 to 0.933.

## What it did without

- **Executable prices.** Two bookmakers must offer the price, but the files don't say when each quote was taken or how large a stake each would accept. Bookmakers limit winning bettors. The `exchange-executable-odds` entry in `wanted` covers this.
- **A blind sample.** The family has read these matches before, so only the matches after May 2026 are new.

## Literature issues opened

None. The thesis cites only Angelini and De Angelis (2019) and Shin (1991, 1993), which `docs/literature/football-betting-efficiency.md` and `docs/literature/shin-betting-odds.md` already review.
