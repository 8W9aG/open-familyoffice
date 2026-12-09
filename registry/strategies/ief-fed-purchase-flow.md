# Intermediate Treasuries while the Federal Reserve buys them

## The claim

Intermediate Treasuries earn more than bills in the weeks when the Federal Reserve is buying Treasuries fast. So hold IEF, the iShares 7-10 year Treasury ETF, at the start of each week when the Federal Reserve's holdings of Treasury securities (FRED's TREAST, the Wednesday level of the H.4.1 release, as known then) grew by more than 1% over the last 4 weekly values. Otherwise hold three-month bills. The rule earns more per unit of risk than IEF bought and held, after costs.

## What failed, and what this revision changes

`tlt-fed-purchase-flow` held TLT, a 20+ year fund, on the same signal, and was rejected: Sharpe -0.03 against TLT's +0.12, with a mean excess over TLT below 0 before and after the source's date. Its write-up gives two reasons. The flow effect of a few basis points a day is small beside the weekly moves of a 20-year bond. And the purchases were not weighted to the long end, so TLT is the wrong point on the curve.

D'Amico and King's effect is local: a purchase lowers yields most in the sector bought and in the sectors near it. This revision keeps the signal and its parameters as they were, and changes only the fund held, to the 7-10 year sector. A 7-10 year bond has about a third of the duration of a 20+ year bond, so a flow effect of the same size in basis points is a larger part of its weekly move. The parameters are not changed, so the only difference from the earlier trial is the sector. It is the second trial in the family `tlt-fed-purchase-flow`.

## The mechanism

When the Federal Reserve buys Treasuries, it takes duration out of the market, and the investors who hold the remaining bonds must be paid less term premium. D'Amico and King find a flow effect: on the day of each purchase operation in the 2009 programme, yields in the sector purchased fell by a few basis points, on top of the stock effect at the announcement. The effect was largest where the purchases were largest. The ones who lose are the sellers to the Federal Reserve and investors who stay short duration while it buys.

## The sources

- D'Amico and King (2013), "Flow and stock effects of large-scale treasury purchases: Evidence on the importance of local supply", Journal of Financial Economics 108(2), 425-448. First the Federal Reserve's FEDS working paper 2010-52, September 2010. Its data run from March 25 through October 30, 2009, so the sample end is 2009-10-30, and the publication is given as the working paper's year, 2010. The backtest is split at the sample end. Its literature issue is #1767.

## The exact rule

- Ticker traded: IEF.
- Series read: FRED's TREAST, as known at each bar from its ALFRED vintages.
- Horizon: weekly, on IEF's daily bars.
- Signal: hold while `return(series(fred.TREAST), weeks) > $growth`, with `weeks: 4` and `growth: 0.01`, the values of `tlt-fed-purchase-flow`, not searched.
- Sizing: the whole book long IEF while the signal holds, else bills.
- Benchmark: IEF bought and held.
- Family: `tlt-fed-purchase-flow`.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above IEF's, because the rule holds IEF while the purchases run and is out in 2022-2023, when the holdings fell and rates rose fast.

Refuted if the net Sharpe ratio over IEF's span is at or below IEF's, or the deflated Sharpe ratio, with two trials in the family, is below the harness's level, or the mean excess over IEF after 2009-10-30 isn't above 0. The known risk stays: yields rose in much of QE2 and QE3 while the holdings grew, and the sector change may only make a small loss smaller.
