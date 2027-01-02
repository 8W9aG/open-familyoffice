# Buy the favourite side of Kalshi's monthly CPI and payrolls markets

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1203105520`: an explore draw for a monthly strategy in the prediction markets market. This thesis was written before any test. The harness had no replay for event contracts when it was drawn, so a Kalshi contract replay (part of #1496) was built in its own PR first. The strategy decides once a day, but each contract it buys is one month's CPI or payrolls release, so its trades come once a month.

## In brief

- **Claim:** Favourites on Kalshi win more often than their price says, so the favourite side of each CPI and payrolls market earns more than its cost and fee.
- **Rule:** In each market's last week, buy yes at 85c to 97c or no at 3c to 15c with 2% of the bankroll, as a taker, and hold it to its payout.
- **Result:** Sharpe -0.69 and +1.4% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 9.1%; rejected.

## The claim

On Kalshi, contracts priced near certainty win slightly more often than their price says, and cheap contracts win much less often: the favourite–longshot bias. So buy the favourite side of each monthly CPI and nonfarm payrolls market in its last week, as a taker who pays the fee, and hold it to settlement. The return on the money staked, after Kalshi's fees, is above the bill rate.

## The mechanism

Buyers of long shots overpay for a small chance of a large payout, and the makers who sell those long shots are on the favourite side. Bürgi, Deng and Whelan explain the pattern by makers who want a return on their stake and by buyers who are too optimistic about long shots. The losers are the buyers of the cheap side. Macro releases are public, scheduled and covered by consensus forecasts, so a price near 90c a week before the release is usually right. The rule bets that it is right a little more often than the price says, by more than the fee.

## The sources

- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`. On Kalshi's contracts from 2021 to April 2025, the return falls with the price: contracts at 10c or less lost over 60%, and makers who bought at 50c and over earned 1.9% after fees. Takers lost much more than makers. The source states its sample end as April 2025 and its text as dated September 2025, with no day for either. So the spec gives no `source` dates, and the write-up reports the span after April 2025 by hand.
- Snowberg and Wolfers (2010), `docs/literature/favourite-longshot-bias.md`: the bias in betting markets, and the warning that it isn't an edge by itself once the take is paid.
- `docs/literature/prediction-market-calibration.md`: prediction markets show the same pattern far from resolution.

The source finds that the favourite side earns little and that takers lose. This rule takes the favourite side as a taker, so the source predicts a small edge that fees may cancel.

## The exact rule

- Series: Kalshi's `KXCPI` (US CPI, month on month, with its earlier `CPI-` markets) and `KXPAYROLLS` (US nonfarm payrolls, with its earlier `PAYROLLS-` and `PROLLS-` markets). Each market is one threshold for one month's release, such as "CPI rises more than 0.3% in March".
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 7 days. Each market is bought at most once.
- Favourite: the last traded yes price before the decision. If it is from `low` = 0.85 to `high` = 0.97, buy yes. If it is from 1 − `high` = 0.03 to 1 − `low` = 0.15, buy no. Else buy nothing. Above 97c the gain is under 3c, and the fee and one loss take years of gains.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee, 0.07 × C × P × (1 − P) rounded up to the cent, is paid on each fill.
- Exit: none. Each contract is held to its settlement, and pays 1 or 0 (or the fraction that Kalshi pays) at the time of its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: a return on the money staked a little above 0 after fees, a few percent a year on the bankroll above bills, with rare large losses when a favourite fails.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it.

## The test

`scripts/backtest.py kalshi-macro-favourites` ran the rule through the new contract replay (`open_familyoffice/betting/event_replay.py`, #1668) on 995 markets: Kalshi's CPI markets from July 2021 and its payrolls markets from March 2023, to 3 December 2026. The data are the pull of #1495 from 3 December 2026.

It ran twice. The first run bought no contract at exactly 3c, because 1 − 0.97 is a little above 0.03 in floating point, against the rule. The fix rounds the no price to the cent, and the second run is the record. The first run gave +1.5% a year and a Sharpe ratio of -0.64, also rejected.

## The result

**Rejected.** The bankroll earned +1.6% a year, against bills' +3.7% a year, with a Sharpe ratio of -0.63 and a drawdown of 9.1% (`backtests/kalshi-macro-favourites.json`). The deflated Sharpe ratio is 0.03 against the level of 0.95, StepM doesn't reject, and the mean excess over bills is below 0. Fees were 1.5% of the starting capital. The mean gross exposure was 0.72%, so most of the return is the bill rate on idle cash.

The positions tell the story. 406 positions settled. Their favourites won 89.2% of the time, at a mean cost of 92.9c a contract with the fee. So the rule paid more for its wins than they were worth: -4.6% on each dollar staked. The two series differ:

| Series | Positions | Mean cost with fee | Won | Return on each dollar |
| --- | --- | --- | --- | --- |
| CPI | 219 | 93.7c | 94.1% | +1.3% |
| Payrolls | 187 | 91.9c | 83.4% | -11.7% |

In the CPI markets, the favourites won about as often as their price said, and the small gain doesn't cover a bad month. In the payrolls markets, the favourites lost far more often than their price said. Payrolls surprise more than CPI, and a week before the release the market was too sure.

**The thesis didn't hold.** Bürgi, Deng and Whelan found that dear contracts win slightly more often than their price. Here, a taker who buys them in the last week, after the fee, loses. That fits the paper's own split: its makers earned on the favourite side, and its takers lost.

**After the source.** The paper's sample ends in April 2025. Without the bills, the contracts lost 0.7% a year of the bankroll before May 2025 and 5.4% a year after it, so the rule did worse out of sample. The spec gives no `source` dates, because the paper states months only, so the harness's split doesn't run.

## What it had to do without

- **No order book.** An order fills only at later trades in which a taker bought the same side. Of 2,456 daily orders, 413 filled. A market that got no fill on one day was ordered again the next, so the orders count each market's days, not its markets. A quoted ask would fill more often, at a price that may be worse.
- **Taker fills only.** The paper's makers earned 1.9% after fees on contracts at 50c and over. A maker strategy needs the order book to know when its limit would fill.
- **No exits.** Each contract is held to its payout. The replay can't sell yet.
- **A short sample.** About five years of CPI and under four of payrolls, with one release a month each.

## Datasets wanted

Kalshi's historical order book, for fills at the quote and a maker version. An economists' consensus for each release, to choose only the favourites that the consensus backs. Both are under `wanted` in the spec.

## Literature

`docs/literature/kalshi-makers-takers.md`, `favourite-longshot-bias.md` and `prediction-market-calibration.md` cover the sources. Open issues already cover the Kalshi calibration studies (#787, #943, #1321), so no new literature issue was opened.
