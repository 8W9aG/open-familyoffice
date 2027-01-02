# Bid as a maker against a week of one-sided taker buying in Kalshi's Fed, CPI and payrolls markets

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1212032227`: a revise draw for a monthly strategy in the prediction markets market, on `kalshi-taker-flow-fade`. This thesis was written before any test. It is a new trial in the family `kalshi-taker-flow-fade`, which also holds `polymarket-btc-monthly-taker-flow-fade`.

## In brief

- **Claim:** A maker's bid against a week of one-sided taker buying in Kalshi's Fed, CPI and payrolls markets earns more than bills.
- **Rule:** In a market's last 30 days, after 85% of a week's 500 or more taker contracts bought one side, bid for the other side at its last price for a day with 2% of the bankroll.
- **Result:** Sharpe +0.31 and +5.7% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 6.8%; rejected.

## What failed in the unit it revises

`kalshi-taker-flow-fade` bought the side against a week of one-sided taker buying, as a taker, and held it to its payout. It was rejected: a Sharpe ratio of +0.40, a deflated Sharpe ratio of 0.58 over the family's 2 trials, and no StepM rejection. It had two problems:

- **Few orders filled.** The replay fills a taker's order only at later trades in which a taker bought the same side. The rule buys the side that takers were not buying, so such trades are rare by design. Only 381 of 2,490 orders filled, and the mean gross exposure was 0.93%, under the position check's least of 1%. So most of the return was the bill rate.
- **It paid the taker's fee and spread.** The source's finding is that makers lose much less than takers. A taker's order against the takers is still a taker's order. Fees were 2.9% of the starting capital.

The positions that filled earned +8.5% on each dollar staked, and +16.9% after the source's sample end. So the signal may be sound, and the order type may be what failed. The write-up's own `wanted` entry named this test: "a test as a maker, who doesn't pay the taker's fee".

This revision changes only the order type. It keeps the markets, the window, the lookback, the volume and imbalance levels, the price band and the stake. It doesn't drop the payrolls series or the fade of yes buying, which lost in the first test: to drop either would fit the rule to that result.

## The claim

When most of a week's taker volume in a Kalshi Fed, CPI or payrolls market bought one side, a maker's bid for the other side earns more than the bill rate. The bid rests at the other side's last traded price, and it fills when a taker who buys the crowded side trades through it. So the bid sells the crowded side to the takers who crowd it.

## The mechanism

Bürgi, Deng and Whelan (2025) find that on Kalshi, takers lose much more than makers: an average post-fee return of −31.5% on contracts that takers bought against −12.0% on those that makers bought. A week of one-sided taker buying pushes the crowded side's price up. A maker's bid for the other side is an offer to sell the crowded side. It is filled by the takers who keep buying it, and it collects the premium that they pay for immediacy, at the maker's fee. The losers are those takers.

The risk is adverse selection. A maker's bid fills most often when the takers who trade through it are right. In the first test, the takers who bought yes on payrolls were right more often than the price said, and the no side lost 37.0% on each dollar. A maker's bid fills on exactly that flow.

## The sources

- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`. Its sample is Kalshi's contracts from 2021 to April 2025. It states its sample end as April 2025 and its text as dated September 2025, with no day for either. So the spec gives no `source` dates, and the write-up reports the span after April 2025 by hand, as the first unit did.

## What the dependency graph says

`registry/graphs/all.json` has none of `KALSHI-FED`, `KALSHI-CPI` or `KALSHI-PAYROLLS` as a member, so no edge goes into or out of them. There is no research report `docs/tickers/KALSHI-*.md`. So the thesis uses no edge of the graph, and none agrees or disagrees with it.

## The exact rule

- **Markets, window and signal:** those of `kalshi-taker-flow-fade`, with its parameters. Each day at 00:00 UTC, for each open Kalshi Fed (`KALSHI-FED`), CPI (`KALSHI-CPI`) and payrolls (`KALSHI-PAYROLLS`) market that closes within 30 days (`days_to_close: 30`). Over the last 7 days of trades (`lookback: 7`), with at least 500 contracts (`min_volume: 500`), an imbalance (Y − N) / (Y + N) of +0.7 or more chooses no, and one of −0.7 or less chooses yes (`imbalance: 0.7`). Only when the last yes price is from 15c to 85c (`low: 0.15`, `high: 0.85`).
- **Order:** a maker's bid for the chosen side, at that side's price at the market's last trade, rounded to the cent. It rests for one day, until the next decision. The replay fills it only at later trades in which a taker bought the other side, at a price for this side strictly below the bid. Each fill pays Kalshi's maker fee.
- **Size:** each bid spends 2% of the bankroll (`stake: 0.02`). The replay buys a market at most once, and holds each contract to its payout.
- **Benchmark:** cash.

