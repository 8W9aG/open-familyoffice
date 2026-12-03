# Buy the favourite side of Kalshi's Fed-decision markets a month before the meeting

Draw `draw-1203111013`: an explore draw for a monthly strategy in the prediction markets market. This thesis was written before any test. The harness had no replay for event contracts when it was drawn: a Kalshi contract replay (part of #1496) is built in its own PR, from the claim of `draw-1203105520` (#1660). This unit waits for it. Each contract that the rule buys is one FOMC meeting's market, bought about a month before the meeting, so its trades come about once a month.

## The claim

On Kalshi, a price a month or more before resolution sits too close to 50%: the event happens more often than a high price says, and less often than a low price says. So buy the favourite side of each Fed-decision market about a month before its meeting, as a taker who pays the fee, and hold it to settlement. The return on the money staked, after Kalshi's fees, is above the bill rate.

## The mechanism

Far from resolution, traders hedge, hold views with little conviction, and pay to keep cheap options on a surprise. Few traders hold capital in a contract for a month to push a 75c price to the 80c that the evidence supports, because that money earns little until the meeting. So prices stay compressed toward 50%. The losers are the buyers of the cheap side, who pay too much for a surprise, and the sellers of the favourite who need cash before the meeting. The Fed signals its decisions weeks ahead through speeches and minutes, so a favourite a month out is right more often than its price says.

## The sources

- Le (2026), "Decomposing Crowd Wisdom: Domain-Specific Calibration Dynamics in Prediction Markets", arXiv:2602.19520, reviewed in `docs/literature/crowd-wisdom-calibration.md`. On 64.7 million Kalshi trades from July 2021 to December 2025, the recalibration slope rises with time to resolution, from 0.99 under one hour to 1.32 over one month, averaged across cells. A slope above 1 means prices too close to 50%. The source states its sample end as December 2025 (the day is not given) and was first published on 23 February 2026. So the spec's `source` gives the publication date, 2026-02-23, and no sample-end day. The span after it is out of sample.
- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: Kalshi's favourite–longshot bias, its taker fee, and the warning that takers lose much more than makers.

At slope 1.32, a 70c price recalibrates to about 75c, a gain of about 5c on a contract whose taker fee is 0.07 × 0.70 × 0.30 ≈ 1.5c. The source's slope is an average across domains. It is not measured for Fed markets alone, and economics markets may be better calibrated than politics.

## The exact rule

- Series: Kalshi's `KXFED` (the upper bound of the federal funds target after each FOMC meeting, with its earlier `FED-` markets). Each market is one threshold for one meeting, such as "upper bound above 4.25% after the December meeting".
- Decision: once a day at 00:00 UTC, for each market that is open and closes from `min_days` = 21 to `max_days` = 35 days later. Each market is bought at most once.
- Favourite: the last traded yes price before the decision. If it is from `low` = 0.60 to `high` = 0.95, buy yes. If it is from 1 − `high` = 0.05 to 1 − `low` = 0.40, buy no. Else buy nothing. Near 50% there is no favourite, and above 95c the gain is too small for the fee and the money tied up.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee, 0.07 × C × P × (1 − P) rounded up to the cent, is paid on each fill.
- Exit: none. Each contract is held to its settlement, and pays 1 or 0 (or the fraction that Kalshi pays) at the time of its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: a return on the money staked of a few percent per contract after fees, a small return a year on the bankroll above bills, and rare large losses when the Fed surprises. There are only about eight meetings a year, and markets of one meeting share one outcome, so the sample is small and the score will be uncertain.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it.
