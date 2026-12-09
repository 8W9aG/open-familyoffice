# Intermediate Treasuries while the Federal Reserve buys them

## In brief

- **Claim:** Intermediate Treasuries beat bills in the weeks when the Federal Reserve buys Treasuries fast.
- **Rule:** Each week, hold IEF when the Fed's Treasury holdings grew more than 1% over 4 weeks, else bills.
- **Result:** Sharpe -0.04 against IEF's +0.18 from 2003 to 2026, with a drawdown of 11% against 25%; rejected.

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

## The result

**Rejected.** Run on 2003-01-22 to 2026-12-08, 6,009 daily periods, from TREAST's first weekly values. Two trials in the family, with `tlt-fed-purchase-flow` rerun beside it; its verdict stays rejected.

| Metric | Strategy, net | IEF bought and held |
| --- | --- | --- |
| A year | +1.6% | +2.8% |
| Volatility | 3.4% | 6.8% |
| Sharpe ratio | -0.04 | +0.18 |
| Max drawdown | -10.7% | -24.5% |

The rule held IEF 24% of the time. Its deflated Sharpe ratio is 0.42 over two trials, below the level of 0.95, and StepM does not reject a zero alpha. Its mean excess over IEF after costs and tax is -0.0036% a period, so the thesis did not hold. In the weeks it held IEF, its mean return was about 0, against IEF's mean of about 0.01% a day over the whole span: the weeks of purchases were not better weeks for the 7-10 year sector than the others.

**After the source.** The split is at the sample end, 2009-10-30. Before it (1,708 periods), the mean excess over IEF was -0.013% a period. After it (4,301 periods), it was -0.002% a period, also below 0. So the edge did not hold after the source's date.

Against `tlt-fed-purchase-flow`, the move to the sector bought changed little. The Sharpe ratio is the same, -0.04 against -0.03, and the shorter duration only halved the drawdown. So the failure of the first trial was not the point on the curve. The weekly growth of the holdings does not time Treasury returns at either maturity. The likely reason is the one the mechanism admits: the market prices a programme's purchases when it is announced, and the flow effect of each operation is a few basis points that last a day, not a week.

## What it had to do without

- The rule still reads the total holdings, not the operations. The New York Fed's schedule of operations, with the date, sector and amount of each, would test the flow effect on the day and in the sector, as `wanted` records.
- TREAST starts in December 2002, so the test has three purchase programmes and two reductions.

## Literature issues

- D'Amico and King (2013): #1767, already open. No new source was used.
