# Mortgage REITs while the Federal Reserve buys mortgage bonds

Draw `draw-1230035958`: an explore draw for a weekly strategy in the real estate market. This thesis was written before any test. No strategy read the Federal Reserve's holdings of mortgage bonds before this one.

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
