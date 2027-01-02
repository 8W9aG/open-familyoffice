# Fade a week of one-sided taker buying in Kalshi's Fed, CPI and payrolls markets

**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

Draw `draw-1203125427`: an explore draw for a monthly strategy in the prediction markets market. This thesis was written before any test. The existing Kalshi units read a price's level (`kalshi-macro-favourites`, `kalshi-fed-far-favourites`) or its change (`kalshi-momentum`). This unit reads who traded: the takers' side of each trade, which Kalshi's API records. Polymarket's daily Bitcoin markets, the other suggestion, are claimed by an open draw (#1665), and the replay reads only Kalshi.

## In brief

- **Claim:** In Kalshi's Fed, CPI and payrolls markets, the side that takers crowded into for a week is too dear.
- **Rule:** In a market's last 30 days, after 85% of a week's 500 or more taker contracts bought one side, buy the other side at a yes price from 15c to 85c with 2% of the bankroll, and hold it.
- **Result:** Sharpe +0.28 and +4.9% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 3.6%; rejected.

## The claim

When most of a week's taker volume in a Kalshi Fed, CPI or payrolls market bought one side, that side is too dear. So buy the other side, as a taker who pays the fee, and hold it to settlement. The return on the money staked, after Kalshi's fees, is above the bill rate.

## The mechanism

On Kalshi, a taker accepts a maker's resting offer. Bürgi, Deng and Whelan find that takers lose much more than makers: an average post-fee return of −31.5% on contracts that takers bought against −12.0% on those makers bought. When takers crowd one side for a week, their demand pushes the price of that side up. The makers who sell to them ask a premium for the risk. So the side that takers crowd into is overpriced, and the other side is cheap. The losers are the takers who pay for immediacy on the crowded side.

This is close to `kalshi-momentum`, which bought the side of a week's large price move and lost, because a one-sided week of taker buying usually moves the price. That result is known before this test, so this unit is not independent of it. It differs in two ways: it reads the volume of each side, not the price, and it trades against the flow, not with it.

## The sources

- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`. Its sample is Kalshi's contracts from 2021 to April 2025. It states its sample end as April 2025 and its text as dated September 2025, with no day for either. So the spec gives no `source` dates, and the write-up reports the span after April 2025 by hand.

## The exact rule

- **Markets:** each Kalshi market of the Fed decision (`KALSHI-FED`), CPI (`KALSHI-CPI`) and payrolls (`KALSHI-PAYROLLS`) series.
- **When:** each day at 00:00 UTC, for each open market that closes within 30 days (`days_to_close: 30`).
- **Flow:** over the trades of the last 7 days (`lookback: 7`), the contracts that takers bought on the yes side, Y, and on the no side, N. The imbalance is (Y − N) / (Y + N).
- **Enough flow:** Y + N is at least 500 contracts (`min_volume: 500`).
- **Signal:** an imbalance of +0.7 or more (`imbalance: 0.7`, so at least 85% of the takers' contracts bought yes) buys no. An imbalance of −0.7 or less buys yes.
- **Price band:** only when the last traded yes price is from 15c to 85c (`low: 0.15`, `high: 0.85`), so that the unit doesn't buy long shots or favourites by their price, which the other units test.
- **Size:** each order spends 2% of the bankroll (`stake: 0.02`). The replay fills it as a taker, at the prices of later trades in which a taker bought the same side, within a day, and pays Kalshi's taker fee. It buys a market at most once, and holds it to its payout.
- **Benchmark:** cash.

## The result expected, and what refutes it

Expected: a positive return a dollar staked after fees, and a return a year above bills', with a Sharpe ratio above zero after the bill rate.

Refuted: a return a dollar staked at or below zero after fees, or a return a year at or below bills'. A rule that loses on the side against the flow would say that the takers' flow carried information, not a premium.

## The test

`scripts/backtest.py kalshi-taker-flow-fade` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's `KXCPI`, `KXPAYROLLS` and `KXFED` markets, from July 2021 to 3 December 2026. The data are the stored pull that the earlier Kalshi units read. The rule is `open_familyoffice/strategies/kalshi/trading/kalshi_taker_flow_fade.py`, with its tests in `tests/test_kalshi_taker_flow_fade.py`. The breakdown below comes from the same replay, with each fill recorded. It is not a second trial.

## The result

**Rejected.** The bankroll earned +5.4% a year, against bills' +3.7% a year. Its Sharpe ratio was +0.40 and its drawdown 3.6% (`backtests/kalshi-taker-flow-fade.json`). The deflated Sharpe ratio is 0.84 against the level of 0.95, over 1 trial, and StepM doesn't reject. The mean excess over bills is above 0. The position check fails: the mean gross exposure was 0.93%, under the least of 1%, so most of the return is the bill rate. Of 2,490 orders, 381 filled at later taker trades. Fees were 2.9% of the starting capital. Since #2596, `polymarket-btc-monthly-taker-flow-fade` is in this unit's family, so the DSR counts 2 trials. On the rerun of 2026-12-11 it is 0.58, and the verdict stays rejected. On the family's rerun of 2026-12-12, for `kalshi-taker-flow-fade-favourite`, the record counts 4 trials. Its Sharpe ratio is +0.27 and its return +4.8% a year, because a taker's order now leaves the book at the next scheduled release (#2852). The DSR is 0.22, and the verdict stays rejected.

The thesis held only in part. 372 positions settled, and 9 are still open. Their side won 48.1% of the time at a mean cost of 46.5c a contract with the fee, and they earned +8.5% on each dollar staked. The two directions of the rule differ (wins are positions that paid anything; the return is on the dollars staked):

| Series and side bought | Positions | Mean cost with fee | Won | Return on each dollar |
| --- | --- | --- | --- | --- |
| CPI, no (after yes buying) | 93 | 49.0c | 43.0% | +4.5% |
| CPI, yes (after no buying) | 57 | 50.2c | 38.6% | +0.6% |
| Payrolls, no | 111 | 41.8c | 42.3% | -37.0% |
| Payrolls, yes | 102 | 45.9c | 62.7% | +43.6% |
| Fed, no | 6 | 54.4c | 83.3% | +81.1% |
| Fed, yes | 3 | 34.4c | 33.3% | +185.4% |
| All, no | 210 | 46.1c | 43.8% | -6.9% |
| All, yes | 162 | 47.1c | 53.7% | +29.1% |

After a week of no buying, the yes side earned, as the thesis said. After a week of yes buying, the no side lost, almost all of it on payrolls: there, the takers who bought yes were right more often than the price said. So the takers' flow carried information in one direction of one series, and a premium in the other. The CPI markets, the most even split, earned little either way. The Fed markets gave 9 positions, too few to read. That split was not in the thesis. A rule that fades only no buying, or that leaves out payrolls, would be fitted to this result, and it would have to be a new trial in this family.

**After the source.** The paper's sample ends in April 2025. The positions bought before May 2025 lost 1.6% on each dollar staked (191 positions), and those bought after it earned +16.9% (181 positions). So the rule did better out of sample. The spec gives no `source` dates, because the paper states months only, so the harness's split doesn't run.

## What it had to do without

- Trades alone, not the order book. The replay recorded 381 fills from 2,490 requests. The other 2,109 requests could include skipped repeats. This rule buys the side that takers were not buying, so that side's taker trades are rare by design. A maker order at the quote would fill far more often, and it would not pay the taker's fee.
- No trader data. Kalshi's API marks the taker's side, but not who traded. So the rule can't tell one large trader from many small ones. The paper's claim is about takers as a group.
- No consensus forecasts, which could tell whether a week of yes buying on payrolls followed news.
- A short sample with no crisis, and few Fed positions.

## Literature

The thesis rests on Bürgi, Deng and Whelan (2025), which `docs/literature/kalshi-makers-takers.md` already reviews. No new source was cited, so no literature issue was opened.
