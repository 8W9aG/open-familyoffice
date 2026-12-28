# US property shares while the mortgage lenders' shares hold up

Draw `draw-1228024223`: an explore draw for a monthly strategy in real estate. This thesis was written before any test. No strategy held `IYR` alone before this one, and none read `REM` as a signal.

## In brief

- **Claim:** Trouble in property credit reaches the lenders' shares first, so US property companies pay best while their lenders hold up.
- **Rule:** Each month, hold `IYR` while the price of the lenders' fund `REM` fell by less than 5% over 126 days, else bills.
- **Result:** Sharpe +0.36 against `IYR`'s +0.32 from 2007 to 2026, with a drawdown of 42% against 68%; rejected.

## The claim

Hold US property companies only while the shares of the lenders that fund property hold up. `REM`, the iShares Mortgage Real Estate ETF, holds mortgage REITs, which lend on homes and on commercial buildings. When `REM` has lost money over the last half-year, dividends included, hold three-month Treasury bills. The rule earns a higher Sharpe ratio than `IYR` held, with a much smaller drawdown.

## The mechanism

A property company needs loans, to buy buildings and to replace the loans that fall due. The mortgage REITs supply part of that credit, and they are highly leveraged. So trouble in property credit should reach their shares first: their own lenders ask for more margin, and they stop lending. A property company feels it later, when its next loan costs more and the buyers of its buildings can borrow less. If holders of property shares do not watch the lenders, the news reaches the property shares over months.

The ones who lose are holders of property shares who look at rents and dividends, and see the loss of credit only when a refinancing fails.

**The reasons for doubt.**

- Both funds trade all day in New York, and anyone can see both prices. The lead may be gone within a day.
- `REM` holds mostly lenders on homes with a government guarantee. They lose when rates move fast, which is not the same as a loss of credit for buildings.
- A half-year loss in `REM` may only repeat what `IYR`'s own fall already says. Then the rule is a trend rule with a worse signal.
- A monthly exit after a crash misses the rebound. `uk-reits-mortgage-easing-trend` lost most of its return that way in 2020.

## The sources

- **Main source:** [Cohen and Frazzini (2008)](../../docs/literature/economic-links-predictable-returns.md). The returns of a firm's customers predict the firm's own returns in the next month, because investors miss the link. The paper was published in August 2008. The page here gives no sample end, so I give none. It tests single firms and their customers, with a signal of one month. The step to lenders and borrowers, to funds, and to a half-year is my own.
- [Hou (2007)](../../docs/literature/industry-information-diffusion.md): news spreads slowly inside an industry, and bad news more slowly than good. So an exit signal is the right side to test.
- [Pierzak (2025)](../../docs/literature/reits-rising-falling-rates.md): REITs did worst when yields fell in a recession. That page asks for a market-priced signal of that state, in place of a yield. This rule is one.

Two studies in this repository are evidence against the link: suppliers show no significant drift after a customer's news, in the S&P 100 and in 1,000 stocks a year. Both are described on the page of the main source.

I know the broad history. Mortgage lenders fell in 2007, before most property shares, and both crashed in March 2020. So the backtest is not out of sample.

## What the dependency graph says

`IYR` and `REM` have no research report. The draw suggests no edge, and `registry/graphs/suggested-edges.json` is empty. The rule uses no graph edge, so it names no `edges`.

## The exact rule

- **Ticker:** `IYR`, the iShares U.S. Real Estate ETF. It reads `REM` and does not trade it.
- **Horizon:** monthly, on daily bars.
- **Condition:** `return(ticker(REM), 126) > -0.05`. The `ticker` input reads closes with no dividends. Mortgage REITs pay about 10% a year, from general knowledge, so a fall of 5% in half a year is about a total return of zero. The line is set from that, and not from a test.
- **Sizing:** all in `IYR` when the condition holds, else bills. Long only.
- **Benchmark:** `IYR` bought and held.

The window of 126 bars was chosen before the test. No other value is tried.

## The result expected, and what refutes it

Expected: invested about two thirds of the time, out for most of 2008 and of 2022, and a drawdown under half of the benchmark's.

The thesis is refuted if one of these is true:

- The net Sharpe ratio is at or below that of `IYR` held.
- The deflated Sharpe ratio is below the harness's level, or StepM does not reject zero alpha.
- `IYR` earns no more in the months after `REM` held up than in the months after it did not.
- Among the months after `IYR`'s own half-year return was positive, `REM`'s state makes no difference. The lenders then add nothing to `IYR`'s own trend.

## The result

The harness says **rejected**. It ran on 2007-12-04 to 2026-12-24, 4,795 daily periods, as the first trial of its family. The figures are net of costs and before UK tax. Dividends are net of the tax withheld at source.

