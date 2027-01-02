**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

## In brief

- **Claim:** Gaps where a higher threshold costs more than a lower one in Kalshi's ladders pay more than bills and fees.
- **Rule:** In a ladder's last 92 days, on a gap of 5c or more, buy yes on the lower threshold and no on the higher, 2% each, and hold.
- **Result:** Sharpe -0.19 and +3.1% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 6.3%; rejected.

## The claim

Each Kalshi Fed, CPI and payrolls event is a ladder of markets: "above 4.25%", "above 4.50%", and so on, all settled by one number. The yes price must fall as the threshold rises, because "above the higher threshold" implies "above the lower one". When the last traded prices break that order by 5c or more, buy yes on the lower threshold and no on the higher one, as a taker who pays the fee, and hold both to settlement. The return on the money staked, after Kalshi's fees, is above the bill rate.

## The mechanism

A pair that breaks the order is a combinatorial arbitrage in the sense of Saguillo et al. (2025). Yes on the lower threshold at price a, and no on the higher threshold at 1 − b, cost 1 − (b − a). At least one of the two pays $1 whatever the number is, and both pay when the number falls between the thresholds. So a gap b − a larger than the two fees is a profit at settlement, with no view on the number.

Such gaps can open because each threshold is its own order book. A trader who has a view on one threshold trades only that book, and nobody is paid to keep the books in line except an arbitrageur. Kalshi's ladders are thin far from the threshold near the forecast, so one book can lag another for hours or days. The losers are the traders who pay a price in one book that the next book already contradicts.

The unit trades only markets that close within a quarter (92 days). Far from the decision, the replay's earlier units found few fills, and a gap there is more likely to be a stale last trade than a price that a taker can still take.

## The sources

- Saguillo, Ghafouri, Kiffer and Suarez-Tangil (2025), "Unravelling the probabilistic forest: arbitrage in prediction markets", arXiv:2508.03474, reviewed in `docs/literature/prediction-market-arbitrage.md`. Its data are Polymarket's markets resolved from 1 April 2024 to 1 April 2025, so its sample end is 2025-04-01. Version 1 was published on 5 August 2025. It measures about $40 million of arbitrage taken on Polymarket in that year, almost all within single markets, and very little across linked markets. It keeps only opportunities worth at least $0.05 on the dollar, because the legs are not atomic. This unit takes that $0.05 as its gap.
- The paper studies Polymarket, and this unit trades Kalshi, whose ladders are linked by their rules, so no LLM or manual check of the link is needed. The settled payouts confirm the order: in all 1,176 adjacent pairs of settled thresholds in the three series, the higher threshold paid no more than the lower one.

## The exact rule

- **Markets:** each Kalshi market of the Fed decision (`KALSHI-FED`), CPI (`KALSHI-CPI`) and payrolls (`KALSHI-PAYROLLS`) series whose id ends in a threshold (`-T4.25`, or `-TN0.1` for −0.1). The markets of one series that close at the same time form one ladder.
- **When:** each day at 00:00 UTC, for each ladder whose markets close within 92 days (`days_to_close: 92`).
- **Prices:** each market's last traded yes price, only when that trade is at most 3 days old (`fresh: 3`).
- **Signal:** a pair of thresholds, lower L and higher H, in which H's price is above L's by 5c or more (`gap: 0.05`).
- **Orders:** buy yes on L and no on H. Within a ladder, the pairs are taken from the largest gap down, and each market is in at most one pair a day.
- **Size:** each leg spends 2% of the bankroll (`stake: 0.02`). The replay fills it as a taker, at the prices of later trades in which a taker bought the same side, within a day, and pays Kalshi's taker fee. The two legs fill apart, so one can fill without the other. The replay buys a market at most once, and holds it to its payout.
- **Benchmark:** cash.

## The result expected, and what refutes it

Expected: a positive return a dollar staked after fees, and a return a year above bills', with a Sharpe ratio above zero after the bill rate. Pairs in which both legs filled should earn on almost every pair.

Refuted: a return a dollar staked at or below zero after fees, or a return a year at or below bills'. That would say the gaps were stale last trades that no taker could take, or that the legs filled apart too often to lock in the gap.

## The test

`scripts/backtest.py kalshi-ladder-arbitrage` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's `KXFED`, `KXCPI` and `KXPAYROLLS` markets, from July 2021 to 3 December 2026. The data are the stored pull that the earlier Kalshi units read. The rule is `open_familyoffice/strategies/kalshi/trading/kalshi_ladder_arbitrage.py`, with its tests in `tests/test_kalshi_ladder_arbitrage.py`. The breakdown of pairs below comes from the same rule and the same fills, with each pair's legs recorded. It is not a second trial.

## The result

**Rejected.** The bankroll earned +3.3% a year, against bills' +3.7% a year. Its Sharpe ratio was -0.12 and its drawdown 6.1% (`backtests/kalshi-ladder-arbitrage.json`). The deflated Sharpe ratio is 0.39 against the level of 0.95, over 1 trial, and StepM doesn't reject. The mean excess over bills is below 0. The position check fails: the mean gross exposure was 0.51%, under the least of 1%, so most of the return is the bill rate. Of 940 orders, 166 filled at later taker trades. Fees were 1.0% of the starting capital.

The thesis did not hold. The 166 legs that filled lost 1.5% on each dollar staked. They came from 130 pairs:

| Pairs | Count | Return on each dollar |
| --- | --- | --- |
| Both legs filled | 36 | +14.9% |
| One leg filled | 94 | -41.9% |

The gaps were not there to take. In the 36 pairs whose two legs filled, the prices paid on the next day's taker trades, with the fees, added to more than $1 in all but one pair (median 17.4c more). So the next trades had already closed the gap that the last trades showed. Those pairs earned only because the number often fell between the two thresholds, which paid both legs. In 94 of the 130 pairs only one leg filled. That leg was a bet on the number at the price that the market then asked, and it lost.

Most legs were in the CPI (91) and payrolls (55) ladders, and 20 in the Fed's. The Fed ladders showed most of their gaps more than 92 days from the decision, outside the rule.

**After the source.** The paper's sample ends on 1 April 2025. Only 16 of the 130 pairs came before that date. Over the 611 days after it, the Sharpe ratio was +0.40 against bills, but the mean excess over bills was -0.004% a day. So the rule did not earn after the source either.

## What it had to do without

- Trades alone, not the order book. A gap between two last trades is not a gap between two asks. With the best bid and ask of each market, the rule could see whether a gap was there to take, and buy both legs at the quotes at the same time. The replay recorded 166 fills from 940 requests. The other 774 requests could include skipped repeats.
- No atomic order across two markets. Kalshi fills each leg in its own book. So a pair is only an arbitrage when both legs fill, which here was 36 pairs in 130.
- A short sample with no crisis.

## Literature

The thesis rests on Saguillo, Ghafouri, Kiffer and Suarez-Tangil (2025), which `docs/literature/prediction-market-arbitrage.md` already reviews (#535). No new source was cited, so no literature issue was opened.

**Note, 2026-12-24 (`draw-1224120752`): the family now has three trials.** `kalshi-ladder-taker-side-arbitrage` reads each gap only from trades in which a taker bought the side that the leg buys. It was rejected too, at a Sharpe ratio of -0.75. The rerun gives this unit a deflated Sharpe ratio of 0.171 over 3 trials, against 0.258 over 2 trials. Its verdict, rejected, did not change.
