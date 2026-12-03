# Back the draw when the market sees two evenly matched teams

Draw `draw-1203055910`: an explore draw for a daily strategy in the sports betting market. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The daily horizon is the rule's clock: it reads only each fixture's own pre-match prices on its day.

## In brief

- **Claim:** In a match that the market sees as close, the draw is too long, so backing it returns more than its cost.
- **Rule:** Bet one unit on the draw at the best pre-match price when the market's home and away win probabilities differ by less than 0.10.
- **Result:** Sharpe -0.05 and -4.5% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 98%; rejected.

## The claim

No strategy in the registry bets on the draw. In a match that the market thinks is close, the draw is the most likely single result it can have, and its odds are too long. So back the draw, one unit, at the best pre-match price among individual bookmakers, in each league match where the market's home and away win probabilities differ by less than 0.10. Over the five divisions of the draw's suggestions (the Bundesliga, La Liga, the Segunda División, Serie B and the Greek Super League), the return per unit staked is above 0.

## The mechanism

Bettors bet on a team to win much more than on a draw. Few bettors back the draw for fun: a draw is not a side to support. Lezana (2026) calls this a "fear of the draw", and finds abnormal returns from bets on draws and away teams when a model's probabilities are compared with the odds. A bookmaker who balances its book on the volume of bets puts less margin on the outcome that few people back, or keeps the draw price near a fixed level for every match. When the two teams are close, the true draw probability is at its highest, so a draw price near a fixed level is then too long. The second divisions (Serie B and the Segunda División) have many draws, which makes the error larger if the price does not follow the league's draw rate. The ones who lose to the rule are the bettors who back one side of a close match at a price that has the margin the draw does not carry.

## The sources

- Lezana, B. (2026), "Fear of the Draw, Consumption and Mistaken Heuristics: Profit Opportunities in the Football Betting Market", Journal of Sports Economics 27(5), 548 to 596, doi:10.1177/15270025261438385. Its abstract says that its strategy "consistently yields abnormal returns, particularly for draws and away teams", on English Premier League data with checks on other European leagues. The abstract does not state the sample's seasons or a publication day, and gives no odds threshold. So this unit sets no `source` dates and has no after-the-source split. The rule below is this unit's own, not the paper's.
- A draw bias in the English fixed-odds market from 2002 to 2006: draws returned more than home and away bets, though still below 0 (a working paper at core.ac.uk; the PDF could not be read, so no detail is used here).
- `football-away-favourites`, on the same five divisions with the same best-price rule for the bet, was rejected.

## The exact rule

- Tickers: D1, SP1, SP2, I2 and G1 from football-data.co.uk, on pre-closing odds.
- Market probabilities: for each outcome, the mean of 1 over the odds across the individual bookmakers that quote all three prices, scaled to sum to 1.
- Close match: the absolute difference between the home and the away probability is less than `max_gap: 0.10`. For a match with a draw probability near 0.28, this is roughly a home probability from 0.31 to 0.41.
- Best price: the highest draw odds among the individual bookmakers in the file (Bet365, Pinnacle, William Hill, Bet&Win, Interwetten and the rest), not the `Avg` or `Max` summaries and not the Betfair exchange.
- Bet: one unit, 1% of the bankroll, on the draw of every close match, at its best price. Home and away wins are not bet.
- Forecast for the scoring checks: the market probabilities above.
- Benchmark: cash.
- Parameters: `max_gap: 0.10`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0 on the draw bets. A weaker result that still supports the mechanism: the draw bets lose less per unit staked than random bets and than the favourite bets of `football-away-favourites`.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level.

## The result

Rejected. Run on 2000-08-11 to 2026-05-31, 4,676 match dates, with 11,344 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -0.3% | Random bets: -7.8%; the favourite at the average price: -5.2% |
| Mean closing line value | -1.0% | 36.4% of bets beat the closing line |
| Bankroll Sharpe ratio | -0.05 | — |
| Return a year | -4.5% | Cash: +1.9% |
| Max drawdown | -97.6% | — |
| Deflated Sharpe ratio | 0.52 | Level 0.95 |
| Mean bookmaker margin | 6.3% | — |

A diagnostic outside the harness took every match with a best price and found the return per unit staked of a draw bet at the best price, by the gap between the home and the away probability. Its "gap below 0.10" row is the unit's 11,344 bets. These rows are not trials and do not count in the ledger. They are hints for a revision, which would be a new trial in this family.

| Draw at the best price | Bets | Return per unit | Draw rate |
| --- | --- | --- | --- |
| Gap below 0.05 | 5,374 | +1.7% | 32.6% |
| Gap below 0.10 (the rule) | 11,344 | -0.3% | 31.9% |
| Gap 0.10 to 0.20 | 10,760 | +1.0% | 31.9% |
| Gap 0.20 to 0.35 | 12,190 | -4.3% | 28.7% |
| Gap 0.35 or more | 11,593 | -12.2% | 20.3% |

| The rule's bets | Bets | Return per unit | Draw rate |
| --- | --- | --- | --- |
| D1 | 1,890 | -3.8% | 27.9% |
| SP1 | 2,112 | -0.1% | 30.4% |
| SP2 | 3,433 | -2.6% | 32.0% |
| I2 | 2,984 | +2.2% | 34.4% |
| G1 | 925 | +6.6% | 34.3% |
| To 2012 | 5,397 | -5.5% | 31.2% |
| From 2013 | 5,947 | +4.3% | 32.4% |

- **It loses, but only just.** The draw in a close match, at the best price, loses 0.3% per unit staked. That is far better than random bets (-7.8%) and favourites (-5.2%), and the best result of the football units on these divisions. But it is not above 0, and the deflated Sharpe ratio is 0.52, below 0.95.
- **The weak form holds.** The draw bets lose much less than random bets and the favourites. The draw is priced close to fair in close matches. The draw loses more and more as the match becomes lopsided (-12.2% when the gap is 0.35 or more). That is a favourite-longshot bias on the draw, not a draw bias.
- **The gain is late, and may be the best price.** The rule's bets lost 5.5% to 2012 and won 4.3% from 2013. football-data's files list more bookmakers in later seasons, so the best of them is a better price. This split was chosen after the test, so it is a hint, not evidence.
- Its closing line value is -1.0%, and only 36.4% of its bets beat the closing odds. The draw price shortens little before kickoff, so the market does not move toward the bet.
- The leagues with the most draws (Serie B and the Greek Super League, about 34%) are the ones where the bets won. The Bundesliga, with the fewest draws in close matches (27.9%), lost the most. This fits a draw price that does not follow each league's draw rate, but each league's sample is small.
- There is no after-the-source check: the source states no sample end.
- The thesis did not hold. The return is not above 0, and the deflated Sharpe ratio is below the level.

## What it did without

- **A source rule.** Only Lezana's (2026) abstract was read, and it gives no threshold. The gap of 0.10 is this unit's own, chosen before the test. No other value was run.
- **The exchange.** The Betfair exchange is left out, as in the sibling units, because of its commission. An exchange's draw price is often the best one in a close match.
- **League draw rates.** The rule does not read each league's or each team's past draw rate. A revision could bet only where the market's draw probability is below the league's recent draw rate in close matches.

## Literature issues

- Issue #1590: Lezana (2026), the mechanism's source.
