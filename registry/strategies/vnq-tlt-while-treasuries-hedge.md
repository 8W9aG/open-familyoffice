# Half VNQ, and half TLT only while it hedges VNQ

Draw `draw-1228184130`: a revise draw for a monthly real estate strategy. It revises [`vnq-tlt-property-duration-equal-risk`](vnq-tlt-property-duration-equal-risk.md), as the third trial in the family of [`vnq-tlt-property-duration-barbell`](vnq-tlt-property-duration-barbell.md). This thesis is committed before any test.

## In brief

- **Claim:** Long Treasuries are worth holding beside property only while the two move apart.
- **Rule:** Each month, hold half `VNQ`, and half `TLT` while their three-month correlation is below zero, else bills in its place.
- **Result:** Sharpe +0.35 against `1/N`'s +0.34 from 2005 to 2026, with a drawdown of 37.9% against 37.6%; rejected.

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

## The result

The harness ran the rule from 2005-01-04 to 2026-12-24, on 5,529 days (`backtests/vnq-tlt-while-treasuries-hedge.json`). The verdict is **rejected**, and the thesis is **refuted** by its drawdown.

The returns, Sharpe ratios and drawdowns are net of costs and before UK tax. Dividends are net of the tax withheld at source. The first three rows are the harness's record. The others are fixed books in the harness's simulator, on the same days and with the same costs, reset each month.

| Book | A year | Volatility | Sharpe ratio | Max drawdown |
| --- | ---: | ---: | ---: | ---: |
| This rule | +5.18% | 13.5% | +0.346 | 38.4% |
| `1/N` | +5.12% | not recorded | +0.315 | 37.9% |
| Half `VNQ`, half `TLT`, reset monthly (the benchmark) | +5.31% | 14.7% | +0.333 | 37.8% |
| Half `VNQ`, half bills | +4.83% | 13.9% | +0.328 | 43.1% |
| `VNQ` | +6.34% | 28.2% | +0.345 | 73.5% |

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above that of `1/N` | Yes, +0.346 against +0.315 |
| Smaller drawdown than `1/N` | **No**, 38.4% against 37.9% |
| Sharpe ratio above half `VNQ` and half bills | Yes, +0.346 against +0.328 |
| On the days with `TLT` in bills, Sharpe ratio above half `VNQ` and half `TLT` | Yes, +0.257 against +0.232 |

- **Checks:** the deflated Sharpe ratio is 0.896 against the level of 0.95, over the family's three trials. StepM does not reject an alpha of zero. After costs and UK tax, the monthly Sharpe ratio is 0.002 below the benchmark's.
- **Factors:** the alpha on the five Fama–French factors and momentum is +0.11% ± 2.12% a year.
- **The three tests that passed are inside the noise.** The gap in Sharpe ratio to the benchmark has a 95% interval of −0.11 to +0.13, and to half `VNQ` with bills one of −0.14 to +0.19. Both come from a circular block bootstrap with blocks of 21 days, on ratios with no adjustment for autocorrelation.

## What it shows

I made these cuts after the test. They describe the result and test nothing.

- **The signal worked as a forecast of correlation.** In the calendar months that the rule held `TLT`, the correlation of the two funds was −0.21 on average, and above zero in 28% of the months. In the months with bills it was +0.19, and above zero in 72%.
- **`TLT` earned the same in both states.** The `TLT` half added 0.60 percentage points a year over bills while it was held, and would have added 0.56 while it was not. The standard errors are 2.5 and 1.9. So the signal said nothing about return, as with `ief-stock-bond-hedge`.
- **The switch cut risk, but in the calm years.** On the days with bills, volatility was 8.4% against 11.6% for the pair. But `VNQ` was far calmer then (17% against 37%), so little of the whole book's risk was there to cut.
- **The drawdown moved back to the property crash.** The pair's largest fall was from the end of 2021 to October 2023, which the rule cut to 27.2%. The rule's own largest fall is from February 2007 to March 2009. It was in bills in part of 2007, when `TLT` helped, and it lost 36.6% in that crash against 34.5% for the pair.
- **It was late in 2022.** The rule left `TLT` in May 2022, after much of the fall. It lost 22.3% that year against 28.7% for the pair and 13.0% for half `VNQ` with bills.
- **It was in bills more than I expected.** That was on 52% of the days, in 16 spells, against the 25% to 45% that I expected. `VNQ` moves with long Treasuries more often than `SPY` does with `IEF`: it did through 2017 and 2018, and it has since August 2023.

**After the source.** To the end of 2014, the rule's Sharpe ratio was +0.69 against the benchmark's +0.73. After it, +0.29 against +0.23. This split does not subtract the bills. The gain came only after the source's date, but the mean excess there is about zero. I also knew of 2022 when I chose the rule, so this is not a clean test.

**For the family.** Three trials have now changed how much `TLT` to hold: by momentum, by volatility and by correlation. None beat the pair held in equal shares by more than noise.

## What it had to do without

- **More long spells of positive correlation.** Treasury yields from 1961 and a daily REIT index from before 2004 would add the 1980s and 1990s. The first is under `wanted` in the spec.
- **A separate test of each change.** The equal shares and the switch changed together. The table compares the switch with the equal-share pair, but no run tests the switch at equal risk. That would be another trial.

## Literature issues opened

None. Each source has a review in `docs/literature/`. No new source was read: this was an unattended run.

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +5.18% | +5.27% |
| Sharpe ratio, net | +0.346 | +0.353 |
| Maximum drawdown | -38.4% | -37.9% |
| Costs, of capital | 3.9% | 1.0% |
| Deflated Sharpe ratio | 0.896 | 0.915 |

The verdict does not change.
