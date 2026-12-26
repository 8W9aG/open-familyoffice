# Metal futures held across scheduled FOMC statements

Draw `draw-1203230630`: a revise draw for `metals-pre-fomc` (hourly, futures). It is the sixth trial in the family `metals-macro-announcement`, and the earlier units stay published unchanged. This thesis was written before any test.

## In brief

- **Claim:** Metal futures earn a premium as scheduled FOMC statements resolve, not in the hours before them.
- **Rule:** Hold GC, SI and HG from 13:00 to 16:00 ET around each scheduled FOMC statement, else bills.
- **Result:** Return -2.7% a year against bills' +4.2% from 2024 to 2026, Sharpe -1.09, with a drawdown of 11%; rejected.

## What failed in `metals-pre-fomc`

It held COMEX gold (`GC`), silver (`SI`) and copper (`HG`) in equal shares from 24 hours to 2 hours before each scheduled FOMC statement. It was rejected: after costs and before UK tax, its 19 windows made almost exactly what bills made (Sharpe +0.02, DSR 0.25). Its costs passed the trading-speed check (28% of the Sharpe ratio before costs). So costs were not the reason it failed. The return before costs in the hours before the statement was too small. The metals showed no pre-FOMC drift. Its gold-only sibling, `metals-pre-fomc-gold`, made a small positive excess, but that window was chosen from the family's own slice table.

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

## The result

The test: `scripts/backtest.py metals-fomc-statement --family`, on Yahoo's hourly continuous futures from 2024-07-12 to 2026-12-03 (13,764 periods), with idle cash at the three-month bill rate (`DTB3`), IBKR futures costs on the range estimate of the spread (#1175), and UK tax. The family's other five units were run again with it, so that each record counts 6 trials. All five stay rejected.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over 6 trials. StepM does not reject a zero alpha. The mean excess over cash after costs and tax is −0.000013 a period, so the excess check fails. The position check fails too: the mean gross exposure is 0.41%, 57 hours in 2.4 years. The look-ahead oracle and the tax check pass.

| Metric | This unit, net (trial 6) | `metals-pre-fomc`, net (trial 4) | Cash (`DTB3`) |
| --- | --- | --- | --- |
| Total | −8.1% | +10.4% | +10.4% |
| A year | −3.5% | +4.2% | +4.2% |
| Volatility | 5.7% | 3.3% | 0.2% |
| Sharpe ratio | −1.31 | +0.02 | |
| Max drawdown | −11.2% | −4.2% | 0.0% |
| Mean gross exposure | 0.41% | 2.9% | |
| Costs, a share of capital | 3.1% | 3.8% | |

**The thesis did not hold.** Its refutation was a mean excess over cash at or below zero after costs and tax. The excess is clearly below zero. The return before costs is also below zero, so costs are not the reason it fails.

**Each meeting.** The held hours are the bars from 17:00 to 20:00 UTC (18:00 to 21:00 in winter), which are 13:00 to 16:00 ET, as the rule intends. Over the 19 statements, the mean return of the three held hours with costs is −0.94% a meeting, with a standard deviation of 1.98% (`t = −2.07`). Only 5 of the 19 meetings made money. The worst meeting, 2025-07-30, lost 7.6%, mostly in the statement's hour. That was the day COMEX copper fell by about a fifth when refined copper was left out of the US copper tariff. That news is not the FOMC's. Without that meeting, the mean is still about −0.57% a meeting. So the sign does not depend on it.

**After the source.** Brusa, Savor and Wilson was published on 2019-07-30, so the whole run is after the source. Over it the harness reports a Sharpe ratio of −0.59 before tax and a mean excess of −0.0013% a period. The source tests stocks on the days around FOMC meetings, not metals in the hours of the statement. So this is not a test of its own claim. In this sample, the metals were not paid to hold FOMC risk across the statement. They lost money then, which is the opposite of a premium.

**What the family shows now.** Six trials have held the metals before, across and after scheduled news. Only gold before FOMC statements (`metals-pre-fomc-gold`) made more than bills, and that window came from the family's own data. Held across the FOMC statement, the metals lose. The family's 2.4 years of hourly bars show no announcement premium in the metals that a new trial could test without fitting to this sample. A further trial needs a longer record.

## What it did without

- **A long intraday record.** About 2.4 years of hourly bars and 19 FOMC statements.
- **Quoted spreads for futures.** `GC`, `SI` and `HG` are on the range estimate (#1175). A spread estimated from the bar's range may not show the cost of a fill in the statement's hour.
- **Adjusted futures.** The returns include roll jumps (#464).
- **News other than the FOMC.** The rule can't leave out a day when other news, such as the copper tariff on 2025-07-30, falls in the same hours.

The dataset that would help most is multi-year hourly COMEX bars with quoted spreads (`databento-cme-globex`), under `wanted` in the YAML.

## Literature issues opened

None new. #1378 holds Brusa, Savor and Wilson (2020), #1282 Ai and Bansal (2018), and #1111 Savor and Wilson (2013).
