# High-yield bonds after an hour of rising stocks

Draw `draw-1203103339`: an explore draw for an hourly strategy in the bond market. This thesis was written before any test.

## In brief

- **Claim:** Stock returns lead the returns of high-yield bonds within the hour.
- **Rule:** Each hour, hold HYG for the next hour when SPY rose over the last hour, else bills.
- **Result:** Sharpe -22.14 against HYG's +0.27 from 2007 to 2026, with a drawdown of 100% against 35%; rejected.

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
- Kwan (1996), cited by `hyg-equity-lead`, reports the lead at the firm level. This unit does not rest on it.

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

## The result

**Rejected.** Run on 2024-01-05 to 2026-12-02, 5,070 hourly periods, from the start of Yahoo's hourly bars for HYG. It is the third trial of the family.

| Metric | Strategy, net | HYG bought and held |
| --- | --- | --- |
| A year | -8.7% | +4.8% |
| Volatility | 3.1% | 4.5% |
| Sharpe ratio | -4.29 | +0.09 |
| Max drawdown | -23.9% | -5.1% |

- The deflated Sharpe ratio is 0.000 over 3 trials, below the level of 0.95. StepM does not reject zero alpha. Its mean excess over HYG held is -0.000077 a period after costs and UK tax.
- It is in HYG 53% of the time, with a turnover of 50% a rebalance: it switches in or out about every other hour.
- **There is no lead to pay for.** The harness's trading-speed check finds that its return before costs is not positive, so the lead is not there at one hour even before costs. Costs then summed to 25% of capital, at HYG's quoted 1 bp spread. This is different from the weekly unit, whose Sharpe ratio before costs was about +0.5.
- **After the source** (Downing, Underwood and Xing 2009, split at 2009-12-31): the whole run is after it. On the harness's out-of-sample measure, its Sharpe ratio there is -2.90 against HYG's +1.05, and its mean excess is below 0.
- The family's rerun leaves `hyg-equity-lead` and `hyg-equity-crash-exit` rejected, as before.

The thesis is refuted: the net Sharpe ratio is far below HYG's, the deflated Sharpe ratio is below the level, and the return before costs is not positive. HYG's own price follows SPY within the hour, so whatever lag the bonds under it have does not show in the ETF at this horizon.

**Note, 2026-12-12.** The rerun for `hyg-equity-lead-daily-lag` (the family's fourth trial) ran this unit on the longer hourly store, which now holds Yahoo's hourly bars for HYG and SPY back to 2007. On 2007-04-11 to 2026-12-10 it is still rejected. It loses all its capital (Sharpe -21.42 against HYG's +0.26), mostly to the range-based spread estimate before 2024, and its return before costs is about 0.6% of capital in total. The In brief above gives the result of the first run, from 2024.

## What it had to do without

- The source could not be read, so the lag it measures was not checked. The one-hour lookback is my choice, and it was not searched.
- About two years of hourly bars with no crisis in them, so the test has little power and no stress period.
- Bars at finer than one hour. A lead of some minutes would be inside one Yahoo bar and can't be seen here.
- The bonds' own trade prices (TRACE), which lag more than the ETF does. The `wanted` entry asks for them.

## Literature issues opened

None. Downing, Underwood and Xing (2009) already has issue 1484, and Kwan (1996) has issue 1483.

## Note, 2026-12-25: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held more than its limit. Now the purchase waits for the sale (#4243). The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from −22.15 to −22.14, and the largest drawdown stays at 100.0%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