## The result expected, and what refutes it

Expected: many more fills than the first test's 381, a mean gross exposure above 1%, a positive return on each dollar staked after fees, and a return a year above bills'.

Refuted: a return on each dollar staked at or below zero after fees, or a return a year at or below bills'. Such a result would say that the takers' flow carries information that a maker's bid pays for, so that the first test's positive return on its few fills came from the fills that the takers didn't trade through.

## The test

`scripts/backtest.py kalshi-taker-flow-fade-maker` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's `KXCPI`, `KXPAYROLLS` and `KXFED` markets, from July 2021 to 12 December 2026. The data are the stored pull that the earlier Kalshi units read. The rule is `open_familyoffice/strategies/kalshi/trading/kalshi_taker_flow_fade_maker.py`, which calls the first unit's `step` and adds the limit, with its tests in `tests/test_kalshi_taker_flow_fade_maker.py`. The breakdown below comes from the same replay, with each fill recorded. It is not a second trial.

`scripts/backtest.py kalshi-taker-flow-fade-maker --family` then reran the family's other members, so that each record counts 3 trials. `kalshi-taker-flow-fade` stays rejected, with a DSR of 0.42. `polymarket-btc-monthly-taker-flow-fade` falls from paper trade to rejected: its DSR is 0.919 over 3 trials, under the level of 0.95, and its returns did not change. Its write-up and its paper have a dated note.

## The result

**Rejected.** The bankroll earned +5.0% a year, against bills' +3.7% a year. Its Sharpe ratio was +0.20 and its drawdown 6.7% (`backtests/kalshi-taker-flow-fade-maker.json`). The deflated Sharpe ratio is 0.25 against the level of 0.95, over the family's 3 trials, and StepM doesn't reject. The mean excess over bills is above 0. The position check fails again: the mean gross exposure was 0.85%, under the least of 1%.

The thesis did not hold. The maker's bid did not fill more often. 354 of 2,492 bids filled, against 381 of 2,490 taker orders in the first test. The replay fills a bid only at a later trade whose price for this side is strictly below the bid. So the crowded side must trade above its last price. A week of one-sided buying often ends at a price that holds for the next day, and a trade at the bid doesn't fill it, because the queue ahead of it is unknown. The maker's fee did cut the costs: fees were 1.01% of the starting capital, against 2.9%.

345 positions settled, and 9 are still open. They earned +7.1% on each dollar staked, against +8.5% for the first test. The two directions of the rule swapped places (wins are positions that paid anything; the return is on the dollars staked):

| Series and side bought | Positions | Mean cost with fee | Won | Return on each dollar |
| --- | --- | --- | --- | --- |
| CPI, no (after yes buying) | 85 | 50.7c | 38.8% | -6.4% |
| CPI, yes (after no buying) | 51 | 52.8c | 37.3% | -44.8% |
| Payrolls, no | 113 | 41.2c | 40.7% | +22.2% |
| Payrolls, yes | 87 | 38.6c | 63.2% | +36.3% |
| Fed, no | 6 | 58.7c | 83.3% | +69.1% |
| Fed, yes | 3 | 20.5c | 33.3% | -94.4% |
| All, no | 204 | 46.6c | 41.2% | +14.7% |
| All, yes | 141 | 41.0c | 53.2% | -4.2% |

In the first test, the no side on payrolls lost 37.0% on each dollar, and here it earned +22.2%. The CPI yes side earned +0.6% there and lost 44.8% here. The signal is the same, so only the fills differ: a bid fills when the crowded side's price rises through it. Such a large swing between two fill rules on the same signals says that the sign of each cell is noise at these counts, not a property of the series. The maker's fills are adversely selected where the takers kept pushing the price, as on CPI, which the mechanism warned of.

**After the source.** The paper's sample ends in April 2025. The positions bought before May 2025 lost 8.6% on each dollar staked (178 positions), and those bought after it earned +21.2% (167 positions). The first test showed the same split, -1.6% and +16.9%. So both fill rules did better out of sample, but the Sharpe ratio stays far from the level that the family's 3 trials need. The spec gives no `source` dates, because the paper states months only, so the harness's split doesn't run.

## What it had to do without

- Trades alone, not the order book. With no queue, a bid at the last price fills only when a trade goes through it, not at it. So this test counts the fewest fills that a maker's bid could get. A bid one cent above the last price would fill more often, at a worse price; that would be a new trial in this family.
- No trader data, so the rule can't tell one large trader from many small ones.
- No consensus forecasts, which could tell whether a week of one-sided buying followed news.
- A short sample with no crisis, and few Fed positions.

## Literature

The thesis rests on Bürgi, Deng and Whelan (2025), which `docs/literature/kalshi-makers-takers.md` already reviews. No new source was cited, so no literature issue was opened.
