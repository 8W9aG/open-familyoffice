# US property shares while banks lend, Treasuries while banks tighten

Draw `draw-1229183226`: an explore draw for a quarterly strategy in real estate. This thesis was written before any test. No strategy in real estate read the Fed's survey of bank lending standards before this one.

## The claim

Property companies live on credit, so they do badly when banks cut it. At the start of each quarter, hold US property shares (`IYR`), unless the Fed's last survey shows that banks tighten their loan standards on net, and by at least as much as in the survey before. Then hold 7-10 year Treasuries (`IEF`). The rule earns a higher Sharpe ratio than `IYR` held and than the two funds in equal shares, with a much smaller drawdown than `IYR`.

## The mechanism

A property company replaces the loans that fall due every year, and the buyers of its buildings borrow too. When banks tighten, some loans are not renewed, and buyers can pay less. The survey asks the banks directly, each quarter, and it leads business loans and output (Lown and Morgan, 2006). A falling share of banks that tighten marks the time when credit stops getting worse at a faster rate, so the rule goes back to `IYR` then, and does not wait for the survey to reach zero.

The refuge is Treasuries and not bills, because of what [Pierzak (2025)](../../docs/literature/reits-rising-falling-rates.md) reports. REITs did worst, at -20.0% on average over four quarters, in the periods when Treasury yields fell and output shrank. If tightening banks mark that state, then Treasuries gain in it. Rising yields alone are no reason to leave: REITs had positive returns in 78% of the periods with rising yields.

The ones who lose are holders of property shares who look at rents and dividends, and see the loss of credit only when a refinancing fails.

**The reasons for doubt.**

- The survey is public, and share prices react in days. The rule acts up to two months after a survey.
- The survey's question is about business loans, not loans on buildings.
- Banks also tighten because the central bank raises rates, as in 2022. Then Treasuries fall with property, and the refuge fails.
- The rule sees no crash that starts outside the banks. It should hold `IYR` through February and March 2020.
- Every earlier exit rule on US REITs in this repository was rejected, on credit spreads (`vnq-baa-stress-exit`), on the lenders' shares (`iyr-mortgage-lender-lead`) and on yields.

## The sources

- Lown and Morgan (2006), "The credit cycle and the business cycle: new findings using the loan officer opinion survey", *Journal of Money, Credit and Banking* 38(6). The project knows only its abstract, through the [`DRTSCILM` report](../../docs/tickers/DRTSCILM.md). The abstract gives no sample end. Issue #1628 covers it.
- [Pierzak (2025)](../../docs/literature/reits-rising-falling-rates.md): the post of a trade body, published on 2025-02-21, with data to the end of 2024. Its windows overlap, and it compares the same periods, so it supports no forecast.
- **The form of the rule carries hindsight.** The condition is that of [`vwehx-lending-standards-level-or-easing`](vwehx-lending-standards-level-or-easing.md), with the same parameters. That unit joined two rules on high-yield bonds after their results to 2026 were read. The `DRTSCILM` report also read the full history of the survey, to 2026-10-01. So the spec sets `source` to that report, with `sample_end: 2026-10-01`, and the harness's check after the source can say almost nothing.

At least eight strategies here read this survey already, on bonds, coins, commodities, currencies, options and event markets. The harness counts this one as the first trial of a new family, so its deflated Sharpe ratio does not count that search. I also know the broad history of 2008, 2020 and 2022.

## What the dependency graph says

`IYR` and `IEF` have no research report. Section 4 of the report on `DRTSCILM` says that the latest build has no usable edge for it. The draw suggests no edge. The rule uses none, so it names no `edges`.

## The exact rule

- **Tickers:** `IYR` (iShares U.S. Real Estate ETF) and `IEF` (iShares 7-10 Year Treasury Bond ETF).
- **Horizon:** quarterly, on daily bars.
- **Signal series:** FRED `DRTSCILM`, the net percentage of banks that tightened standards on business loans to large and middle-market firms, read as it was public then. Releases before 2010 are estimated.
- **Condition:** banks squeeze when the value is above 0 and at or above the value of the survey before. Hold `IEF` in a squeeze, and `IYR` otherwise.
- **Sizing:** the whole book in one fund, long only.
- **Benchmark:** the two funds in equal shares, bought and held, and `1/N`. `IYR` held alone is my own comparison.

Both parameters, a line of 0 and one survey back, come from the earlier unit. No other value is tried.

## The result expected, and what refutes it

Expected: in `IYR` for about three quarters of the time, in `IEF` for most of 2008 and for late 2022 to mid 2023, and a drawdown near 40%, from early 2020.

The thesis is refuted if one of these is true:

- The net Sharpe ratio is at or below that of the harness's benchmark, or of `IYR` held.
- The deflated Sharpe ratio is below the harness's level, or StepM does not reject zero alpha.
- `IYR` earns no more over bills in the quarters that the rule holds it than in the quarters of a squeeze.
- `IEF` does not beat `IYR` in the quarters of a squeeze.
