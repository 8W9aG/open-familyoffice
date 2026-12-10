# Intermediate Treasuries while inflation expectations fall

Draw `draw-1210165415`: an explore draw for a quarterly strategy in the bond market. The draw suggested `IEF`, `TLT`, `AGG`, `HYG` and `VWEHX`. This unit is not a revision of another unit, and it has no `family`. This thesis was written before any test.

## In brief

- **Claim:** Intermediate Treasuries earn more than bills in the quarters after the market's 10-year inflation expectations have fallen over a year.
- **Rule:** Each quarter, hold IEF while the 10-year breakeven inflation rate is below its value 252 days earlier, else bills.
- **Result:** Sharpe -0.05 against IEF's +0.14 from 2004 to 2026, with a drawdown of 13% against 25%; rejected.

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

## The result

**Rejected**, and the thesis is refuted. Run on 2004-04-02 to 2026-12-09, 5,708 daily periods, from the first quarter with a year of `T10YIE`. It is one trial.

| Metric | This unit, net | `IEF` bought and held |
| --- | --- | --- |
| Return a year | +1.5% | +2.6% |
| Volatility | 4.8% | 6.7% |
| Sharpe ratio | −0.05 | +0.14 |
| Maximum drawdown | −12.8% | −24.5% |

- It held `IEF` 50% of the time. Costs took 8% of its Sharpe ratio before costs.
- The deflated Sharpe ratio is 0.415, against the level of 0.95, over 1 trial. StepM does not reject a zero alpha. Its mean excess over `IEF` after costs and tax is negative.
- In the quarters that it held `IEF`, its return was about the same as `IEF`'s. The exposure null puts it at the 14th percentile (p = 0.87). So the signal chose quarters no better than a random choice of the same share of time.

**Did the thesis hold?** No. The drawdown is about half of `IEF`'s, as expected, but the Sharpe ratio is lower than `IEF`'s and below zero, so the thesis is refuted.

- It held bills for most of 2021 and 2022, as expected: +0.1% in 2022 against `IEF`'s −15.4%. That is the source of the smaller drawdown.
- But it missed the large gains of `IEF` in the years of quantitative easing. Breakevens rose from their low of late 2008 through 2010 and 2011, while nominal yields kept falling, so it held bills in most of 2010 (+0.1% against +8.8%) and half of 2011 (−0.1% against +15.2%). It also held bills in most of 2020's rally (+0.7% against +9.8%), because breakevens recovered fast after March 2020.
- A fall in breakevens over a year often marks a shock that has already passed, such as late 2008 and early 2020. The quarter after it, real yields can rise while breakevens recover, so nominal bonds gain little.

**After the source.** Before the sample end of Brooks (2017), 2016-12-31, the check gives a Sharpe ratio of +0.49 against `IEF`'s +0.63. After it, +0.10 against +0.13, with a mean excess of −0.002% a period. (The check measures the Sharpe ratio in its own way, so its figures are not the same as those in the table.) The rule lost to `IEF` on both sides of the date.

## What it did without

- **A market measure, not Brooks's.** Brooks reads the one-year change in realised inflation. The rule reads the breakeven rate, which mixes expected inflation with an inflation-risk premium and the liquidity premium of TIPS. In 2008 that liquidity premium made breakevens fall far more than expected inflation.
- **One theme of four.** Brooks combines growth, inflation, the currency and the stock market, and trades ten countries long and short. This rule uses one theme in one country, long or bills.
- **A short sample.** `T10YIE` starts in 2003, so the test has about 91 quarters and few turns in inflation. A longer model-based series of expected inflation is recorded under `wanted`.

## Literature issues opened

None. Brooks (2017) is already #1541.
