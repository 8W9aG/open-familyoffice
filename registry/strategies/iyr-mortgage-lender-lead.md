# US property shares while the mortgage lenders' shares hold up

Draw `draw-1228024223`: an explore draw for a monthly strategy in real estate. This thesis was written before any test. No strategy held `IYR` alone before this one, and none read `REM` as a signal.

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
