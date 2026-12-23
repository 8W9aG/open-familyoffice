# Back the draw when a soft bookmaker's price beats Pinnacle's fair odds

Draw `draw-1223191707`: a revise draw for a monthly strategy in the sports betting market, of `football-draws-other-divisions`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-draws-other-divisions`), the third. A betting strategy is replayed match by match, on match dates. The rule has no state, and its horizon label is monthly.

## In brief

- **Claim:** A draw that a soft bookmaker prices above Pinnacle's margin-free draw odds returns more than its cost.
- **Rule:** In twelve divisions, bet one unit on the draw at the best soft price when it is above Pinnacle's fair draw odds.
- **Result:** Sharpe +0.24 and +4.6% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 92%; rejected.

## What failed before

`football-draws-other-divisions` backed every draw in eleven divisions at the best individual bookmaker's price. It returned −4.21% per unit staked over 117,723 bets, with a mean closing line value of −2.34%. Its mean margin was 7.55%. The draws lost less than the margin, so the draw may be a little long, but the rule paid too much for it.

`football-draw-return-persistence` kept the price and chose the division-months whose draws had paid over the last twelve months. It returned −2.54% per unit staked over 39,117 bets, with a closing line value of −1.93%. It chose when to bet, and it still paid the margin on every bet.

Both failed on the price. Neither asked whether the price on one match was good. This revision keeps the outcome, the draw, and adds that check: bet only when a soft bookmaker's draw price is above Pinnacle's margin-free draw odds.

## The claim

In the twelve registered football-data divisions, a bet on the draw at the best soft bookmaker's price, placed only when that price is above Pinnacle's margin-free draw odds, returns more than its cost. The return per unit staked is above 0, and the mean closing line value is above 0.

## The mechanism

Pinnacle takes large stakes from informed bettors at a low margin, and moves its price when they bet. So its price with the margin taken out is a good estimate of the true chance. A soft bookmaker serves mostly recreational bettors and moves its prices more slowly. When its draw price is above Pinnacle's fair draw odds, the bet has a positive expected value if Pinnacle's estimate is right. The soft bookmaker that posted the slow price loses to it.

The draw has one more reason. Štrumbelj (2014) found that every method he tested for taking the margin out underestimates the draw. If that holds for Pinnacle, the scaled probability of a draw is a little too low, and its fair odds are a little too long. The check is then strict, and a bet that passes it has more edge than it shows.

The counter-claim is strong:

- `football-favourites-pinnacle-value-all-divisions` made the same check on the match favourite. It returned +2.70% per unit staked over 8,284 bets (t +2.30), and was still rejected on its deflated Sharpe ratio.
- A draw pays about 3.4 to 1, so one bet's return has a standard deviation near 1.6. Over 5,000 bets the standard error is about 2.3%, and an edge of 2% can't be told from 0.
- The best of several prices is also the price most likely to be an error in the file or a stale quote, which a trader could not get.

## The sources

- D1's research report, `docs/tickers/D1.md`, section 8 ("Draws at Pinnacle's close"), with `data_through: 2026-05-16`. The family's idea comes from it. The report read the full history up to that day, so the idea carries hindsight and counts as a trial of the family. The spec's `source` sets `sample_end: 2026-05-16`. The rule places no bet from 23 July 2025, so no bet falls after that date.
- Štrumbelj (2014), `docs/literature/shin-betting-odds.md`: no method handles the draw.
- football-data.co.uk, `docs/literature/football-data.md`: Pinnacle's odds are "systematically out of date" from 23 July 2025.
- `football-favourites-pinnacle-value-all-divisions`, in this registry, whose price check this unit takes unchanged. Its result was known when this thesis was written.

## What the dependency graph says

D1's and D2's reports say that `registry/graphs/all.json` has no edge into or out of their division. The graph reads daily series, and a match table is not one. So this thesis uses no edge, and it agrees or disagrees with none.

## The exact rule

- Tickers: E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2 and G1 from football-data.co.uk, on pre-closing odds.
- Fair probabilities: Pinnacle's (`PS`) pre-closing home, draw and away odds, as implied probabilities scaled to sum to 1, as in `football-favourites-pinnacle-value`.
- Price: the best draw price among the bookmakers in `football_favourites_best_price.BOOKS` other than Pinnacle. The `Avg` and `Max` summaries and the Betfair exchange are left out.
- Value check: that price times the fair draw probability is above 1 + `min_edge`.
- Bet: one unit, 1% of the bankroll, on the draw at that price, with that bookmaker. Home and away wins are never bet.
- No bet when Pinnacle has no full set of prices, or when the match is played on or after 23 July 2025.
- Forecast for the scoring checks: Pinnacle's scaled probabilities when it has prices, else the mean odds across `BOOKS`.
- Benchmark: cash.
- Parameters: `min_edge: 0.0`, `unit_stake: 0.01`. No other value is run.

## The result expected, and what refutes it

Expected: a few thousand bets, all from 2012/13 to 2024/25, a mean closing line value from +1% to +3%, and a return per unit staked from 0% to +4%.

The claim is refuted if the return per unit staked is at or below 0, or if the mean closing line value is at or below 0. It is not supported if the return is above 0 by less than two standard errors. The harness's own verdict, with the deflated Sharpe ratio over the family's three trials, is reported whatever it is.

## The test

`uv run python scripts/backtest.py football-draws-pinnacle-value --family`, with the parameters above. The record is `backtests/football-draws-pinnacle-value.json`. The span is 11 August 2000 to 31 May 2026, 6,312 match dates. The first bet is on 27 July 2012, when Pinnacle's prices enter the files, and the last is on 1 June 2025. The rerun of the two earlier members changed neither verdict.

| Measure | Value | Reference |
| --- | --- | --- |
| Verdict | Rejected | — |
| Bets | 9,271 | `football-draws-other-divisions`: 117,723 |
| Return per unit staked | +2.10%, standard error 1.72% (t +1.22) | Random bets at the same prices: −10.30% (p 0.001). Every draw: −4.21% |
| Mean closing line value | +0.36% | 54.8% of bets beat the close. Every draw: −2.34% |
| Mean excess of the price over Pinnacle's fair odds | +1.78% | — |
| Bankroll return, a year | +4.6% | Bills: +1.9% |
| Bankroll Sharpe ratio | +0.24 | Every draw: −1.79 |
| Maximum drawdown | 91.8% | The cap is 50%. **Failed** |
| Deflated Sharpe ratio | 0.000 | Level 0.95, over 3 trials. **Failed** |
| StepM, at a family-wise error of 10% | does not reject 0 | **Failed** |
| Monthly Sharpe gap over bills | +0.0692, p 0.18 | Level 10%. **Failed** |

The log score (1.0128) and the Brier score (0.6068) are worse than the close's (1.0095 and 0.6047), as expected for a pre-closing forecast. The after-the-source check has 9 match dates and no bet, so it judges nothing.

A check script read the same matches and gave the same 9,271 bets and the same +2.10%. It ran no other rule. These splits were made after the test, so they describe the bets and are not evidence for a new rule:

| Split | Bets | Return per unit staked |
| --- | --- | --- |
| 2012 to 2017 | 3,448 | +5.53% (t +1.96) |
| 2018 to 2025 | 5,823 | +0.07% (t +0.03) |
| Less than 1% above the fair odds | 3,966 | +3.16% (t +1.22) |
| 1% to 6% above | 4,993 | from −5.19% to +2.36% in each 1% band, none with a t above 1.2 in size |
| 6% or more above | 312 | +26.71% (t +2.23) |
| Draw odds of 6 or more | 458 | −17.75% (t −1.60) |

By division, 9 of the 12 return more than 0, and no division has a t above 1.5 in size. Bet365 took 53% of the bets and returned +2.73% (t +1.14).

## Did the thesis hold?

It was not refuted, and it was not supported. The return per unit staked and the closing line value are both above 0, so neither refutation test holds. But the return is only 1.2 standard errors above 0, under the two that the thesis asked for, and the harness rejects the unit.

- **The price check did most of what it was for.** It turned the return from −4.21% to +2.10% per unit staked, and the closing line value from −2.34% to +0.36%. The two spans differ, so part of the change comes from the lower margins after 2012.
- **The closing line value is much smaller than expected.** The price was 1.78% above Pinnacle's fair odds when bet, and only 0.36% above the closing line. The thesis expected +1% to +3%. The same check on favourites gave +2.08%. So a long soft draw price is mostly followed by a longer closing price, which says that the soft bookmaker was often right.
- **There was no return after 2017.** From 2018 to 2025, 5,823 bets returned +0.07%.
- **The larger excess did not pay more, except at the top.** From 1% to 6% above the fair odds, the return does not rise with the excess. The 312 bets at 6% or more carry a large return, on a small sample.
- **Štrumbelj's draw bias is small here.** Over the 62,784 matches with Pinnacle's prices, 27.2% were drawn, against a scaled probability of 27.0%. That is far less than a soft bookmaker's margin.
- **The stake is too large for this bet.** Flat 1% stakes on up to 24 draws in one day, at odds near 3.7, gave a 92% drawdown. A smaller stake would shrink the drawdown and leave the return per unit staked as it is. So the stake is not the reason that the claim lacks support.

## What the unit had to do without

- **Pinnacle after 22 July 2025.** The 2025/26 season has no bets.
- **Prices with a time.** The files give one pre-closing price for each bookmaker. The test can't tell a slow price from an error in the file, or whether a trader could still get it.
- **Stake limits.** The test assumes that each soft bookmaker takes each bet at its quoted price. Soft bookmakers limit the accounts of bettors who win.

No dataset is recorded under `wanted`. The entries of `football-draws-other-divisions` (exchange draw prices) and `football-favourites-pinnacle-value-all-divisions` (prices with timestamps) already ask for both.

## Literature issues

None opened. Štrumbelj (2014) and football-data.co.uk already have pages in `docs/literature/`. This was an unattended run, which does not search the web.
