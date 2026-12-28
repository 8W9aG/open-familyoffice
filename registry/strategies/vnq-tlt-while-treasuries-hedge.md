# Half VNQ, and half TLT only while it hedges VNQ

Draw `draw-1228184130`: a revise draw for a monthly real estate strategy. It revises [`vnq-tlt-property-duration-equal-risk`](vnq-tlt-property-duration-equal-risk.md), as the third trial in the family of [`vnq-tlt-property-duration-barbell`](vnq-tlt-property-duration-barbell.md). This thesis is committed before any test.

## The claim

Long Treasuries are worth holding beside property only while the two move apart. So hold half in `VNQ` at all times. Hold the other half in `TLT` while the correlation of the two funds over the last three months is below zero, and in bills otherwise. This earns a higher net Sharpe ratio than half `VNQ` and half `TLT` held all the time, with a smaller drawdown.

## What failed in the revised unit

The revised unit held both funds at all times, each weighted by the inverse of its volatility. Its Sharpe ratio was +0.31 against +0.36 for `1/N`, and its drawdown was no smaller. Its write-up gives two causes, and this unit changes one thing for each:

| What failed | What changes |
| --- | --- |
| Equal risk held more of `TLT` than equal shares do, and lost more when yields rose | Equal shares: half the book for each fund |
| The rule had no defence when both funds fell together, as in 2022 | The `TLT` half goes to bills while the two funds move together |

## The mechanism

- **What moves both funds.** When news about growth leads, a recession hurts property and lowers yields, so `TLT` pays for part of the loss in `VNQ`. When news about inflation or the real rate leads, a rise in yields hurts both funds. Then `TLT` adds to the risk that it should offset.
- **The sign lasts.** Campbell, Sunderam and Viceira (2017) find that the covariance of Treasuries with stocks changes sign, and that their state variable for it has a half-life of about five quarters. So the last three months should say something about the next month.
- **Who loses.** Holders with a fixed mix, who keep long bonds for a hedge that has stopped.

Against it:

- **The same paper points the other way on return.** In its model, a bond that moves with stocks pays a higher premium. So the rule may leave `TLT` just when it pays most. The gain must come from lower risk, not from a higher return.
- **The nearest test failed.** `ief-stock-bond-hedge` held `IEF` only while it moved against `SPY`, and its return in the market matched that of `IEF`.
- **Property has a bond beta of its own.** Banati et al. (2015) find a positive one with equity factors held fixed. So the correlation can sit near zero, where its sign is noise.
- **The signal is late.** It needs weeks of falling together before it turns.

## The sources

- **Campbell, Sunderam and Viceira (2017)**, "Inflation Bets or Deflation Hedges? The Changing Risks of Nominal Bonds", reviewed in [`docs/literature/campbell-sunderam-viceira-bonds.md`](../../docs/literature/campbell-sunderam-viceira-bonds.md). This is the main source. Its sample ends in 2014Q4, and it was published on 2017-09-05. It studies the whole stock market and not property, and it tests no trading rule.
- **Banati, van Hofwegen, Wander and Tremblay (2015)**, reviewed in [`docs/literature/reit-interest-rate-risk.md`](../../docs/literature/reit-interest-rate-risk.md).
- **Pierzak (2025)**, reviewed in [`docs/literature/reits-rising-falling-rates.md`](../../docs/literature/reits-rising-falling-rates.md). The worst REIT losses came in recessions with falling yields.

**Hindsight.** I chose this change after I read the revised unit's record on the same days. I know that `TLT` and `VNQ` both fell in 2022. I also know from `stock-hedge-bonds-or-sold-puts` that a three-month window on `SPY` and `IEF` turned in 2021 and again in July 2022, and that leaving bonds helped there. The report on [`TLT`](../../docs/tickers/TLT.md) (`data_through: 2026-12-16`) lists a like idea for `SPY` and `TLT`, with a window of 252 days. So the days after the source's date are not truly out of sample, and a good result is weak evidence. I have not computed the correlation of `VNQ` and `TLT` by month, nor any return of this rule.

## What the dependency graph says

The reports on [`VNQ`](../../docs/tickers/VNQ.md) and [`TLT`](../../docs/tickers/TLT.md) (section 4 of each) find no usable edge into either fund. The rule uses none, so the spec sets no `edges`.

## The exact rule

- **Each month, on daily bars:** hold 50% `VNQ`. Hold 50% `TLT` if the correlation of the two funds' daily price changes over the last 63 trading days is below zero. Otherwise hold that half in bills.
- **How the grammar says it:** there is no correlation operator. So the rule compares the volatility of `VNQ` ÷ `TLT` with that of `VNQ` × `TLT`. The first is larger when the correlation is below zero. A fund whose price over that of `VNQ` never changes is `VNQ` itself, and it is always held.
- **Benchmark:** the harness's default, which is the two funds bought and held, and `1/N` of them.
- **Parameters, fixed before the test:** `window: 63`, the three months of the source's Figure 1. `half: 0.5` is the cap on each fund. `zero` and `one` only serve the grammar. This draw will try no other value.

## The result expected, and what refutes it

**Expected:** the `TLT` half is in bills in 25% to 45% of the months. The net Sharpe ratio is 0.02 to 0.10 above that of `1/N`, and the drawdown is under 35%. A pass is unlikely: a gap that small is hard to tell from luck in 22 years.

The comparisons use the same days and costs. The thesis is refuted if any of these is true:

- The net Sharpe ratio is at or below that of `1/N`.
- The maximum drawdown is not smaller than that of `1/N`.
- The net Sharpe ratio is at or below that of 50% `VNQ` and 50% bills held all the time. Then `TLT` was not worth holding even while it hedged.
- On the days with the `TLT` half in bills, 50% `VNQ` and 50% `TLT` has a Sharpe ratio at or above that of the rule. Then the switch itself did not help.
