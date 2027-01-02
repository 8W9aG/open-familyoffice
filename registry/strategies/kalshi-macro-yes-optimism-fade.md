# Buy no in Kalshi's mid-priced Fed, CPI, payrolls and GDP markets, against the takers' YES optimism

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1203191842`: an explore draw for a daily strategy in the prediction markets market. This thesis was written before any test. The draw suggested Polymarket's daily Bitcoin markets first, but the contract replay reads only Kalshi (`open_familyoffice/betting/event_replay.py`, #1490, #1496). So this unit uses Kalshi's Fed, CPI, payrolls and GDP series. The existing Kalshi units buy favourites by price, fade or follow a price move, or read taker flow. None of them buys one side, no, at every mid price. This unit tests only that.

## In brief

- **Claim:** Kalshi's takers buy yes too often, so the no side of a mid-priced Fed, CPI, payrolls or GDP market is too cheap.
- **Rule:** In a market's last 30 days, buy no when the yes price is from 30c to 70c, with 2% of the bankroll, and hold it to its payout.
- **Result:** Sharpe +0.46 and +6.8% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 6.8%; rejected.

## The claim

Kalshi's takers buy yes more often than yes settles, in macro markets too. So the yes price of a mid-priced Kalshi Fed, CPI, payrolls or GDP market is too high, and its no side is too cheap. Buying no at a yes price from 30c to 70c, as a taker, and holding it to settlement, earns more than the bill rate after Kalshi's fees.

## The mechanism

Bartlett and O'Hara (2026) find that "traders systematically overbet YES in markets that predominantly settle NO". The optimism is largest in single-name markets, but they find it in broad-based markets too, a group that includes Fed decisions, CPI and GDP: there, takers buy yes on 53.2% of trades (56.3% by volume), but only 38.4% of the markets settle yes (39.1% by volume). A taker who buys yes pays for an event that happens less often than the takers act as if. The makers who sell yes to them earn this "YES-optimism tax". A taker who buys no at those prices should earn a share of it too, if the price does not already show it. The losers are the yes takers.

The contrary evidence, known before this test: the same paper finds broad-based markets "essentially calibrated", with a gap of only +0.2 percentage points between price and outcome, and makers win only 53.9% of broad-based markets. A gap between the yes-buying rate and the yes-settlement rate is not by itself a mispricing: a market whose yes price is 30c should settle yes 30% of the time. So the source itself predicts a small edge here, perhaps too small to pay a taker's fee. `kalshi-taker-flow-fade` found that buying against one-sided taker flow earned +8.5% a dollar staked, but it was rejected.

## The sources

- Bartlett, R. and O'Hara, M. (2026), "Adverse Selection in Prediction Markets: Evidence from Kalshi", working paper, Stanford Law School and Cornell University. Its data run "from July 2021 through March 11, 2026" (its sample end). Its first version is dated 16 April 2026 (the version read is dated 2 July 2026). The NBER copy is at `https://conference.nber.org/conf_papers/f243677.pdf`, and SSRN posted it on 21 April 2026.
- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`. It finds that takers lose much more than makers.

## The exact rule

- **Markets:** each Kalshi market of the Fed decision (`KALSHI-FED`), CPI (`KALSHI-CPI`), payrolls (`KALSHI-PAYROLLS`) and GDP (`KALSHI-GDP`) series.
- **When:** each day at 00:00 UTC, for each open market that closes within 30 days (`days_to_close: 30`).
- **Signal:** when the last traded yes price is from 30c to 70c (`low: 0.30`, `high: 0.70`), buy no. Outside that band, buy nothing: the favourite units test the extreme prices.
- **Size:** each order spends 2% of the bankroll (`stake: 0.02`). The replay fills it as a taker, at the prices of later trades in which a taker bought no, within a day, and pays Kalshi's taker fee. It buys a market at most once, and holds it to its payout.
- **Benchmark:** cash.

## The result expected, and what refutes it

Expected: a positive return a dollar staked after fees, a return a year above bills', and an edge that holds after the source's sample end of 11 March 2026.

Refuted: a return a dollar staked at or below zero after fees, or a return a year at or below bills'. That would say that the yes price of a mid-priced Kalshi macro market already shows the takers' optimism, as the source's calibration finding says, or that the edge is smaller than a taker's fee and spread.

## The test

`scripts/backtest.py kalshi-macro-yes-optimism-fade` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's `KXFED`, `KXCPI`, `KXPAYROLLS` and `KXGDP` markets, from 2 July 2021 to 3 December 2026. The data are the stored pull that the earlier Kalshi units read. The rule is `open_familyoffice/strategies/kalshi/macro/kalshi_macro_yes_optimism_fade.py`, with its tests in `tests/test_kalshi_macro_yes_optimism_fade.py`. The breakdown below comes from the same replay, with each fill recorded and no bill rate on idle cash. The orders and fills are the same, and the stakes differ a little. It is not a second trial.

## The result

**Rejected.** The bankroll earned 6.8% a year, against bills' +3.7% a year. Its Sharpe ratio was +0.44 and its drawdown 7.7% (`backtests/kalshi-macro-yes-optimism-fade.json`). The mean excess over bills is above zero after costs, and the mean gross exposure is 2.27%. But the deflated Sharpe ratio is 0.856 against the level of 0.95, over 1 trial, and StepM doesn't reject a zero alpha. Of 7,037 orders, 431 filled at later taker trades, and fees were 6.55% of the starting capital. The `after the source` check reports a Sharpe ratio of +1.33 over the 267 days after the source's sample end of 11 March 2026, against +0.86 before it.

The thesis held only by the dollar, and not by the position. 421 positions settled, and 10 are still open. Their no side won 49.9% of the time at a mean cost of 55.4c a contract with the fee. So the average position lost 8.1% of its stake. Weighted by the money staked, they earned 9.8% on each dollar, because the larger fills, in the more liquid markets, won more often. 10 of the 421 positions hold 11.5% of the money staked. Payrolls lost in both measures:

| Series | Positions | Mean cost with fee | No won | Return on each dollar | Mean return a position |
| --- | --- | --- | --- | --- | --- |
| CPI | 162 | 55.3c | 53.7% | +29.6% | +1.8% |
| Payrolls | 176 | 55.5c | 42.0% | −10.0% | −23.5% |
| GDP | 64 | 55.6c | 59.4% | +12.7% | +6.4% |
| Fed | 19 | 53.8c | 57.9% | −9.9% | +1.8% |

Before the source's sample end, the settled positions earned 6.3% on each dollar (304 positions). After it, they earned 19.7% (117 positions). So the edge did not fade after the paper. But 117 positions over nine months is a short sample, and the pattern rests on CPI and GDP alone.

This agrees with the source's own calibration result for broad-based markets more than with its YES-optimism result. Takers buy yes more often than yes settles, but at mid prices the no side wins about as often as its price says. What is left is small next to a taker's fee and spread. The payrolls markets are the exception, and there the yes side was the better buy.

## What the unit did without

- **An order book.** The replay fills only at later trades in which a taker bought no. So 6,606 of 7,037 orders found no fill, and the exposure is a small 2.27%. A taker who paid the ask at the time of the decision would have filled more often, at a price that the trades don't show.
- **A wider universe.** Bartlett and O'Hara find the YES optimism mostly in single-name markets, such as company and celebrity events, which the stored pull doesn't hold. Only the four macro series are on the Volume.

## Literature

- Bartlett and O'Hara (2026): #1782.
