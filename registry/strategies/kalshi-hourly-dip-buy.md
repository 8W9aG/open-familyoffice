# Buy the side of a Kalshi Fed, CPI or payrolls market that has just fallen to its five-day low

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1203144410`: an explore draw for an hourly strategy in the prediction markets market. This thesis was written before any test. The draw suggested Polymarket's daily Bitcoin markets first, but the contract replay can't replay Polymarket yet: its fills can revert on-chain (#1490), and its trades record a side differently (`open_familyoffice/betting/event_replay.py`). So this unit uses Kalshi's macro markets, which the replay reads. It is the first hourly unit on prediction markets. The replay decided once a day, so it first had to decide once each period of the strategy's horizon (a harness change in its own PR).

The existing Kalshi units buy by a price level (the favourites units), by a week's move (`kalshi-momentum`), by taker flow (`kalshi-taker-flow-fade`) and by gaps in a ladder (the arbitrage units). This unit buys a short-run low, the dip that Dujava (2026) buys on Polymarket.

## In brief

- **Claim:** A Kalshi Fed, CPI or payrolls price at its five-day low is too low, so the side at its low wins more often than its price says.
- **Rule:** Each hour, in a market's last 30 days, buy the side that just traded at its five-day low, from 15c to 85c, with 2% of the bankroll, and hold it.
- **Result:** Sharpe -0.58 and +1.6% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 7.6%; rejected.

## The claim

When a Kalshi Fed, CPI or payrolls market trades one side at its lowest price of the last five days, that price is too low. Buy that side within the hour, as a taker who pays the fee, and hold it to settlement. The return on the money staked, after Kalshi's fees, is above the bill rate.

## The mechanism

A new low in a thin market often comes from one impatient seller, not from news. The seller pays for immediacy, and the price returns when the book refills. Dujava (2026) finds this mean reversion in Polymarket binary contracts sampled every 10 minutes: buying at the X-day rolling minimum beat buy-and-hold before costs. The losers are the impatient sellers who dump a side into a thin book. Here the rule doesn't sell after a few days, as Dujava's does, because the replay can't sell before settlement. So the claim is stronger: the dip's price is below the side's chance of winning, not only below the price a few days later.

`kalshi-momentum` found that a week's large move in payrolls and Fed markets mostly reversed, and that one in CPI markets continued. That points both ways for this rule, which is why the rule was fixed before the test, over all three series.

## The sources

- Dujava, C. (2026), "Exploiting mean-reversion in decentralized prediction markets: evidence from Polymarket binary contracts", Quantpedia blog, reviewed in `docs/literature/polymarket-mean-reversion.md`. Its prices run to 1 January 2026, its sample end. It was published on 17 April 2026. Its rule buys when the price is at or below its X-day rolling minimum, with X of 5, 10 or 20 days, and sells Y days later. At 0.1% a trade, most variants lost. It tested three contracts, and none of their events happened.
- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: takers lose on Kalshi on average, so any edge here must pay a taker's fee.

## The exact rule

- Series: Kalshi's `KXFED`, `KXCPI` and `KXPAYROLLS` markets, with their earlier series, as their tickers name them.
- Decision: once an hour, on the hour (UTC), for each market that is open and closes within `days_to_close` = 30 days. Each market is bought at most once.
- Fresh: only a side that traded in the last `fresh` = 1 hour. That trade's price, for that side, is p.
- Low: m is the lowest price of that side in the market's trades from `lookback` = 5 days before the decision to `fresh` before it. A market with no trade before that hour in the window is skipped. If p ≤ m, the side is at its five-day low.
- Price band: only p from `low` = 0.15 to `high` = 0.85. This keeps the rule off the favourites and longshots, which the favourites units test. When both sides qualify, which can't happen in a binary market with one price, the yes side is taken.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one hour. Kalshi's taker fee is paid on each fill.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day, and the returns are daily.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: a side bought at its five-day low wins more often than its price says, by a few cents a contract, enough to pay the taker's fee: a return on the bankroll a little above bills.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. A loss on each dollar staked would say that the low was news, not a seller's impatience.

## The test

`scripts/backtest.py kalshi-hourly-dip-buy` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's `KXCPI`, `KXPAYROLLS` and `KXFED` markets, from July 2021 to 3 December 2026. The replay decided each hour, with the change of #1715: until then it decided once a day. Positions are marked and settled at 00:00 UTC, so the returns are daily (1,981 periods). The data are the stored pull that the earlier Kalshi units read. The rule is `open_familyoffice/strategies/kalshi/trading/kalshi_hourly_dip_buy.py`, with its tests in `tests/test_kalshi_hourly_dip_buy.py`.

One detail of the rule was fixed while its tests were written, before the run: the window of earlier trades ends strictly before `fresh`. So the last trade can't be its own low.

## The result

**Rejected.** The bankroll earned +1.6% a year, against bills' +3.7% a year. Its Sharpe ratio was -0.54, its drawdown 7.6%, and its mean gross exposure 0.80% (`backtests/kalshi-hourly-dip-buy.json`). The deflated Sharpe ratio is 0.10 against the level of 0.95, StepM doesn't reject, and the mean excess over bills is below 0. Of 11,168 orders, 456 filled at later taker trades within the hour. Most orders were the same dip seen again in the next hours with no fill. Fees were 2.2% of the starting capital.

After the source's sample end, 1 January 2026, the `after the source` check reads 336 days. The mean excess over bills there is +0.003% a day, with a Sharpe ratio of +0.97 on that check's basis. That is 11 months, and it doesn't change the result over the whole span.

The thesis did not hold. Of the 456 positions, 444 settled. Their side won 52.5% of the time at a mean cost of 58.9c a contract with the fee, and they lost 9.9% of each dollar staked. A side at its five-day low was priced about right, or too high, and the fee made it a loss. By series (wins are positions that paid anything; the return is on the dollars staked):

| Series | Positions | Mean cost with fee | Won | Return on each dollar |
| --- | --- | --- | --- | --- |
| CPI | 195 | 53.7c | 52.3% | -4.0% |
| Payrolls | 222 | 59.7c | 51.8% | -15.1% |
| Fed | 27 | 75.3c | 59.3% | -11.5% |

On CPI, yes bought at its low earned +12.0% a dollar, and no bought at its low lost 31.7%. On payrolls, both sides lost. No series earned as a whole. The new low was often news: a side that fell to its low went on to lose. That agrees with `kalshi-momentum`, where CPI moves continued. Dujava's rule sold a few days later, and this one holds to the payout, so it tests whether the dip is below the chance of winning, not whether the price bounces. This replay can't test the bounce, because it can't sell before settlement.

## What it had to do without

- Trades alone, not the order book. A low is read from the last trade, which may be one small trade, and most orders found no later taker trade on their side within the hour.
- No exit before settlement. Dujava's rule sells after a few days. This replay holds each contract to its payout.
- Polymarket. The draw suggested Polymarket's daily Bitcoin markets, which the replay can't read yet (#1490).
- A short sample with no crisis, and few Fed positions.

## Literature

- Dujava (2026) is reviewed in `docs/literature/polymarket-mean-reversion.md`, so no new issue was opened.
