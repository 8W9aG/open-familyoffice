# Bid as a maker against a week of one-sided taker buying in Kalshi's Fed, CPI and payrolls markets

Draw `draw-1212032227`: a revise draw for a monthly strategy in the prediction markets market, on `kalshi-taker-flow-fade`. This thesis was written before any test. It is a new trial in the family `kalshi-taker-flow-fade`, which also holds `polymarket-btc-monthly-taker-flow-fade`.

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
