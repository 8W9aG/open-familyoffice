# Buy no on Kalshi's far Fed markets while employment growth is weak

Draw `draw-1209005610`: an explore draw for a quarterly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads a price history with no size or side, which the contract replay can't fill. The Polymarket Bitcoin series are daily and monthly. So this unit trades Kalshi's Fed markets, two to six months before they close, and reads a series that no strategy here reads yet: nonfarm payroll employment (FRED's `PAYEMS`). This thesis was written before any code or any test.

## The claim

Markets that price the Fed's future policy rate price it too high on average, and most of all when employment growth is weak. Each Kalshi Fed market asks whether the upper bound of the target rate will be above a threshold after one FOMC meeting. So when employment growth over a year is below its long-run mean, no is underpriced two to six months before the meeting, by more than bills and Kalshi's taker fee.

## The mechanism

A contract that pays when the policy rate falls pays in bad times, or so it seems that its buyers should accept a low return. Piazzesi and Swanson (2008) find the opposite in fed funds futures. The futures rate was above the rate that followed, by 3 to 5 basis points a month of horizon, and by more when employment growth was low. They read it as a risk premium that moves with the business cycle. It could also be slow learning: traders expect the Fed to cut later and by less than it does in a slowdown. This test can't tell the two apart.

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
