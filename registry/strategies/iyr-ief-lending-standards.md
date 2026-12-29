# US property shares while banks lend, Treasuries while banks tighten

Draw `draw-1229183226`: an explore draw for a quarterly strategy in real estate. This thesis was written before any test. No strategy in real estate read the Fed's survey of bank lending standards before this one.

## In brief

- **Claim:** Property companies live on credit, so US property shares pay best unless banks tighten their loan standards more and more, and Treasuries pay then.
- **Rule:** Each quarter, hold `IEF` while the Fed survey's net tightening is above zero and has not fallen, else `IYR`.
- **Result:** Sharpe +0.74 against the benchmark's +0.41 from 2002 to 2026, with a drawdown of 35% against 40%; paper trade.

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

## The result

The harness says **paper trade**. It ran on 2002-10-02 to 2026-12-28, 6,098 daily periods, as the first trial of its family. The figures are net of costs and before UK tax. Dividends are net of the tax withheld at source.

| Metric | Strategy, net | The two funds, held | 1/N |
| --- | --- | --- | --- |
| A year | +13.4% | +5.8% | +5.5% |
| Volatility | 17.9% | 12.5% | not recorded |
| Sharpe ratio | +0.74 | +0.41 | +0.38 |
| Max drawdown | -34.9% | -39.6% | -40.8% |

Every deciding check passed:

- **Deflated Sharpe ratio:** above 0.999 over 1 trial, against the level of 0.95.
- **StepM:** it rejects zero alpha at a family-wise error of 10%. The alpha over the five Fama-French factors and momentum is +7.5% a year, with a standard error of 3.1%.
- **Excess after costs and tax:** its monthly Sharpe ratio over bills is 0.076 above the benchmark's. The one-sided p-value is 0.094, and the level is 0.10. So this check passed narrowly.
- **Maximum drawdown:** 34.9%, under the cap of 50%.

**The label is stronger than the evidence.** Without two episodes, the rule's Sharpe ratio is no higher than the benchmark's, as the next sections show.

The figures from here on are my own, from a scratch script on the record's daily series and the store's prices. They subtract the bill return, and they are not harness checks. The script also replayed the rule from the stored surveys and prices. The replay agrees with the record on every day but 8, to within 0.4 points. Those 8 are days after a change of fund, when the costs are paid.

### What the funds earned in each state

Each of the 97 quarters is in one state, by the survey known at its start. The figures are the return over bills in that quarter, with dividends and before costs. The error is one standard error.

| State | Quarters | `IYR` | `IEF` | `IEF` less `IYR` |
| --- | --- | --- | --- | --- |
| no squeeze (holds `IYR`) | 73 | +3.8% ± 1.1% | -0.1% ± 0.4% | -3.9% ± 1.1% |
| squeeze (holds `IEF`) | 24 | -2.9% ± 2.9% | +1.9% ± 0.9% | +4.7% ± 3.1% |

`IYR` earned 6.7 points a quarter more outside a squeeze, with an error of 3.1 points. In a squeeze, `IEF` beat `IYR` by about 1.5 standard errors, so chance could explain that part.

### Where the gain came from

- **2007 to 2009.** The rule held `IEF` from October 2007 to the end of March 2009. `IYR` lost 39% in the last quarter of 2008 and 29% in the first of 2009. The survey fell from its peak in time for the rule to hold `IYR` from April 2009. The rule made 82% in 2009, against 13% for the benchmark.
- **The first quarter of 2020.** `IYR` lost 29% and `IEF` made 10%. **This was luck.** The rule was in `IEF` because the survey of October 2019 went from -2.8 to +5.4, which is the answer of a few banks. No bank knew of the pandemic then. I had expected the rule to hold `IYR` through that crash.

The next table leaves those spans out. It gives the Sharpe ratio over bills:

| Span | The rule | The benchmark | `IYR` held |
| --- | --- | --- | --- |
| All | +0.69 | +0.38 | +0.36 |
| Without the first quarter of 2020 | +0.68 | +0.42 | +0.42 |
| Without July 2007 to December 2009 | +0.61 | +0.52 | +0.56 |
| Without both | +0.59 | +0.59 | +0.68 |
| From 2010 | +0.51 | +0.42 | +0.43 |
| From 2010, without the first quarter of 2020 | +0.48 | +0.50 | +0.57 |

With both spans left out, the rule has no edge over the benchmark, and it is worse than `IYR` held. The high-yield rules on this survey ended the same way: their edge came from the crises.

### Where it failed

- **2022.** The rule held `IYR` for the first three quarters, because banks still eased on net until the survey of July 2022. It lost 28%, more than `IYR` itself. Its largest drawdown ran from 31 December 2021 to 18 April 2024.
- **Late exits and missed rebounds.** In a squeeze it missed quarters in which `IYR` made 11% (2003), 21% (the end of 2023) and 17% (2024).
- **The costs were 142% of the starting capital,** summed over 24 years in which the capital grew to 21 times its start. No quoted spread is registered for either fund, so the harness estimates one, and probably too high.

### After the source

The split is at 2026-10-01. After it are 60 days: the ratio is +3.25 against +3.66 for the benchmark. That is one decision, and it says almost nothing, as the thesis said.

### Whether the thesis held

**The thesis held**, by all four of its conditions:

- The Sharpe ratio is above the benchmark's and above that of `IYR` held.
- The deflated Sharpe ratio passes, and StepM rejects zero alpha.
- `IYR` earned more in the quarters that the rule held it.
- `IEF` beat `IYR` in a squeeze, but by less than two standard errors.

Two cautions limit it:

- **The search.** At least eight earlier strategies read this survey, and the form of this rule was chosen after their results. The harness counts one trial. The deflated Sharpe ratio would survive a count of nine, but it tests against a Sharpe ratio of zero. The check against the benchmark, at p = 0.094, would not survive it.
- **Two episodes carry it,** and one of them was luck.

The expectations were half right. The rule was in `IYR` for 75% of the time, and in `IEF` in all of 2008 and from October 2022 to the end of 2023. The drawdown is 35%, near the 40% expected, but it came from 2022, not from 2020.

It stays `prelive`. A person decides on a `paper trade` label, and that person should read the table without the two episodes first.

## What it had to do without

- **Standards on loans for buildings.** The survey asks about these too, but only the series on business loans is registered. It is first under `wanted`.
- **The survey's release dates before 2010.** Each earlier release is an estimate. The whole crisis of 2007 to 2009 rests on these.
- **More credit cycles.** `IEF` starts in 2002, so the sample has about three episodes of heavy tightening.
- **An out-of-sample span.** The form of the rule was read from data to 2026.

## Literature issues

None was opened. #1628 covers Lown and Morgan (2006), and #2388 covers Chava, Gallmeyer and Park (2015), on lending standards and stock returns. Pierzak (2025) has a page. This was an unattended run with no web search.
