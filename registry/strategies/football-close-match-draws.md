# Back the draw when the market sees two evenly matched teams

Draw `draw-1203055910`: an explore draw for a daily strategy in the sports betting market. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The daily horizon is the rule's clock: it reads only each fixture's own pre-match prices on its day.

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
