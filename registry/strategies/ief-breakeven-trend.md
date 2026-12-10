# Intermediate Treasuries while inflation expectations fall

Draw `draw-1210165415`: an explore draw for a quarterly strategy in the bond market. The draw suggested `IEF`, `TLT`, `AGG`, `HYG` and `VWEHX`. This unit is not a revision of another unit, and it has no `family`. This thesis was written before any test.

## The claim

Intermediate Treasuries (`IEF`) earn more than bills, after costs and for each unit of risk, in the quarters after the market's 10-year inflation expectations have fallen over a year. They earn less in the quarters after those expectations have risen. So a rule that holds `IEF` only after a one-year fall in the 10-year breakeven inflation rate has a higher Sharpe ratio than `IEF` bought and held, and a smaller largest loss.

## The mechanism

- A nominal Treasury yield is about the real yield plus the inflation that investors expect, plus a premium for inflation risk. When expected inflation falls, nominal yields tend to fall and Treasury prices rise.
- Inflation expectations move in long, slow runs. Survey and market measures adjust to new inflation data in steps, and the Fed answers a trend in inflation slowly, over many meetings. Brooks (2017) calls this macro momentum: bond markets underreact to a one-year trend in inflation, so the trend predicts the next period's bond return. Brooks measures the trend with realised inflation (CPI). This rule measures it with the breakeven rate, the market's own expectation, which moves before CPI does.
- The ones who lose are holders of nominal bonds who do not adjust their duration to the trend in inflation, such as index funds and investors who must hold a fixed duration, and those who sell bonds late after inflation has already turned.

## The sources

- Brooks, J. (2017). *A Half Century of Macro Momentum*. AQR Capital Management white paper. Its inflation theme holds government bonds when the one-year change in inflation is negative, and shorts them when it is positive. Its sample ends in **December 2016** (sample end 2016-12-31), and AQR's page gives **10 August 2017** as its publication day, as `ief-macro-momentum` and `tlt-unemployment-trend` record. The backtest splits there. The literature issue is #1541.
- The use of the breakeven rate in place of the CPI is my adaptation, not Brooks's rule. The rule uses only the inflation theme, in one country, long or bills, not the paper's four themes long and short.
- Related units: `ief-macro-momentum` (monthly, four themes, CPI for inflation; rejected) and `tlt-unemployment-trend` (quarterly, the growth theme alone; rejected). This unit tests the inflation theme alone, with a market measure, at a quarterly horizon.

## What the dependency graph says

There is no research report for `IEF` or for `T10YIE` (`docs/tickers/IEF.md` and `docs/tickers/T10YIE.md` do not exist), and the committed graph file lists only its members, not its edges. The rule rests on no graph edge, so it neither agrees nor disagrees with one, and it sets no `edges`.

## The exact rule

- Ticker traded: `IEF`, with its coupons reinvested. Benchmark: `IEF` bought and held (`benchmark: IEF`).
- Signal: FRED's 10-year breakeven inflation rate (`T10YIE`, daily, from 2003), as known then. A market rate, so it is not revised.
- Horizon: quarterly. At the start of each quarter, hold `IEF` when `T10YIE` is below its value 252 daily values earlier (about a year). Otherwise hold bills. No short.
- Parameters: `window: 252` and `zero: 0`. The window is Brooks's one-year change. None was searched.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above `IEF`'s, with a smaller largest loss, because the rule is out of `IEF` in the rising-inflation years such as 2021–2022, and in `IEF` in the falling-inflation years such as 2008 and 2020. It should be in `IEF` about half the time.

Refuted if the net Sharpe ratio is not above `IEF`'s, or if the largest loss is not smaller, or if the deflated Sharpe ratio is below the harness's level. If it beats `IEF` only before 2016-12-31, the edge did not hold after the source.
