# Rest maker bids at the gaps between thresholds of Kalshi's Fed, CPI and payrolls ladders

Draw `draw-1210171933`: a revise draw for a quarterly strategy in the prediction markets market. It revises `kalshi-ladder-arbitrage`, and is a new trial in that family. This thesis was written before any test.

## In brief

- **Claim:** Maker bids that keep the gap between crossed Kalshi thresholds pay more than bills after fees.
- **Rule:** In a ladder's last 92 days, on a gap of 5c or more, bid yes on the lower and no on the higher threshold at their last prices, 2% each.
- **Result:** Sharpe -0.40 and +3.4% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 1.2%; rejected.

## What failed in the unit it revises

`kalshi-ladder-arbitrage` bought each leg of a crossed pair as a taker, at the prices of the next day's taker trades. It was rejected: +3.3% a year against bills' +3.7%. Its write-up found two faults:

1. **The gaps were not there to take.** In 35 of the 36 pairs whose two legs filled, the two taker prices with the fees added to more than $1 (median 17.4c more). The last trades showed a gap, and the next takers paid a price that had closed it.
2. **The legs filled apart.** In 94 of 130 pairs only one leg filled, and those lone legs lost 41.9% on each dollar.

This revision addresses the first fault. It does not take the gap. It offers to buy each leg at the price that keeps the gap. The second fault stays, and this test measures how much of it the maker legs carry.

## The claim

When a higher threshold's last trade is 5c or more above a lower threshold's in a Kalshi ladder, rest a maker bid for yes on the lower threshold at its last traded yes price, and a maker bid for no on the higher threshold at its last traded no price. A pair whose two bids fill costs at most $1 less the gap, with Kalshi's maker fee, which is a quarter of the taker fee. The return on the money staked, after fees, is above the bill rate.

## The mechanism

Yes on the lower threshold L and no on the higher threshold H pay at least $1 together whatever the number is, and $2 when the number falls between them. When the two legs cost a + (1 − b) with b − a ≥ 0.05, the pair earns the gap at least.

Each threshold is its own order book. A trader who sells yes on L, or buys yes on H, trades only that book. A maker bid at the price of the last trade is filled when such a trader comes to the book again. The parent unit showed that the next takers' prices did not keep the gap. A maker does not pay those prices: the replay fills a bid only when a taker sells through it, at the bid's own price. So the pairs that fill keep the gap by construction. The losers are the traders who sell yes on L, or buy yes on H, at a price that the other book already contradicts.

The risk is adverse selection. A bid on yes-L fills when a taker sells yes-L, which is more likely when news lowers the number. A bid on no-H fills when a taker buys yes-H, which is more likely when news raises it. News moves the whole ladder one way, so the two bids tend to fill on different news, and a lone leg fills on news against it.

## The sources

- Saguillo, Ghafouri, Kiffer and Suarez-Tangil (2025), "Unravelling the probabilistic forest: arbitrage in prediction markets", arXiv:2508.03474, reviewed in `docs/literature/prediction-market-arbitrage.md`. Its sample end is 2025-04-01, and version 1 was published on 2025-08-05. It keeps opportunities worth $0.05 or more on the dollar. This unit keeps that gap.
- `docs/literature/kalshi-makers-takers.md` reviews the evidence that Kalshi's makers earn what its takers lose. That is why the legs here rest on the book.
- `kalshi-ladder-arbitrage`'s write-up, for the two faults above.

## What the dependency graph says

`registry/graphs/all.json` (built 2026-12-08) has none of `KALSHI-FED`, `KALSHI-CPI` or `KALSHI-PAYROLLS` as a member, so no edge goes into or out of them. There is no research report `docs/tickers/KALSHI-*.md`. So the thesis uses no edge of the graph, and none agrees or disagrees with it.

## The exact rule

The parent's rule and parameters are kept, so that the only change is how each leg is bought.

- **Markets:** each Kalshi market of `KALSHI-FED`, `KALSHI-CPI` and `KALSHI-PAYROLLS` whose id ends in a threshold. The markets of one series that close at the same time form one ladder.
- **When:** each day at 00:00 UTC, for each ladder whose markets close within 92 days (`days_to_close: 92`).
- **Prices:** each market's last traded yes price, only when that trade is at most 3 days old (`fresh: 3`).
- **Signal:** a pair of thresholds L < H in which H's price is above L's by 5c or more (`gap: 0.05`). Within a ladder, the pairs are taken from the largest gap down, and each market is in at most one pair a day.
- **Orders:** a bid for yes on L with its limit at L's last yes price, and a bid for no on H with its limit at 1 less H's last yes price. Each leg spends 2% of the bankroll (`stake: 0.02`). The replay fills each as a maker for one day, only at later trades in which a taker sold through the limit, and charges Kalshi's maker fee. The rule posts the bids again each day while the gap stands. The replay buys a market at most once, and holds it to its payout.
- **Benchmark:** cash.

