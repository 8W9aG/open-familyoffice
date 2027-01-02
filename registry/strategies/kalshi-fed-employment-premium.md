# Buy no on Kalshi's far Fed markets while employment growth is weak

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1209005610`: an explore draw for a quarterly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads a price history with no size or side, which the contract replay can't fill. The Polymarket Bitcoin series are daily and monthly. So this unit trades Kalshi's Fed markets, two to six months before they close, and reads a series that no strategy here reads yet: nonfarm payroll employment (FRED's `PAYEMS`). This thesis was written before any code or any test.

## In brief

- **Claim:** Markets price the Fed's policy rate too high while employment growth is weak, so no is underpriced in Kalshi's far Fed markets.
- **Rule:** While payrolls grew less than 1.35% in a year, buy no at 15c to 85c in Fed markets 60 to 180 days from the close, with 3% each, and hold it.
- **Result:** Sharpe +0.04 and +3.8% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 1.2%; rejected.

## The claim

Markets that price the Fed's future policy rate price it too high on average, and most of all when employment growth is weak. Each Kalshi Fed market asks whether the upper bound of the target rate will be above a threshold after one FOMC meeting. So when employment growth over a year is below its long-run mean, no is underpriced two to six months before the meeting, by more than bills and Kalshi's taker fee.

## The mechanism

A contract that pays when the policy rate falls pays in bad times, so its buyers might accept a low return, as for insurance. Piazzesi and Swanson (2008) find the opposite in fed funds futures. The futures rate was above the rate that followed, by 3 to 5 basis points a month of horizon, and by more when employment growth was low. They read it as a risk premium that moves with the business cycle. It could also be slow learning: traders expect the Fed to cut later and by less than it does in a slowdown. This test can't tell the two apart.

Kalshi's prices should hold the same error if its traders and market makers price each meeting from the futures. Who loses: the buyers of yes, who pay for a rate path that stays high while the labour market slows.

What can refute it: the premium may have been the product of one sample with two recessions and a falling rate. Futures traders have had the paper since 2008. And Kalshi's traders hold small positions, so they may ask for no premium at all.

## The sources

- **Main source:** Piazzesi, M. and Swanson, E. T. (2008), "Futures prices as risk-adjusted forecasts of monetary policy", *Journal of Monetary Economics* 55(4), 677–691, read in full from the author's copy. Its sample is October 1988 to December 2005. It went online on 2 May 2008.
  - Table 1, Panel A: the mean excess return was 38 basis points a year on the two-month contract and 61 on the six-month one, both significant.
  - Table 1, Panel C, and section 2.3: employment growth is the change over a year in the log of nonfarm payrolls, in real-time data. It predicts the excess return for contracts with two months or more to maturity. A growth rate 1 percentage point lower raises the expected excess return by 20 to 73 basis points a year, and the effect grows with the horizon.
  - Over its sample, the mean of employment growth was 135 basis points.
- **Second source:** Page and Clemen (2013), reviewed in `docs/literature/prediction-market-calibration.md`, who find that prediction markets are less well calibrated far from expiry.

## The exact rule

- Series: Kalshi's `KXFED`, with its earlier `FED` markets (`KALSHI-FED`).
- Signal: `PAYEMS`, as known at the decision. Growth is the log of the newest month's value over the log of the value 12 months before it, as a difference. Both values come from the data known then.
- Decision: once a day at 00:00 UTC. When growth is below `growth` = 0.0135, the rule is on. Otherwise it buys nothing.
- Markets: each open market with a threshold in its id that closes from `min_days_to_close` = 60 to `days_to_close` = 180 days later. These are the paper's two to six months.
- Price: buy no when its last traded price is from `low` = 0.15 to `high` = 0.85.
- Stake: `stake` = 3% of the bankroll for each market. Each market is bought at most once.
- Fill: as a taker, at later trades in which a taker bought no, within one day. Kalshi's taker fee is paid on each fill.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. The benchmark is cash.

The level of 1.35%, the 12 months and the two to six months are the paper's. The price band is the one that `kalshi-fed-bill-lead` used. The stake is a round number. Nothing is searched.

## What I knew before the test

The rule comes from a paper whose sample ends in 2005, but I know the broad path of rates from 2021 to 2026: the Fed raised in 2022 and 2023, and cut from September 2024. I also know that employment growth was high in 2021 to 2023. So I expect the rule to be off during the increases. That is what the paper's rule says, but I chose this paper with that knowledge, and the test is weaker for it.

`kalshi-fed-bill-lead`, `kalshi-fed-far-favourites` and `kalshi-far-momentum` also trade far Fed markets. None of them earned much over bills, and few of their orders filled.

## The result expected, and what refutes it

Expected: no wins more often than its mean price by a few points, so the bankroll earns a small excess over bills. The sample is short: the meetings in one slowdown are close to one event.

The claim is refuted if the mean excess return over bills is at or below 0. It isn't supported if the harness rejects the unit.

## The test

`scripts/backtest.py kalshi-fed-employment-premium` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`), from 4 July 2021 to 9 December 2026. The rule is `open_familyoffice/strategies/kalshi/kalshi_fed_employment_premium.py`, and its tests are in `tests/test_kalshi_fed_employment_premium.py`. It is one trial. A second run, after a change to the code that left the rule as it was, gave the same result. `PAYEMS` was pulled with all its vintages, 13,697 lines, so growth is read as it was known on each day. The stored Kalshi trades end on 3 December 2026.

