# High-yield bonds after a day of rising stocks, traded hourly

Draw `draw-1211201154`: a revise draw for an hourly strategy in the bond market, which names `hyg-equity-lead-hourly`. This thesis was written before any test.

## In brief

- **Claim:** Stock returns lead high-yield bond returns by about one trading session.
- **Rule:** Each hour, hold HYG for the next hour when SPY rose over the last 7 hourly bars, else bills.
- **Result:** Sharpe -0.64 against HYG's +0.26 from 2007 to 2026, with a drawdown of 47% against 35%; rejected.

## The claim

Stock returns lead the returns of high-yield corporate bonds, and the lead takes about a trading day to show in HYG, not one hour. So at the close of each hourly bar, hold HYG, the iShares high-yield corporate bond ETF, for the next bar when SPY's return over the last 7 hourly bars (about one trading session) is above 0, and three-month bills otherwise. The rule earns more per unit of risk than HYG bought and held.

## Why a revision

This is the fourth trial in the family of `hyg-equity-lead`. What failed before:

- `hyg-equity-lead` (weekly, SPY's 5-day return): its Sharpe ratio before costs was about +0.5, but costs on the range-based estimate of HYG's spread took 171% of it. Rejected.
- `hyg-equity-crash-exit` (weekly, out only after SPY fell 2% in a week): rejected.
- `hyg-equity-lead-hourly` (hourly, SPY's last-hour return): its return before costs was not positive. HYG follows SPY within the hour, so a lag of one hour has nothing left in it. Rejected.

So the lead is there at a week before costs and gone at an hour. This revision tests the lag between them, one trading session, and keeps the hourly bars. That keeps two things from the hourly unit: every bar uses HYG's quoted 1 bp spread from 2024, not the range estimate, and the position can change at the first hourly close after the signal changes, not at the next week's start. A signal over 7 bars changes sign less often than one over 1 bar, so turnover should also fall well below the hourly unit's 50% a rebalance.

## The mechanism

A high-yield bond is close to equity: its value moves with the issuer's assets, as the stock does. News reaches the stock market first, because stocks trade more, at lower cost, on exchanges. High-yield bonds trade over the counter, seldom, at wide spreads, so their prices take time to catch up. HYG trades on an exchange, and its market makers price it against SPY at once for the part of its move that is plain equity beta. The part that comes from the bonds under it, whose dealers mark them slowly, should take longer: about a day, as the dealers' quotes and the fund's NAV catch up. The ones who lose are traders who buy or sell HYG in the day after stocks moved, at a price that does not yet show all of that move.

## The sources

- Downing, Underwood and Xing (2009), "The relative informational efficiency of stocks and bonds: an intraday analysis", Journal of Financial and Quantitative Analysis 44(5), as `hyg-equity-lead` and `hyg-equity-lead-hourly` cite it. It reports that stock returns lead bond returns at intraday horizons, more for high-yield bonds. Its pages were not read for this unit (unattended run, no web access; there is no page for it in `docs/literature/`), so its sample end and the lags it measures were not read. The 7-bar lookback is my choice, set from the family's results above, and it was not searched. The split for the out-of-sample check is at its publication year, 2009, which is before Yahoo's hourly bars start in 2024, so the whole test is after it.
- Kwan (1996), cited by `hyg-equity-lead`, reports the lead at the firm level over days and weeks. This unit does not rest on it.
- The family's three earlier units, above.

## What the dependency graph says

There is no report for HYG in `docs/tickers/`. The graph's suggested edges into HYG (`registry/graphs/suggested-edges.json`, the build as of 2020-01-01) are from UK and euro-area three-month rates (monthly, lags 4 and 5, negative) and from VWEHX, Vanguard's high-yield fund (daily, lag 5, positive). The graph has no hourly frequency and no SPY-to-HYG edge among those suggestions. This thesis uses none of these edges.

## The exact rule

- Ticker traded: HYG.
- Signal ticker: SPY, read with `ticker()`. It is listed in `tickers` only so that the rule can read it: a `when` that is true only on HYG keeps it out of the book (#1411).
- Horizon: hourly, on Yahoo's hourly bars.
- Signal: hold HYG for the next bar while `return(ticker(SPY), lookback) > 0`, with `lookback: 7` hourly bars. Yahoo gives 7 hourly bars for each US session (the last one is half an hour), so this is SPY's return over about the last session. The lookback is the only parameter, and it was not searched.
- Sizing: the whole book long HYG while the signal holds, else bills.
- Benchmark: HYG bought and held, set with `benchmark: HYG`.
- `family: hyg-equity-lead`, so the DSR counts all four trials.

## The result expected, and what refutes it

Expected: a return before costs that is positive, and a net Sharpe ratio above HYG's, because HYG's return in the hours after a session in which SPY rose is higher than after a session in which SPY fell.

Refuted if the net Sharpe ratio is at or below HYG's, or the deflated Sharpe ratio is below the harness's level, or the return before costs is not positive. About two years of hourly bars give little power, so a result that is not rejected is weak evidence too.

## The result

**Rejected.** The hourly store now holds Yahoo's hourly bars for HYG and SPY back to 2007, so the harness ran on 2007-04-11 to 2026-12-10, 34,647 hourly periods. It is the fourth trial of the family.

| Metric | Strategy, net | HYG bought and held |
| --- | --- | --- |
| A year | -2.9% | +3.8% |
| Volatility | 6.6% | 10.2% |
| Sharpe ratio | -0.64 | +0.26 |
| Max drawdown | -47.3% | -35.2% |

- The deflated Sharpe ratio is 0.000 over 4 trials, below the level of 0.95. StepM does not reject zero alpha. Its mean excess over HYG held is -0.000036 a period after costs and UK tax.
- It is in HYG 55% of the time, with a turnover of 15% a rebalance, against 50% for the one-bar rule. So the longer lookback did cut the trading by about two thirds.
- **The lead is there before costs this time.** The harness's trading-speed check finds that its return before costs is positive, and that costs take 141% of it. The summed costs are 155% of capital over the run, so the summed return before costs is about 110% of capital, about 5.6% a year. The one-bar rule, rerun on the same longer sample, has a return before costs of about 0.6% of capital in total. So a lag of one session holds far more of the lead than a lag of one hour, as the thesis said.
- **Costs still take all of it.** Before 2024 the harness estimates HYG's spread from its daily ranges. From 2024, on HYG's quoted 1 bp spread, a rough split of the record's net returns gives about -1.9% a year for the strategy against +4.4% for HYG held (sums of the period returns times the periods a year, not the harness's figures). So it loses to HYG on the quoted spread too, not only on the estimate.
- **After the source** (Downing, Underwood and Xing 2009, split at 2009-12-31): on the harness's out-of-sample measure, its Sharpe ratio after the split is -0.50 against HYG's +0.55, and its mean excess is below 0. Before the split it is -0.23 against +0.17.

The thesis is refuted: the net Sharpe ratio is far below HYG's and the deflated Sharpe ratio is below the level. One part of it held: the return before costs is positive at a lag of one session, where it was not at one hour. But an hourly rule that switches about once every seven bars still pays more in costs than the lead gives.

### The family's rerun

The rerun leaves `hyg-equity-lead`, `hyg-equity-crash-exit` and `hyg-equity-lead-hourly` rejected, as before. `hyg-equity-lead-hourly` now runs from 2007 on the longer hourly store and loses all its capital, mostly to the range-based spread estimate before 2024; a dated note on its write-up says so.

## What it had to do without

- The source could not be read, so the lag it measures was not checked. The 7-bar lookback is my choice from the family's results, and it was not searched.
- HYG's quoted spread before 2024. The range-based estimate sets most of the costs in this run.
- A rule that trades the lead only when it is larger than the cost, such as a threshold on SPY's move. That is a different trial.
- The bonds' own trade prices (TRACE), which lag more than the ETF does. The `wanted` entry asks for them.

## Literature issues opened

None. Downing, Underwood and Xing (2009) already has issue 1484, and Kwan (1996) has issue 1483.