## The result expected, and what refutes it

Expected: the pairs whose two legs fill earn on every pair. The return on each dollar staked after fees is positive, and the return a year is above bills', with a Sharpe ratio above zero after the bill rate.

Refuted: a return a year at or below bills', or a return on each dollar staked at or below zero. That would say the lone maker legs, filled on news against them, lose more than the filled pairs earn.

## The test

`scripts/backtest.py kalshi-ladder-maker-arbitrage` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's `KXFED`, `KXCPI` and `KXPAYROLLS` markets, from July 2021 to 10 December 2026, on the same stored pull as the parent. The rule is `open_familyoffice/strategies/kalshi/kalshi_ladder_maker_arbitrage.py`. It calls the parent's `step`, and gives each order a limit at its side's last traded price. Its tests are in `tests/test_kalshi_ladder_maker_arbitrage.py`. `scripts/backtest.py kalshi-ladder-maker-arbitrage --family` then reran the family, so that `kalshi-ladder-arbitrage`'s record counts 2 trials. Its verdict stays rejected.

The breakdown of pairs below comes from the same replay, with each fill recorded with the pair whose order it filled. It is not a further trial. The same count on the parent is in the table too. It counts a pair by its two markets, whatever day each leg filled, so the parent's counts differ from those in its own write-up (130 pairs there).

## The result

**Rejected.** The bankroll earned +3.4% a year, against bills' +3.7% a year. Its Sharpe ratio was -0.40 and its drawdown 1.2% (`backtests/kalshi-ladder-maker-arbitrage.json`). The deflated Sharpe ratio is 0.12 against the level of 0.95, over the family's 2 trials, and StepM doesn't reject. The mean excess over bills is below 0. The position check fails: the mean gross exposure was 0.12%, under the least of 1%. Of 940 orders, 95 filled as makers. Fees were 0.07% of the starting capital, against 1.0% for the parent.

The thesis did not hold. The 91 settled legs lost 27% on each dollar staked, where the parent's settled taker legs lost 8% in the same count.

| Pairs | Maker (this unit) | Return on each dollar | Taker (parent) | Return on each dollar |
| --- | --- | --- | --- | --- |
| Both legs filled | 14 | +53.8% | 45 | +8.5% |
| One leg filled | 67 | -70.6% | 76 | -60.9% |

The maker bids fixed the first fault. A pair whose two legs filled cost a median of 92.4c for $1 or more of payout, with the fees, where the parent's cost $1.17. Only 2 of the 14 cost more than $1, and each of those had legs filled from orders on different days, at different limits. So when both bids filled, the pair kept the gap, and earned on it.

But the bids made the second fault worse. Only 14 of 81 pairs filled on both legs, against 45 of 121 for the parent. A lone maker leg lost 70.6% on each dollar, more than a lone taker leg. That is the adverse selection that the thesis named: a bid fills when a taker sells through it, and that taker most often knows that the number has moved against the leg. A move of the whole ladder fills one bid and leaves the other far from the price.

Most legs were in the CPI (57) and payrolls (26) ladders, and 12 in the Fed's.

**After the source.** The paper's sample ends on 1 April 2025. Only 9 of the 81 pairs came before that date. Over the 618 days after it, the Sharpe ratio was +2.94 against bills, but the mean excess over bills was -0.001% a day. So the rule did not earn after the source either.

## What it had to do without

- Trades alone, not the order book. The replay fills a bid only when a later trade goes through its limit, not at the limit, because the queue ahead of it is unknown. So it fills fewer bids than a live maker, and the bids that it fills are the ones that a large move went through. With the book's quotes and sizes, a fill at the limit could be modelled, and the second leg could be bid at once when the first one fills.
- No order across two markets. Kalshi fills each leg in its own book, so a lone leg is a bet on the number. A rule that bids the second leg only after the first one fills, or that sells a lone leg, needs fills that the rule can see. The replay's `step` sees the open contracts, but not its own fills.
- A short sample with no crisis.

## Literature

The thesis rests on Saguillo, Ghafouri, Kiffer and Suarez-Tangil (2025), which `docs/literature/prediction-market-arbitrage.md` already reviews, and on `docs/literature/kalshi-makers-takers.md`. No new source was cited, so no literature issue was opened.

**Note, 2026-12-24 (`draw-1224120752`): the family now has three trials.** `kalshi-ladder-taker-side-arbitrage` reads each gap only from trades in which a taker bought the side that the leg buys. It was rejected too, at a Sharpe ratio of -0.75. The rerun gives this unit a deflated Sharpe ratio of 0.061 over 3 trials, against 0.105 over 2 trials. Its verdict, rejected, did not change.
