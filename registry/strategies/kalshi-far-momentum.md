# Follow a month's large price move in Kalshi's GDP and Fed markets, one to three months before the close

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1204073825`: an explore draw for a quarterly strategy in the prediction markets market. This thesis was written before any test. It tests the mechanism of `kalshi-momentum` (Ottaviani and Sørensen, 2015) on other contracts and another horizon: Kalshi's quarterly GDP markets and its Fed decision markets, from 100 to 30 days before the close, with a move read over four weeks, not one. So it is a new trial in the `kalshi-momentum` family, and its spec names that family. `kalshi-momentum` read moves in a market's last month only, where its Fed moves reversed. This unit buys only before a market's last month.

## In brief

- **Claim:** Kalshi GDP and Fed prices underreact to news that comes in steps, so a four-week move one to three months before the close continues.
- **Rule:** From 100 to 30 days before the close, after a 15c move in four weeks, buy the side it favours at up to 85c with 2% of the bankroll, and hold it.
- **Result:** Sharpe +0.56 and +5.8% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 6.1%; rejected.

## The claim

When a Kalshi GDP or Fed market that closes one to three months later moves far over four weeks, its price has not moved far enough. So buy the side that the move favours, as a taker who pays the fee, and hold it to settlement. The return on the money staked, after Kalshi's fees, is above the bill rate.

## The mechanism

Two causes add up far from the close.

- **The news comes in steps.** The BEA's advance estimate of a quarter's GDP sums monthly data (retail sales, industrial production, trade, inventories) that are released one by one through the quarter, and public nowcasts such as the Atlanta Fed's GDPNow update after each release. The FOMC's next decision is shaped by the data and by the speeches and minutes between meetings. So the news about one outcome arrives over months, in many small parts.
- **The price takes only part of each step.** Ottaviani and Sørensen (2015) show that in a binary market whose traders disagree, the price underreacts to news when each trader can invest only a bounded amount. The traders who disagree with the news stay in, so the price moves part of the way at first and then keeps moving the same way. Far from the close, the bound binds harder: Page and Clemen (2013) find that traders won't tie up money for months, so few traders correct a price that is wrong by a few cents.

The losers are the traders who hold on to an old prior about the quarter while the monthly data move against it, and the makers who quote to them.

## The sources

- Ottaviani, M. and Sørensen, P. N. (2015), "Price Reaction to Information with Heterogeneous Beliefs and Wealth Effects: Underreaction, Momentum, and Reversal", *American Economic Review* 105(1), 1–34. It is a theoretical model with no data sample, so it states no sample end. It was published in 2015. This is the main source, as for `kalshi-momentum`. Literature issue #1682 covers it.
- Page, L. and Clemen, R. T. (2013), "Do Prediction Markets Produce Well-Calibrated Probability Forecasts?", *The Economic Journal* 123(568), 491–513 (`docs/literature/prediction-market-calibration.md`): prices far from expiry are pulled toward 50c, because traders discount the future.
- `kalshi-momentum` (this repo): a week's 15c move in a market's last 30 days earned +1.0% on each dollar staked, about the fee's cost of the edge; Fed moves there reversed (21 positions).

## The exact rule

- Series: Kalshi's `KXGDP` (US real GDP growth, each quarter's advance estimate) and `KXFED` (the Fed's target rate after each FOMC meeting), with the earlier Fed series, as the tickers `KALSHI-GDP` and `KALSHI-FED` name them.
- Decision: once a day at 00:00 UTC, for each market that is open and closes from `min_days_to_close` = 30 to `days_to_close` = 100 days later. Each market is bought at most once.
- Move: p is the last traded yes price before the decision, and p0 is the last traded yes price at or before `lookback` = 28 days earlier. A market with no trade by then is skipped. A market whose last trade is more than `fresh` = 3 days old is skipped, so a stale price is not read as a move. Three days, not one, because markets far from the close trade less often.
- Side: if p − p0 ≥ `move` = 0.15 and p ≤ `cap` = 0.85, buy yes. If p0 − p ≥ `move` and p ≥ 1 − `cap` = 0.15, buy no. Else buy nothing.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee is paid on each fill.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: the side that a four-week move favours wins more often than its price says, by enough to pay the taker's fee, so the bankroll earns a little more than bills, and the settled positions earn more than 0 on each dollar staked.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. A loss on each dollar staked would point the other way: to overreaction, or to the reversal that the model also predicts.

## The test

`scripts/backtest.py kalshi-far-momentum` ran the rule once through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's `KXGDP` and `KXFED` markets, with the earlier Fed series, from 2 July 2021 to 4 December 2026. `KXGDP` was pulled on this machine for this run with `scripts/pull_series.py KALSHI-GDP`: 225 markets, 215 of them with trades, 121,873 trades. The rule is `open_familyoffice/strategies/kalshi/trading/kalshi_far_momentum.py`, which gives the `step` of `kalshi_momentum.py` only the markets that close 30 days or more later. Its tests are in `tests/test_kalshi_far_momentum.py`. Then `--family` reran the family's other members, `kalshi-momentum` and `kalshi-weekly-vwap-momentum`, so each record counts the family's 3 trials. Neither verdict changed: both are still rejected.

## The result

**Rejected.** The bankroll earned +5.9% a year, against bills' +3.7% a year. Its Sharpe ratio was +0.51, its drawdown 6.1%, and its mean gross exposure 2.7% (`backtests/kalshi-far-momentum.json`). The mean excess over bills is above 0, but the deflated Sharpe ratio is 0.75 against the level of 0.95, over the family's 3 trials, and StepM doesn't reject. Of 2,643 orders, 176 filled at later taker trades. Fees were 2.0% of the starting capital. The whole span is after the source's publication in 2015, so the `after the source` check reads the same run: mean excess above 0, Sharpe +1.38 on that check's basis.

The thesis held in part, and not where the mechanism said it should be strongest. 167 positions settled, at a cost of $75,940 with fees, and they paid $89,780: +18.2% on each dollar staked. Their side won 58.1% of the time. The equal-weighted mean of the positions' returns was −4.5%: the small fills lost, and the large ones won. By series (wins are positions that paid more than they cost):

| Series | Positions | Staked | Won | Return on each dollar |
| --- | --- | --- | --- | --- |
| Fed | 79 | $49,125 | 58.2% | +33.5% |
| GDP | 88 | $26,815 | 58.0% | −9.7% |

The thesis put the stronger case on GDP, whose inputs are released month by month. It is the Fed markets that earned. By the year of the meeting, the Fed's positions earned +29.4% (2022), −46.9% (2023), +69.8% (2024), +29.0% (2025) and −0.2% (2026, $1,332 staked). So most of the gain is from the cutting cycle of 2024 and 2025, when the price of a cut rose for months before each meeting, for example September 2024's 5.00% threshold, where $2,412 of no paid $7,342. One cutting cycle and a large loss in 2023 aren't evidence that the gain holds across rate cycles. The GDP positions earned in each year from 2021 to 2025, and lost 90.6% of $6,814 staked in 2026. In both series the no side earned more than the yes side (Fed +45.3% against +26.0%, GDP +14.5% against −19.6%). Neither split was in the thesis, so neither is a rule now. A Fed-only rule would be a new trial in this family.

`kalshi-momentum` found that Fed moves reversed in a market's last month. Here, before the last month, they continued. This fits the model, in which underreaction comes first and reversal later. But 21 and 79 positions are too few to tell this from noise.

## What it had to do without

- **No order book.** The rule reads the last trade, and an order fills only at later taker trades on its side. Only 176 of 2,643 orders filled, so the mean exposure was 2.7%. Far from the close, the markets trade little.
- **No outside view of the news.** The rule sees only the contracts' own prices. It can't tell a move on news, such as a GDPNow update or a Fed speech, from a move on one order.
- **A short sample with no full rate cycle.** Kalshi's Fed markets start in 2021 and its GDP markets in mid-2021, so the sample has one hiking cycle and one cutting cycle.

## Literature

Each source the thesis cites is covered: Ottaviani and Sørensen (2015) by #1682, and Page and Clemen (2013) by `docs/literature/prediction-market-calibration.md`. No new issue was opened.
