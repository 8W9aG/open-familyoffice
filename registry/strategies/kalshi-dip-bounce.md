# Bid for a Kalshi Fed, CPI or payrolls side at its five-day low, and sell it five days later

Draw `draw-1204213705`: a revise draw for an hourly strategy in the prediction markets market. It revises `kalshi-hourly-dip-buy` as a new trial in its family, after `kalshi-quiet-dip-buy`. This thesis was written before any test.

Both earlier trials bought a side at its five-day low as a taker and held it to the payout. Both were rejected. Their write-ups found that a side at its low was priced about right against its chance of winning, and that the taker's fee made it a loss. Both said that they couldn't test Dujava's own rule, which sells a few days after the dip, because the replay couldn't sell before settlement. The replay can now sell (`Order.hold`, `open_familyoffice/betting/contract_fills.py`). This trial tests Dujava's rule as the source says it should trade: it rests a bid at the low as a maker, which pays Kalshi's maker fee and not the taker's, and it sells 5 days after the fill. It doesn't use the split by series and side that `kalshi-quiet-dip-buy` found after its test.

## In brief

- **Claim:** A Kalshi Fed, CPI or payrolls side at its five-day low rises over the next five days, by more than a maker's and a taker's fee.
- **Rule:** Each hour, in a market's last 30 days, rest a bid at a side's five-day low, from 15c to 85c, with 2% of the bankroll, and sell what fills five days later.
- **Result:** Sharpe -1.01 and +1.5% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 4.3%; rejected.

## The claim

When a Kalshi Fed, CPI or payrolls side trades at its lowest price of the last five days, the price rises over the next few days. A bid that rests at that low, and fills only when a seller trades through it, buys below the price five days later by more than the maker's fee and the taker's fee on the sale.

## The mechanism

A new low in a thin market often comes from an impatient seller. The seller pays for immediacy, and the price comes back when the book refills. The one who earns that payment is the trader whose bid the seller hits: a maker, not a taker who buys after the dip. The earlier trials bought as takers and held to the payout, so they tested whether the dip was below the chance of winning. This trial tests the bounce: whether the price five days later is above the fill. The losers are the sellers who dump a side into a thin book.

## The sources

- Dujava, C. (2026), "Exploiting mean-reversion in decentralized prediction markets: evidence from Polymarket binary contracts", Quantpedia blog, reviewed in `docs/literature/polymarket-mean-reversion.md`. Its prices run to 1 January 2026, its sample end. It was published on 17 April 2026. Its rule buys when the price is at or below its X-day rolling minimum and sells after exactly Y days, with X of 5, 10 or 20 and Y of 1, 2, 3 or 5. At no cost, which it calls passive limit-order execution, most variants beat buy-and-hold. At 0.1% a trade only the slow variants, with Y of 5, kept a positive return. This trial fixes X at 5, the family's lookback, and Y at 5, the slowest hold.
- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: takers lose on Kalshi on average, and makers lose less.

## The exact rule

- Series: Kalshi's `KXFED`, `KXCPI` and `KXPAYROLLS` markets, with their earlier series, as their tickers name them.
- Decision: once an hour, on the hour (UTC), for each market that is open and closes within `days_to_close` = 30 days. Each market is bought at most once.
- The dip: the same as `kalshi-hourly-dip-buy`. Only a side that traded in the last `fresh` = 1 hour, at a price p at or below its lowest price over the market's trades from `lookback` = 5 days before the decision to `fresh` before it, with p from `low` = 0.15 to `high` = 0.85.
- Entry: a maker's bid for that side at the limit p, with `stake` = 2% of the bankroll, for one hour. It fills only at a later trade in which a taker sold that side below p, at p, up to the trade's size. Kalshi's maker fee is paid on each fill.
- Exit: `hold` = 5 days after the last fill, the position is sold as a taker at the later trades, and Kalshi's taker fee is paid. A position not sold before the close is held to its payout.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day, and the returns are daily.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: a fill at the low is below the price five days later by more than about 2c a contract, the two fees, so the bankroll earns a little above bills.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. A loss on the round trips would say that a seller who trades through the low has news, and that the price goes on falling.

