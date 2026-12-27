# Buy the cheap side of Polymarket's daily Bitcoin market before its window opens

Draw `draw-1227104636`: an explore draw for a daily strategy in the prediction markets market. Its first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. This unit uses the suggested `POLYMARKET-BTC-DAILY`, in hours that no unit has traded: the hours before the market's window opens. This thesis was written before any test.

What I read before it, and so what this thesis may have seen:

- The write-ups of `polymarket-btc-daily-fair-value`, `polymarket-btc-release-day-underdogs` and `polymarket-btc-daily-quiet-jump-fade-early-exit`, and the one-line results of the other Polymarket Bitcoin units. Each of them trades a market after its first noon.
- A count of the trades before each market's first noon, to check that the rule can trade. I read no price and no payout in those hours. Of 652 markets, 531 have a trade before the 00:00 UTC decision, with a median of 3 trades. 645 have a trade from the decision to the first noon, with a median of about 30.

## The claim

Before its window opens, Polymarket's daily Bitcoin market has no information about its result beyond Bitcoin's drift. So each side is worth very nearly 50c, and a side that trades at 47c or less is too cheap.

## The mechanism

Each market asks whether Bitcoin's price at noon New York time is above its price at noon the day before. It opens about a day before that first noon. Until the first noon, the price to beat is not known. Bitcoin's move so far doesn't count, because it moves the price to beat by the same amount. What is left is the sign of a future one-day return, which is close to a fair coin.

A trader can still pay more than 50c for a side. One who sees Bitcoin rise can expect the rise to go on, or can think that today's move already counts. One who wants exposure to Bitcoin can buy Up at any price near 50c. Their buying makes the other side cheap. The book is thin in these hours, so a small order moves the price, and few traders watch it.

Who loses: the takers who buy the dear side early, and the makers whose quotes follow them.

It may fail for these reasons, known before the test:

- The last trade before 00:00 UTC can be hours old, or a taker's hit on a wide book. Then nobody can buy at that price, and the fills come nearer 50c.
- Bitcoin's direction can be a little predictable from its past move. Then a price away from 50c is right.
- The fair value is known, but each payout is still a coin flip. An edge of 3 to 5 points needs several hundred bets to show.

## The sources

- `docs/literature/kalshi-makers-takers.md` (Bürgi, Deng and Whelan, 2025): takers lose more than makers on Kalshi. A crowd of takers on one side is the loser that this rule needs.
- `docs/literature/polymarket-efficiency.md` (Kampakis, Sun and Firoozye, 2026): Polymarket's pricing errors gather in thin markets. Its sample leaves out the daily "Up/Down" series, so it doesn't speak to these markets.
- `docs/literature/prediction-market-calibration.md` (Page and Clemen, 2013): prices are biased towards 50% far from resolution. That bias runs against this rule, because it would leave no price far from 50c.

No source states this rule. It is this run's own argument from the contract's terms, so the spec has no `source`. It revises no unit: `polymarket-btc-daily-fair-value` compares the price with a model of Bitcoin's move since the first noon, and this rule trades only before there is such a move. So it starts its own family.

## What the dependency graph says

The graph has no edge to or from `POLYMARKET-BTC-DAILY`, and `docs/tickers/` has no report on it. The thesis uses no edge.

## The exact rule

- **Markets:** Polymarket's `btc-up-or-down-daily` series (`POLYMARKET-BTC-DAILY`). Yes is Up. The two noons come from the market's recorded close, as in `polymarket-btc-daily-fair-value`.
- **Decision:** at 00:00 UTC each day, for each open market whose first noon is after the decision and at most one day after it. That noon is 16 or 17 hours later.
- **Signal:** the market's last traded Up price. When Up is at `high` = 0.47 or less, buy Up. When Down, which is 1 less the Up price rounded to the cent, is at 0.47 or less, buy Down. Otherwise, or with no trade yet, buy nothing.
- **Stake:** `stake` = 5% of the bankroll for each market, as in the other daily units.
- **Fill:** as a taker, at later trades in which a taker bought the same side, with Polymarket's fee. The order stops at the first noon, so no fill comes from inside the window. What is not filled by then is cancelled.
- **Exit:** none. Each contract is held to its resolution.
- **Benchmark:** cash.

The 3c gap is chosen before the test: it is more than the fee and about the 2c that a fill cost in `polymarket-btc-daily-fair-value`. No other value will be tried.

## The result expected, and what refutes it

- **Expected:** the sides bought win about 50% of the time, at a mean fill price below 48c, and the return on the money staked is above 0 after fees.
- **Refuted:** the return on the money staked is 0 or less after fees, or the mean fill price with fees is 50c or more, or the bankroll earns no more than bills. A win rate far below 50% would say that the early price does hold information.
