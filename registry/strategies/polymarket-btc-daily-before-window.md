# Buy the cheap side of Polymarket's daily Bitcoin market before its window opens

Draw `draw-1227104636`: an explore draw for a daily strategy in the prediction markets market. Its first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. This unit uses the suggested `POLYMARKET-BTC-DAILY`, in hours that no unit has traded: the hours before the market's window opens. This thesis was written before any test.

What I read before it, and so what this thesis may have seen:

- The write-ups of `polymarket-btc-daily-fair-value`, `polymarket-btc-release-day-underdogs` and `polymarket-btc-daily-quiet-jump-fade-early-exit`, and the one-line results of the other Polymarket Bitcoin units. Each of them trades a market after its first noon.
- A count of the trades before each market's first noon, to check that the rule can trade. I read no price and no payout in those hours. Of 652 markets, 531 have a trade before the 00:00 UTC decision, with a median of 3 trades. 645 have a trade from the decision to the first noon, with a median of about 30.

## In brief

- **Claim:** Before its window opens, each side of Polymarket's daily Bitcoin market is worth about 50c, so a side at 47c or less is too cheap.
- **Rule:** At 00:00 UTC, in the market whose first noon is later that day, buy a side at 47c or less with 5% of the bankroll until that noon, and hold it.
- **Result:** Sharpe -1.26 and -5.2% a year, against bills' +4.0% a year, from 2025 to 2026, with a drawdown of 17.3%; rejected.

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

## The test

The thesis above was committed before any test, and no parameter changed after it. `uv run python scripts/backtest.py polymarket-btc-daily-before-window` replayed the rule on the 652 days from 2025-03-16 to 2026-12-27. The contracts were refreshed from the Volume on 2026-12-27. The rule is `open_familyoffice/strategies/polymarket/daily/polymarket_btc_daily_before_window.py`, with its tests in `tests/test_polymarket_btc_daily_before_window.py`. It is the first trial of its family.

The figures for each position come from a separate script that reads the same trades. It fills each order with a fixed budget of $5,000, so its dollars differ a little from the replay's, whose budget follows the bankroll.

## The result

The verdict is **rejected**. The bankroll lost 5.2% a year, against bills' +4.0% a year, with a Sharpe ratio of -1.26, a Sortino ratio of -1.34 and a drawdown of 17.3%. These returns are net of costs and before UK tax. Three checks failed:

- **Deflated Sharpe ratio:** 0.046, under the level of 0.95, over 1 trial.
- **StepM:** at a family-wise error of 10%, it doesn't reject a zero alpha.
- **Excess after costs and tax:** the mean excess over bills is below 0.

**The thesis is refuted by its own test.** The return on the money staked is -57.6%, and the bankroll earned less than bills. But 23 bets are too few to measure the size of a loss or a gain:

| Measure | Value |
|---|---|
| Orders, all filled in full or in part | 23, of which 21 bought Down |
| Mean last price of the side bought | 44.5c |
| Mean fill price, with the fee | 49.5c |
| Won | 9 (39%) |
| Return on each dollar staked | -57.6% ($15,643 lost on $27,158) |
| Mean return of a position, each counted the same | -21.7% (t = -1.04) |
| Bootstrap 95% interval of that mean | -57.2% to +21.2% |
| Standard deviation of a position's return | 100% |
| Median return of a position | -100% |
| Median cost of a position | $503 |

What the prices show is clearer than the profit:

- **The market already knows that the bet is a coin flip.** 531 markets had a trade before the decision. In 507 of them (95%), the last Up price was within 2c of 50c. Up won 50.6% of 650 settled markets. So the thesis was right about the value, and wrong that traders pay away from it.
- **A cheap last price was not a price that anyone could buy at.** The mean last price was 44.5c, but the fills cost 49.5c. So about 5.0c of the gap of 5.5c was gone. In one market the last Down price was 3c, and the fills cost 50.1c. These were stray prints, or takers who hit a wide book.
- **The losses are mostly chance.** At a cost of 49.5c for a side worth about 50c, the rule had almost no edge to win or lose. 9 wins of 23 is 1.0 standard error below the price. The four largest positions, in the thickest books, all lost. They gave $15,093 of the net loss of $15,643.
- **The errors that exist lean towards Up.** Up was dear in 21 of the 23 orders. That fits traders who buy Up for exposure to Bitcoin, but it is too rare and too small to trade.

The spec has no `source`, so there is no after-the-source check.

## What it had to do without

- **An order book.** The last trade at 00:00 UTC can be hours old: the median before an order was 4.5 hours. The bid and the ask would show at once that no side was for sale at 47c. The `wanted` entry in the spec asks for it.
- **A longer sample.** The series starts in March 2025, so the test covers no crisis window.

## Literature

The three sources are already in `docs/literature/`. This unattended run read no new source, so it opened no literature issue.