| Metric | Strategy, net | `IYR`, held |
| --- | --- | --- |
| A year | +5.5% | +5.3% |
| Volatility | 16.0% | 28.5% |
| Sharpe ratio | +0.36 | +0.32 |
| Max drawdown | -42.3% | -67.9% |

Three deciding checks failed:

- **Deflated Sharpe ratio:** 0.944 over 1 trial, just under the level of 0.95.
- **StepM:** it does not reject zero alpha at a family-wise error of 10%. The alpha over the five Fama-French factors and momentum is +0.1% a year, with a standard error of 3.3%.
- **Excess after costs and tax:** its monthly Sharpe ratio over bills is 0.03 below the benchmark's. Before tax, the rule is ahead.

It is also no candidate for the shared pool. The harness compared it with random rules that hold `IYR` for the same share of the time. It beat 54% of them.

### What `IYR` earned after each state

A scratch script put each of 229 months in a state, by the signals at its start. The figures are `IYR`'s return over bills in that month, with dividends and before costs. The error is one standard error.

| `IYR`'s own half-year | `REM` held up | Months | Over bills, a month |
| --- | --- | --- | --- |
| any | yes (held) | 142 | +0.74% ± 0.39% |
| any | no | 87 | +0.12% ± 0.86% |
| rose | yes | 119 | +0.87% ± 0.39% |
| rose | no | 23 | -0.62% ± 0.99% |
| fell | yes | 23 | +0.05% ± 1.25% |
| fell | no | 64 | +0.38% ± 1.12% |

- **The sign is the one that the thesis expects.** `IYR` earned 0.6 points a month more after `REM` held up. The standard error of that gap is 0.9 points, so chance explains it easily.
- **`REM` may add something to `IYR`'s own trend.** After a rise in `IYR`, the gap is 1.5 points, with an error of 1.1. Only 23 months had `IYR` up and `REM` down, so this is weak evidence.
- **The two signals mostly agree:** in 183 of the 229 months.

### Where the money came from, and where it went

- **All of the gain over the benchmark came in 2008 and 2009.** The rule made 1% in 2008, when `IYR` lost 40%, and 52% in 2009, when `IYR` made 29%.
- **It avoided 2022,** when `IYR` lost 26%. It held bills in the whole year.
- **It held `IYR` through the crash of 2020.** `REM` still held up at the start of March, so the rule was fully invested in that month. Its largest drawdown, 42%, ran from 14 February to 23 March 2020. Then it sat in bills from April to September, while `IYR` made 16%. The lenders gave no early warning, because both funds fell in the same weeks. In the whole year it lost 27%, and `IYR` lost 6%.
- **It lagged in each year from 2023 to 2026.** It held `IYR` in nine separate spells, and it was in bills for part of each rise.

### The costs are probably too high

The rule traded 44 times, at a mean of 35 basis points of the position. `IYR` has no quoted spread in the registry, so the harness estimates one from daily ranges. A large fund such as `SPY` has a quoted spread of about 1 basis point, and `IYR`'s is probably far below the estimate too. With no costs at all, the Sharpe ratio over bills rises from +0.32 to +0.37 on daily returns. The deflated Sharpe ratio would then probably pass. I did not run the harness that way. The verdict would probably stay the same: the costs are about 0.8% a year, so the alpha would still be far smaller than its error.

### After the source

The backtest is split at the end of 2008, the year in which Cohen and Frazzini (2008) was published. These ratios do not subtract the bill return. Before the split, the ratio is +0.17 against -0.50 for the benchmark, over 272 days. After it, it is +0.48 against +0.55, and the mean excess over the benchmark is -0.018% a day. So the edge did not hold after the source.

### Whether the thesis held

**The thesis is refuted**, by its second condition: the deflated Sharpe ratio is below 0.95, and StepM does not reject zero alpha. The other three conditions are not met:

- The net Sharpe ratio before tax is above that of `IYR` held, by 0.04. After tax it is below.
- `IYR` earned more after `REM` held up, but by less than one standard error.
- `REM`'s state made a difference after a rise in `IYR`, but by less than two standard errors.

The expectations about the holdings were mostly right: 62% of the time in the market, and out for most of 2008 and all of 2022. The drawdown is 62% of the benchmark's, and not under half.

## What it had to do without

- **Lenders on commercial buildings alone.** `REM` holds mostly lenders on homes. Their prices also move with the shape of the yield curve.
- **`REM`'s dividends in the signal.** The `ticker` input reads closes only, so the line of -5% stands in for them. `REM` paid 8% to 15% of its price a year. The sign of its total return gives the same state in 217 of the 229 months.
- **A quoted spread for `IYR`.** This was an unattended run with no web search, so I could not read the issuer's page.
- **A long history.** `REM` starts in May 2007, so the test has one credit crisis and one crash.

## Literature issues

None was opened. Each source has a page in `docs/literature/`.
