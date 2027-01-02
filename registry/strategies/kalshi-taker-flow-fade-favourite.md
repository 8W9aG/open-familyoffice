# Fade a week of one-sided taker buying in Kalshi's macro markets only when it leaves the other side the favourite

**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

Draw `draw-1212223311`: a revise draw for a monthly strategy in the prediction markets market, on `kalshi-taker-flow-fade`. This thesis was written before any test. It is a new trial in the family `kalshi-taker-flow-fade`, which also holds `polymarket-btc-monthly-taker-flow-fade` and `kalshi-taker-flow-fade-maker`.

## In brief

- **Claim:** In Kalshi's macro markets, a week of one-sided taker buying makes the crowded side too dear when it is the longshot.
- **Rule:** In a market's last 30 days, after 85% of a week's 500 or more taker contracts bought one side, buy the other side with 4% of the bankroll when it costs from 50c to 85c, and hold it.
- **Result:** Sharpe +0.51 and +4.9% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 2.5%; rejected.

## What failed in the units it revises

`kalshi-taker-flow-fade` bought the side against a week of one-sided taker buying, as a taker, and held it to its payout. `kalshi-taker-flow-fade-maker` bid for that side as a maker. Both were rejected:

- **No edge that the trials can tell from noise.** Sharpe ratios of +0.40 and +0.20, deflated Sharpe ratios far under 0.95, and no StepM rejection. The maker's test showed that the sign of each series-and-side cell flipped between the two fill rules on the same signals. So the split by series is noise, and this revision does not use it.
- **Too little money at work.** The mean gross exposure was 0.93% and 0.85%, under the position check's least of 1%. So most of the return was the bill rate.

Both units faded every one-sided week inside a yes price band of 15c to 85c, whatever side that left them holding. So about half of their positions bought the cheaper side, after takers crowded into the dearer one. The source says that takers' losses are not spread evenly over prices. This revision uses that finding, which the source states, not the earlier units' results.

## The claim

A week of one-sided taker buying in a Kalshi Fed, CPI or payrolls market makes the crowded side too dear only when that side is the longshot. So buy the other side only when it is the favourite, at a price from 50c to 85c, as a taker who pays the fee, and hold it to settlement. The return on the money staked, after Kalshi's fees, is above the bill rate.

## The mechanism

Bürgi, Deng and Whelan find a favourite–longshot bias on Kalshi: cheap contracts win too rarely, and dear ones slightly too often. Takers lose much more than makers, and the losses are largest on cheap contracts (over 60% on average at 10c or less). Makers who buy at 50c and over earn +2.6% before fees and +1.9% after. So when takers crowd into the cheap side of a market, two biases add: the takers' demand and the longshot's overpricing. The other side is a favourite that is too cheap. When takers crowd into the dear side, the favourite–longshot bias works against the fade: the fade would buy a longshot, which the paper says wins too rarely. The losers are takers who pay for immediacy on a longshot.

## The sources

- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`. Its sample is Kalshi's contracts from 2021 to April 2025. It states its sample end as April 2025 and its text as dated September 2025, with no day for either. So the spec gives no `source` dates, and the write-up reports the span after April 2025 by hand, as the family's other Kalshi units did.

## What the dependency graph says

`registry/graphs/all.json` has none of `KALSHI-FED`, `KALSHI-CPI` or `KALSHI-PAYROLLS` as a member, so no edge goes into or out of them. There is no research report `docs/tickers/KALSHI-*.md`. So the thesis uses no edge of the graph, and none agrees or disagrees with it.

## The exact rule

- **Markets, window, flow and signal:** the same as `kalshi-taker-flow-fade`. Each day at 00:00 UTC, for each open Kalshi Fed, CPI and payrolls market that closes within 30 days (`days_to_close: 30`), read the contracts that takers bought on each side over the last 7 days (`lookback: 7`). With at least 500 contracts (`min_volume: 500`), an imbalance of +0.7 or more (`imbalance: 0.7`) chooses no, and one of −0.7 or less chooses yes. The last yes price must be from 15c to 85c (`low: 0.15`, `high: 0.85`).
- **The change:** keep the order only when the chosen side's price at the market's last trade is 50c or more (`favourite: 0.5`). With the band, the side bought costs from 50c to 85c.
- **Size:** each order spends 4% of the bankroll (`stake: 0.04`), not 2%. The filter keeps about half the signals, and the earlier units' exposure was already under the position check's least of 1% at 2%. The stake scales the excess return and its risk alike, so it does not change the Sharpe ratio's sign.
- **Fills:** as a taker, at the prices of later trades in which a taker bought the same side, within a day, with Kalshi's taker fee. It buys a market at most once and holds it to its payout.
- **Benchmark:** cash.

## The result expected, and what refutes it

Expected: a positive return on each dollar staked after fees, a return a year above bills', and a higher Sharpe ratio than `kalshi-taker-flow-fade`'s +0.40.

Refuted: a return on each dollar staked at or below zero after fees, or a return a year at or below bills'. A Sharpe ratio at or below +0.40 would say that the price filter adds nothing to the fade.

## The test

`scripts/backtest.py kalshi-taker-flow-fade-favourite` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's `KXCPI`, `KXPAYROLLS` and `KXFED` markets, from July 2021 to 12 December 2026. The rule is `open_familyoffice/strategies/kalshi/trading/kalshi_taker_flow_fade_favourite.py`, with its tests in `tests/test_kalshi_taker_flow_fade_favourite.py`. The breakdown below comes from the same replay, with each fill recorded. It is not a second trial.

`scripts/backtest.py kalshi-taker-flow-fade-favourite --family` then reran the family's other members, so that each record counts 4 trials. All three stay rejected. `kalshi-taker-flow-fade` now has a Sharpe ratio of +0.27, not the +0.40 of its first run, because the harness changed after that run: a taker's order now leaves the book at the next scheduled release (#2852). `kalshi-taker-flow-fade-maker` has +0.22, and `polymarket-btc-monthly-taker-flow-fade` +1.16 with a DSR under 0.95.

## The result

**Rejected.** The bankroll earned +4.9% a year, against bills' +3.7% a year. Its Sharpe ratio was +0.51 and its drawdown 2.5% (`backtests/kalshi-taker-flow-fade-favourite.json`). The deflated Sharpe ratio is 0.48 against the level of 0.95, over the family's 4 trials, and StepM doesn't reject. The mean excess over bills is above 0. The position check fails again: the mean gross exposure was 0.60%, under the least of 1%. 210 of 953 orders filled at later taker trades, and fees were 1.50% of the starting capital.

The thesis held on its own terms, but too weakly to count. The return on each dollar staked was positive, the return a year was above bills', and the Sharpe ratio, +0.51, was above the +0.40 that the thesis named and the +0.27 of the parent's rerun. But most of the gain in the Sharpe ratio came from lower volatility, not a larger edge: the return on each dollar staked was +9.2%, against the parent's +8.5% in its first test. The doubled stake did not lift the exposure, because the filter cut the fills from 381 to 210.

207 positions settled, and 3 are still open. They cost a mean of 73.2c a contract with the fee and won 63.3% of the time (wins are positions that paid anything; the return is on the dollars staked):

| Series and side bought | Positions | Mean cost with fee | Won | Return on each dollar |
| --- | --- | --- | --- | --- |
| CPI, no (after yes buying) | 50 | 79.5c | 64.0% | +5.3% |
| CPI, yes (after no buying) | 31 | 77.2c | 61.3% | +9.7% |
| Payrolls, no | 60 | 70.3c | 53.3% | -8.7% |
| Payrolls, yes | 61 | 71.2c | 70.5% | +12.5% |
| Fed, no | 5 | 64.4c | 100.0% | +55.2% |
| All, no | 115 | 73.3c | 60.0% | +7.4% |
| All, yes | 92 | 73.1c | 67.4% | +11.6% |
| All | 207 | 73.2c | 63.3% | +9.2% |

The no side on payrolls lost again, as in the first test, and the maker's test showed that this cell's sign changes with the fill rule. So it is not a reason to drop payrolls: that would be a fit to this result, and a new trial in this family.

**After the source.** The paper's sample ends in April 2025. The positions bought before May 2025 lost 1.6% on each dollar staked (115 positions), and those bought after it earned +15.6% (92 positions). All three Kalshi members of the family show the same split. So the edge, if there is one, is recent, and the span after the source is 19 months of one market. The spec gives no `source` dates, because the paper states months only, so the harness's split doesn't run.

## What it had to do without

- Trades alone, not the order book. A taker's order fills only at later trades in which a taker bought the same side, and this rule buys the side that takers were not buying. The replay recorded 210 fills from 953 requests. The other 743 requests could include skipped repeats. With the best ask, each order could fill at the decision, and the exposure could pass the position check.
- No trader data, so the rule can't tell one large trader from many small ones.
- No consensus forecasts, which could tell whether a week of one-sided buying followed news.
- A short sample with no crisis, and few Fed positions.

## Literature

The thesis rests on Bürgi, Deng and Whelan (2025), which `docs/literature/kalshi-makers-takers.md` already reviews. No new source was cited, so no literature issue was opened.