The breakdown below comes from the same rule on the same data, with each fill recorded. It gives the same 78 fills and the same fees as the run, and it isn't a second trial.

## The result

**Rejected.** The bankroll earned +3.8% a year, against bills' +3.7% a year: a total of +22.2% against +22.0%. Its Sharpe ratio was +0.04 and its drawdown 1.2% (`backtests/kalshi-fed-employment-premium.json`). The deflated Sharpe ratio is 0.54 against the level of 0.95, over 1 trial, and StepM doesn't reject. The mean gross exposure was 0.56%, under the harness's least of 1%.

Growth, as known then, was 5.6% in July 2021 and fell slowly. It first stayed below 1.35% from February 2025. So the rule was off for the first three and a half years, and the first fill was on 10 February 2025. The test is of less than two years, in one slowdown.

It also held very little. Of 4,984 orders, 78 filled, and a fill spent 3% of its order's budget on average. The replay buys a market once, so a first fill of a few contracts ended that market's buying. $8,251 was staked in all from a bankroll of $100,000, with $161 of fees.

57 positions in 13 meetings had settled:

| Meetings | Positions | No won | Cost | Gain after fees |
| --- | --- | --- | --- | --- |
| May to July 2025 | 7 | 0 | $1,304 | −$1,304 |
| September 2025 to March 2026 | 17 | 9 | $6,096 | +$1,866 |
| April to October 2026 | 33 | 15 | $688 | −$130 |
| All | 57 | 24 | $8,089 | +$431 |

**The thesis was not supported.** No won 24 of 57 positions, 42%, at a mean price of 56c. So by count, no was too dear, not too cheap. By the dollar, the positions gained 5.3%, because the larger fills were in the meetings from September 2025 to March 2026. The sizes were set by how much others traded, not by the rule, so that gain isn't evidence for the claim. The strict test of the thesis, a mean excess over bills at or below 0, didn't fail: the mean excess was +0.0001% a day, which is zero for any practical use. The thresholds of one meeting settle together, so 57 positions are at most 13 separate events.

**After the source.** The paper's sample ends on 31 December 2005, so all 1,985 days are after it. The harness's check passes on the same mean excess of about zero. It says nothing more than the result above.

## What it had to do without

- **An order book.** The replay fills only at later taker trades, and Kalshi's Fed markets trade little two to six months before a meeting. An order that rests for longer (`until`) would fill more, but that is another rule and a new trial.
- **Fed funds futures.** The paper's premium is in the futures. Without them, this test can't say whether Kalshi's prices hold the futures' premium, or whether the premium still exists.
- **A second slowdown.** Kalshi's Fed markets start in 2021, and employment growth has been below the level only once since then.
- **The size of the premium.** The paper's regression also reads the futures rate, and it gives an expected error in basis points. This rule uses only whether growth is below its mean.

The first two are under `wanted` in the spec.

## Literature

Piazzesi and Swanson (2008) had no page and no issue, so #2316 was opened for it. Page and Clemen (2013) is covered by `docs/literature/prediction-market-calibration.md`.
