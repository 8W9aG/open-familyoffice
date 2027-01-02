# Buy a Kalshi Fed, CPI or payrolls side at its five-day low, only between releases

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1203192611`: a revise draw for an hourly strategy in the prediction markets market. It revises `kalshi-hourly-dip-buy` as a new trial in its family. This thesis was written before any test.

`kalshi-hourly-dip-buy` bought a side at its five-day low in each market's last 30 days and held it to the payout. It was rejected: the sides it bought lost 9.9% of each dollar staked, and its write-up concluded that the new low was often news, not a seller's impatience. This revision keeps that rule and changes one thing: it doesn't buy in a market's last 7 days, when the news about the release arrives. The breakdown of the earlier trial by days to close was not read before this thesis was written.

## In brief

- **Claim:** A Kalshi Fed, CPI or payrolls side at its five-day low between releases is priced below its chance of winning.
- **Rule:** Each hour, from 30 to 7 days before a market closes, buy the side that just traded at its five-day low, from 15c to 85c, with 2% of the bankroll, and hold it.
- **Result:** Sharpe -0.25 and +2.9% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 4.3%; rejected.

## The claim

A side of a Kalshi Fed, CPI or payrolls market that trades at its lowest price of the last five days, from 30 to 7 days before the market closes, is priced below its chance of winning. Bought within the hour as a taker who pays the fee and held to settlement, it earns more than the bill rate on the bankroll.

## The mechanism

The mechanism of `kalshi-hourly-dip-buy` is that one impatient seller pushes a thin market to a new low, and the price is then too low. Its result says that a new low was often news instead. The news on a CPI print, a payrolls report or an FOMC decision comes mostly in the week before it: the other indicators of the month (ADP's payrolls, jobless claims, the Cleveland Fed's inflation nowcast) and, for the Fed, the last speeches before the blackout and the press's reports on the decision. Between releases, little of this arrives, so a fall to a new low is more often order pressure than news. The losers are the sellers who dump a side into a thin book between releases, when there is no new reason to.

## The sources

- Dujava, C. (2026), "Exploiting mean-reversion in decentralized prediction markets: evidence from Polymarket binary contracts", Quantpedia blog, reviewed in `docs/literature/polymarket-mean-reversion.md`. Its prices run to 1 January 2026, its sample end. It was published on 17 April 2026. It buys a binary contract at its X-day rolling minimum.
- `kalshi-hourly-dip-buy`, the unit that this revises, and its write-up's conclusion that the low was often news.
- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: takers lose on Kalshi on average, so the edge must pay a taker's fee.

## The exact rule

The rule of `kalshi-hourly-dip-buy`, with one more condition:

- Series: Kalshi's `KXFED`, `KXCPI` and `KXPAYROLLS` markets, with their earlier series.
- Decision: once an hour, on the hour (UTC), for each open market that closes from `min_days` = 7 to `days_to_close` = 30 days after the decision. Each market is bought at most once.
- Fresh: only a side that traded in the last `fresh` = 1 hour, at price p.
- Low: m is the lowest price of that side in the market's trades from `lookback` = 5 days before the decision to strictly before `fresh` before it. With no such trade, the market is skipped. If p ≤ m, the side is at its five-day low.
- Price band: p from `low` = 0.15 to `high` = 0.85.
- Stake: `stake` = 2% of the bankroll per market.
- Fill: as a taker, at later trades in which a taker bought the same side, within one hour, with Kalshi's taker fee.
- Exit: none. Each contract is held to its settlement. Idle cash earns the bill rate.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: the sides bought between releases win more often than their price says, enough to pay the fee, so the return on each dollar staked is above 0 and the bankroll earns a little more than bills.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. A loss on each dollar staked like the earlier trial's would say that the low between releases is news too, or that the dip is priced right.

## The test

`scripts/backtest.py kalshi-quiet-dip-buy` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's `KXCPI`, `KXPAYROLLS` and `KXFED` markets, from July 2021 to 3 December 2026, deciding each hour. Positions are marked and settled at 00:00 UTC, so the returns are daily (1,981 periods). The data are the stored pull that `kalshi-hourly-dip-buy` read. The rule is `open_familyoffice/strategies/kalshi/trading/kalshi_quiet_dip_buy.py`: it gives the parent's rule only the markets that close 7 days or more after the decision. Its tests are in `tests/test_kalshi_quiet_dip_buy.py`. The family now has two trials, and `kalshi-hourly-dip-buy`'s record was rerun to count both.

## The result

**Rejected.** The bankroll earned +2.8% a year, against bills' +3.7% a year. Its Sharpe ratio was -0.25, its drawdown 4.3%, and its mean gross exposure 0.75%, under the harness's least of 1% (`backtests/kalshi-quiet-dip-buy.json`). The deflated Sharpe ratio is 0.21 against the level of 0.95 over 2 trials, StepM doesn't reject, and the mean excess over bills is below 0. Of 7,179 orders, 345 filled at later taker trades within the hour. Fees were 1.8% of the starting capital.

After the source's sample end, 1 January 2026, the `after the source` check reads 336 days: a mean excess over bills of +0.009% a day and a Sharpe ratio of +1.45 on that check's basis. Before it, the mean excess was -0.004% a day. Eleven months don't change the result over the whole span.

The thesis did not hold, but the revision moved the way that its mechanism said. Of the 345 positions, 338 settled. Their side won 53.6% of the time at a mean cost of 56.5c a contract with the fee, and they lost 3.2% of each dollar staked, against 9.9% for the parent. Leaving out the last week took away some of the losses, but a dip between releases was still priced about right, and the fee made it a loss. By series (wins are positions that paid anything; the return is on the dollars staked):

| Series | Positions | Mean cost with fee | Won | Return on each dollar |
| --- | --- | --- | --- | --- |
| CPI | 165 | 57.2c | 53.3% | +10.3% |
| Payrolls | 147 | 55.0c | 52.4% | -15.9% |
| Fed | 26 | 60.6c | 61.5% | -11.8% |

CPI earned between releases, and the parent's CPI positions lost 4.0% a dollar. But the split by side is the same as the parent's: on CPI, yes at its low earned +26.8% a dollar, and no at its low lost 23.5%. Payrolls lost on both sides (yes -15.1%, no -16.9%), as in the parent. So what separates the dips is less the time to the release than the series and the side: a fall in the chance of a high CPI print reversed, and a fall in the chance of a low one did not. That split was found after the test, in 165 positions, so it is a hypothesis for a new trial, not a result.

## What it had to do without

- Trades alone, not the order book. A low is read from the last trade, and 95% of orders found no later taker trade on their side within the hour, which leaves the mean exposure under 1%.
- No exit before settlement. Dujava's rule sells after a few days. This replay holds each contract to its payout, so it can't test the bounce.
- The release dates themselves. The rule uses a market's close as the release, and 7 days as the week before it, which is fixed and not fitted.
- A short sample with no crisis, and few Fed positions.

## Literature

- Dujava (2026) is reviewed in `docs/literature/polymarket-mean-reversion.md`, and Bürgi, Deng and Whelan (2025) in `docs/literature/kalshi-makers-takers.md`, so no new issue was opened.