## The test

`scripts/backtest.py kalshi-dip-bounce --family` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's `KXCPI`, `KXPAYROLLS` and `KXFED` markets, from July 2021 to 4 December 2026, deciding each hour. Positions are marked and settled at 00:00 UTC, so the returns are daily (1,982 periods). The data are the stored pull that the earlier trials read. The rule is `open_familyoffice/strategies/kalshi/trading/kalshi_dip_bounce.py`: it takes the parent's orders and gives each one a maker's limit at the side's last traded price and a `hold` of 5 days. Its tests are in `tests/test_kalshi_dip_bounce.py`. The family now has three trials, and the records of `kalshi-hourly-dip-buy` and `kalshi-quiet-dip-buy` were rerun to count all three. Their verdicts didn't change.

The split by series, by side and by exit below came from a script outside the repo that wrapped the replay's `fill` and `sell`, and ran after the test.

## The result

**Rejected.** The bankroll earned +1.5% a year, against bills' +3.7% a year. Its Sharpe ratio was -0.95, its drawdown 4.2%, and its mean gross exposure 0.30%, under the harness's least of 1% (`backtests/kalshi-dip-bounce.json`). The deflated Sharpe ratio is 0.02 against the level of 0.95 over 3 trials, StepM doesn't reject, and the mean excess over bills is below 0. Of 11,168 bids, 357 filled, fewer than the parent's 456 taker fills. Fees were 2.25% of the starting capital.

After the source's sample end, 1 January 2026, the `after the source` check reads 337 days: a mean excess over bills of +0.004% a day and a Sharpe ratio of +1.40 on that check's basis. Before it, the mean excess was -0.008% a day. Eleven months don't change the result over the whole span.

The thesis did not hold, and the bounce went the other way. Of the 357 positions, 355 were sold or settled. They cost 49.2c a contract with the fee, and they lost 13.9% of each dollar staked, against 9.9% for the parent, which held to the payout. The 274 positions sold after five days cost 51.2c a contract and got back about 43c after the sale's fee: the price five days after a fill at the low was lower, not higher. A seller who traded through the low was more often right than impatient. By series (the return is on the dollars staked, after both fees):

| Series | Positions | Mean cost with fee | Return on each dollar |
| --- | --- | --- | --- |
| CPI | 150 | 51.0c | -18.6% |
| Payrolls | 179 | 44.0c | -8.0% |
| Fed | 26 | 65.0c | -17.9% |

By exit, the 274 sales lost 15.7% a dollar, and the 78 positions whose market closed within five days of the fill, held to the payout, lost 2.4%. By side, yes lost 6.2% a dollar and no lost 23.4%. No series earned. On CPI, the series where `kalshi-quiet-dip-buy` found that yes at its low earned, the bounce also lost. A maker's bid at the low fills only when a taker sells through it, so it buys exactly the dips that go on falling: the adverse selection that `docs/literature/polymarket-mean-reversion.md` warned of. Dujava's no-cost case, which it calls passive execution, assumed that a limit order fills at the traded price. Here it fills only after the price moves through it.

## What it had to do without

- Trades alone, not the order book. A bid fills only at a later trade below its limit, because the queue at the limit is unknown. So the fills are the worst ones that a maker would get, and 97% of bids didn't fill, which leaves the mean exposure under 1%.
- Polymarket, Dujava's venue, whose fills the replay reads with a haircut. This unit uses Kalshi's macro markets, as the family does.
- A short sample with no crisis, and few Fed positions.

## Literature

- Dujava (2026) is reviewed in `docs/literature/polymarket-mean-reversion.md`, and Bürgi, Deng and Whelan (2025) in `docs/literature/kalshi-makers-takers.md`, so no new issue was opened.
