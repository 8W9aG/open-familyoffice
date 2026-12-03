# High-yield bonds after an hour of rising stocks

Draw `draw-1203103339`: an explore draw for an hourly strategy in the bond market. This thesis was written before any test.

## The claim

Stock returns lead the returns of high-yield corporate bonds within the day. So at the close of each hourly bar, hold HYG, the iShares high-yield corporate bond ETF, for the next bar when SPY's return over the last hourly bar is above 0, and three-month bills otherwise. The rule earns more per unit of risk than HYG bought and held.

## Why a revision

This is a new trial in the family of `hyg-equity-lead`, which tested the same claim on a weekly rule and was rejected. Its write-up found that costs took 171% of its Sharpe ratio before costs, which was about +0.5, so the lead may be there before costs. It also found that the cost rested on the harness's estimate of HYG's spread from daily ranges, because HYG has a quoted 1 bp spread in the registry only from 2024-01-01. This revision addresses both points:

- It tests the lead at the horizon that the main source measures, one hour, not one week.
- Yahoo's hourly bars start in 2024, so every bar of this test uses HYG's quoted 1 bp spread, not the estimate.

It trades far more often than the weekly rule, so its costs a year can be higher even at 1 bp. That is the main risk to it.

## The mechanism

A high-yield bond is close to equity: its value moves with the issuer's assets, as the stock does. News about a firm or the economy reaches the stock market first, because stocks trade more, at lower cost, on exchanges. High-yield bonds trade over the counter, seldom, at wide spreads, so their prices take time to catch up. HYG trades on an exchange, but its market makers hedge with the bonds under it and price it against them, so its price can also lag SPY by some part of an hour. The ones who lose are traders who buy or sell HYG in the hour after stocks moved, at a price that does not yet show that move.

## The sources

- Downing, Underwood and Xing (2009), "The relative informational efficiency of stocks and bonds: an intraday analysis", Journal of Financial and Quantitative Analysis 44(5). It reports that stock returns lead bond returns at intraday horizons, and more for high-yield bonds than for investment-grade ones, as `hyg-equity-lead` cites it. Its pages could not be read for this unit either: SSRN refused the fetch and Cambridge Core timed out twice. So its sample end and the exact lag it measures were not read, and the one-hour lookback is my choice. The split for the out-of-sample check is at its publication year, 2009, from the citation's volume, which is before Yahoo's hourly bars start in 2024, so the whole test is after it.
- `hyg-equity-lead`: the weekly unit that this revises.
- Kwan (1996), cited by `hyg-equity-lead`, reports the lead at the firm level on weekly data. This unit does not rest on it.

## The exact rule

- Ticker traded: HYG.
- Signal ticker: SPY, read with `ticker()`. It is listed in `tickers` only so that the rule can read it: a `when` that is true only on HYG keeps it out of the book (#1411).
- Horizon: hourly, on Yahoo's hourly bars.
- Signal: hold HYG for the next bar while `return(ticker(SPY), lookback) > 0`, with `lookback: 1` hourly bar. The return over the first bar of each day spans the night. The lookback is the only parameter, and it was not searched.
- Sizing: the whole book long HYG while the signal holds, else bills.
- Benchmark: HYG bought and held, set with `benchmark: HYG`.
- `family: hyg-equity-lead`, so the DSR counts both trials.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above HYG's, because HYG's return in the hour after SPY rose is higher than in the hour after SPY fell.

Refuted if the net Sharpe ratio is at or below HYG's, or the deflated Sharpe ratio is below the harness's level, or the costs take more than a third of its gross Sharpe ratio. About two years of hourly bars give little power, so a result that is not rejected is weak evidence too.
