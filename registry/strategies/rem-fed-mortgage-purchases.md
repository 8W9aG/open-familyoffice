# Mortgage REITs while the Federal Reserve buys mortgage bonds

Draw `draw-1230035958`: an explore draw for a weekly strategy in the real estate market. This thesis was written before any test. No strategy read the Federal Reserve's holdings of mortgage bonds before this one.

## In brief

- **Claim:** A mortgage REIT owns the bonds that the Federal Reserve buys, so it pays best while those holdings grow.
- **Rule:** Each week, hold `REM` when the Fed's mortgage bond holdings grew by more than about 1% over 13 weeks, else bills.
- **Result:** Sharpe +0.49 against `REM`'s +0.14 from 2009 to 2026, with a drawdown of 27% against 69%; candidate.

## The claim

A mortgage REIT owns the bonds that the Federal Reserve buys in a mortgage purchase programme. So `REM`, the iShares Mortgage Real Estate ETF, pays best in the weeks when those holdings grow. Hold `REM` while they grow by more than 1% over 13 weeks, and three-month Treasury bills otherwise. The rule earns more per unit of risk than `REM` bought and held.

## The mechanism

- **The bonds rise.** The Federal Reserve buys agency mortgage bonds at any price that the market sets. Its purchases take supply away, so the yield of a mortgage bond falls against a Treasury's. A mortgage REIT holds these bonds with borrowed money, so a small gain on the bonds is a large one on its shares.
- **The lenders stay calm.** A mortgage REIT fails when mortgage prices swing and its lenders ask for more margin. A buyer who comes every day makes such a swing less likely.
- **Who loses.** The Federal Reserve doesn't trade for profit. It pays more than a private buyer would, and the holders of the bonds gain. When it stops, private buyers must take the supply, and they ask for a wider spread.

**The reasons for doubt.**

- **The news comes first.** A programme is announced weeks before its bonds settle. The price can move on that day, before the holdings grow.
- **The income falls.** Purchases also lower the yield on each new bond that a REIT buys, and more homeowners refinance. So the gain on the bonds is paid for with later income.
- **Few programmes.** The holdings grew fast in three spans: from 2009, from 2012 and from 2020. That is few independent bets.

## The sources

- **Main source:** D'Amico and King (2013), "Flow and stock effects of large-scale Treasury purchases", *Journal of Financial Economics* 108(2). First the FEDS working paper 2010-52. Its data run from 25 March to 30 October 2009, so the sample end is 2009-10-30, and the publication is the working paper's year, 2010. These dates come from [`ief-fed-purchase-flow`](ief-fed-purchase-flow.md). The paper finds that a purchase lowers yields most in the sector bought. It studies Treasuries. The step to mortgage bonds and to mortgage REITs is this thesis's own.
- Gârleanu and Pedersen (2011) ([page](../../docs/literature/margin-based-asset-pricing.md)): an asset that needs margin loses the most when funding is short.

**Related units.** [`tlt-fed-purchase-flow`](tlt-fed-purchase-flow.md) and [`ief-fed-purchase-flow`](ief-fed-purchase-flow.md) held Treasuries while the Federal Reserve's Treasury holdings grew. Both were rejected: the weeks of purchases were not better weeks. This unit reads another series and holds the shares of another sector. It isn't a revision, but the idea is close, so those two failures count against it. [`rem-curve-carry-vol-target`](rem-curve-carry-vol-target.md) held `REM` while the yield curve sloped up, and was rejected.

**Hindsight.** I knew before the test that mortgage REITs crashed in 2008, in March 2020 and in 2022, and I knew the approximate dates of the programmes. I also read the result of `rem-curve-carry-vol-target`, which gives some of `REM`'s returns. So this isn't a blind test. I have not computed any return of this rule.

## What the dependency graph says

`REM` has no research report. The report on [`VNQ`](../../docs/tickers/VNQ.md) says that the latest graph has no usable edge for it. The draw suggests no edge. The rule uses none, so it names no `edges`.

## The exact rule

- **Ticker:** `REM`. **Benchmark:** `REM` bought and held. **Horizon:** weekly, on daily bars.
- **Series:** FRED's `WSHOMCB`, the mortgage-backed securities that the Federal Reserve holds outright, at the Wednesday level of the H.4.1 release. The rule reads each value as it was known then. It joins the registry with this unit.
- **Signal:** hold `REM` when the holdings of `weeks: 13` weekly values ago are less than `kept: 0.99` of the holdings now. That is a growth of more than about 1% in a quarter. The rule is written this way, not as a growth rate, because the holdings were 0 before January 2009, and a growth from 0 has no value.
- **Size:** the whole book in `REM` while the signal holds, else bills.

A mortgage bond settles once a month, and up to three months after the trade, so a quarter smooths the steps. The 1% is that of the two Treasury units. It leaves out the weeks in which the Federal Reserve only replaces bonds that were repaid. No other value is tried.

## The result expected, and what refutes it

Expected: `REM` held about 30% to 40% of the time, a Sharpe ratio of +0.2 to +0.5 against about 0 to +0.2 for `REM`, and a drawdown under 50%.

The thesis is refuted if one of these is true:

- The net Sharpe ratio is at or below `REM`'s over the same span.
- `REM`'s mean return over bills in the weeks held is not above its mean in the other weeks.
- The mean excess over `REM` after 2009-10-30 is not above 0.
- The deflated Sharpe ratio is below the harness's level, or StepM does not reject zero alpha.

