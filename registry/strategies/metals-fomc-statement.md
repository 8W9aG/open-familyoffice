# Metal futures held across scheduled FOMC statements

Draw `draw-1203230630`: a revise draw for `metals-pre-fomc` (hourly, futures). It is the sixth trial in the family `metals-macro-announcement`, and the earlier units stay published unchanged. This thesis was written before any test.

## What failed in `metals-pre-fomc`

It held COMEX gold (`GC`), silver (`SI`) and copper (`HG`) in equal shares from 24 hours to 2 hours before each scheduled FOMC statement. It was rejected: after costs and tax, its 19 windows made almost exactly what bills made (Sharpe +0.02, DSR 0.25). Its costs passed the trading-speed check (28% of the Sharpe ratio before costs). So costs were not the reason it failed. The return before costs in the hours before the statement was too small. The metals showed no pre-FOMC drift. Its gold-only sibling, `metals-pre-fomc-gold`, made a small positive excess, but that window was chosen from the family's own slice table.

## The claim

The FOMC premium in the metals is paid when the policy news resolves, not in the hours before it. Hold `GC`, `SI` and `HG` from one hour before each scheduled FOMC statement to two hours after it, which covers the statement and the press conference. Their mean return in those hours is then positive after costs.

## The mechanism

Ai and Bansal (2018) show that, with risk preferences that are not expected utility, investors pay a premium to hold an asset over the resolution of macroeconomic uncertainty. The premium is earned at the announcement, not before it. Savor and Wilson (2013) find stocks and bonds earn most of their premium on scheduled announcement days. Brusa, Savor and Wilson find global stock markets earn high returns on days around FOMC meetings, and none around other central banks' meetings. Gold, silver and copper are priced off the dollar, real rates and growth, which the FOMC decision moves. So if the metals bear FOMC risk, the investor who holds them across the statement earns the premium, paid by those who cut exposure until the news is out.

This differs from `metals-macro-announcement`, which held across CPI and payroll releases and lost. That unit tested the news the FOMC sources say carries no premium for the metals. This one tests the FOMC statement, which no unit in the family has held across.

## The sources

- Brusa, F., Savor, P. and Wilson, M. (2020). One central bank to rule them all. *Review of Finance* 24(2), 263–304. It was published online on 2019-07-30. Its abstract, as read, states no sample end, so none is given. The backtest is split at the publication date, and the whole run is after it. #1378 holds its review. It tests stocks, not metals.
- Ai, H. and Bansal, R. (2018). Risk preferences and the macroeconomic announcement premium. *Econometrica* 86(4). #1282 holds its review.
- Savor, P. and Wilson, M. (2013), as `metals-pre-announcement` cites it. #1111 holds its review.
- The family's five runs. No run held the metals across an FOMC statement, so this window is not chosen from the family's data. The choice of FOMC statements over CPI and payrolls does follow from the earlier trials, so the DSR counts it as the family's sixth trial.

## The exact rule

- **Hold:** `GC`, `SI` and `HG` in equal shares, long.
- **When:** `before(2) or after(1)` on the scheduled FOMC statement (`macro-calendar`, `fomc.statement`, field `scheduled`, 14:00 ET). The rule acts at the start of each bar and holds the bar after it. So the decisions at 12:00, 13:00 and 14:00 ET hold the bars from 13:00 to 16:00 ET: the hour before the statement, the statement's hour, and the press conference's hour.
- **Else:** three-month bills (`DTB3`).
- **Parameters:** `lead_hours: 2`, `lag_hours: 1`.
- **Benchmark:** cash.

## The result expected, and what refutes it

Expected: about 19 windows in Yahoo's 2.4 years of hourly bars; a positive mean return before costs in the held hours; costs near `metals-pre-fomc`'s 3.8% of capital, as the count of round trips is the same; and a positive mean excess over cash after costs and tax.

Refuted if the mean excess over cash after costs and tax is at or below zero, or if costs take more than a third of the Sharpe ratio before costs. With 19 events and six trials in the family, a DSR at the level of 0.95 is unlikely even if the edge is real. So a positive excess with a low DSR is weak support, not proof.