## The result

The harness ran the rule once, on 2009-01-21 to 2026-12-28, 4,512 daily periods, as the first trial of its family. The run starts when the holdings first rise above 0. The figures are net of costs and before UK tax. Dividends are net of the tax withheld at source. The verdict is **candidate**.

| Metric | Rule, net | `REM` bought and held |
| --- | --- | --- |
| A year | +7.6% | +1.9% |
| Volatility | 14.9% | 24.7% |
| Sharpe ratio | +0.49 | +0.14 |
| Max drawdown | -26.5% | -69.0% |

- **Passed:** the deflated Sharpe ratio is 0.981 over 1 trial, against the level of 0.95. StepM rejects zero alpha. The rule held `REM` 36% of the time. Against `REM` at the same exposure on random dates, it is at the 99th percentile.
- **Failed:** the excess after costs and UK tax. The one-sided p-value is 0.14, and the level is 0.10. This is why the unit isn't a paper trade.
- **After the source:** from 2009-10-30, the Sharpe ratio is +0.59 against +0.17 for `REM`. Before it, the rule held `REM` on every day, so the two are equal.
- **Alpha:** +3.2% a year on the five Fama-French factors and momentum, with a standard error of 2.8%. So it isn't clear of zero by two standard errors.
- **Costs:** 12.2% of capital in all, or 5% of the Sharpe ratio before costs. The harness estimates `REM`'s spread from daily ranges.

A separate replay of the rule from the raw prices gave the same nine spans. It read each value two days after its Wednesday.

## Whether the thesis held

**None of the four conditions refutes it.** The Sharpe ratio is above `REM`'s. `REM` earned +20.1% a year over bills (error 9.8%) in the weeks held, and -5.9% (error 7.3%) in the others. The excess after the source is above 0. The deflated Sharpe ratio and StepM pass.

**But the mechanism isn't shown, for two reasons.** These figures come from the record's daily series, after the test. They are a diagnosis, not a new rule.

### One entry made most of the gain

| Return over bills, a year | Rule | Sharpe | `REM` | Sharpe |
| --- | --- | --- | --- | --- |
| All days | +7.0% ± 3.5% | +0.47 | +3.5% ± 5.8% | +0.14 |
| Without 2020 | +2.7% ± 2.9% | +0.22 | +3.9% ± 4.7% | +0.20 |
| Without 2009 | +6.0% ± 3.2% | +0.46 | +2.4% ± 5.9% | +0.10 |

The error is one standard error. These Sharpe ratios are over bills.

The rule was in bills through the crash of March 2020, when `REM` fell by more than half. It bought in the week of 6 April, and `REM` then returned 107% by January 2021. In that calendar year the rule made 105.5%, and `REM` lost 21.9%. Without 2020, the rule and `REM` have about the same Sharpe ratio, and the rule's return isn't clear of zero.

The timing owes something to luck. The Federal Reserve announced its new purchases in the middle of March. The holdings passed the 1% line about three weeks later, and one likely reason is that mortgage bonds settle late. That delay kept the rule out of the worst days. A rule that read the announcement could have bought before some of them. I did not test one.

The deflated Sharpe ratio doesn't see this. It treats the 1,638 days held as many bets, but there were three programmes.

### The gain isn't special to mortgages

If the purchases worked through mortgage bonds, `REM` would gain in those weeks and other assets would gain less. They didn't.

| Return over bills, a year | Weeks held | Other weeks |
| --- | --- | --- |
| `REM`, mortgage REITs | +20.1% ± 9.8% | -5.9% ± 7.3% |
| `VNQ`, property owners | +26.5% ± 11.9% | +4.3% ± 6.1% |
| `SPY`, the S&P 500 | +20.8% ± 6.9% | +10.5% ± 5.3% |
| `MBB`, agency mortgage bonds | +1.3% ± 1.2% | +0.3% ± 1.5% |
| `IEF`, 7-10 year Treasuries | -0.2% ± 2.6% | +1.2% ± 2.0% |

These are before costs, with dividends before any tax. Property owners gained more than mortgage REITs, and so did stocks for each unit of risk. The mortgage bonds themselves gained only a little, and not by more than two standard errors. The simplest reading is that the Federal Reserve starts to buy mortgage bonds near the bottom of a crisis, and that risky assets recover then. The rule buys that recovery.

### Year by year

The rule lost 4.7% in 2013 and 9.8% in 2022, holding `REM` for all of 2013 and to the end of May 2022. In both years the market expected the purchases to end while the holdings still grew. That is general knowledge, not a test. It missed most of the gains of 2010, 2012, 2016, 2019 and 2023, while it was in bills. It also missed most of the fall of 2022, and the fall of 22.4% in 2026.

## What it had to do without

- **The dates of the purchases.** The holdings count a bond when it settles. The New York Fed publishes each purchase on the day, and `wanted` records it.
- **First releases before July 2011.** ALFRED has no earlier copy of the series, so the harness estimates when each earlier value was public. The estimate matters only for the first programme.
- **A quoted spread for `REM`.** The harness estimates it.
- **More programmes.** The next one will be the first real test. The holdings have fallen since 2022, so the rule is in bills now.

## Literature issues

None was opened. D'Amico and King (2013) has an open issue, [#1767](https://github.com/8W9aG/open-familyoffice/issues/1767). This was an unattended run with no web search.
