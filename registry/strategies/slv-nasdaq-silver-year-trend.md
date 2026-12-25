# Silver while Nasdaq-100 futures and silver both rose over a year

## In brief

- **Claim:** Silver earns more for its risk while Nasdaq-100 futures and silver itself are both up over a year.
- **Rule:** Each week, hold SLV when NQ=F and SLV both have a 252-bar return above zero, else bills.
- **Result:** Sharpe +0.28 against SLV's +0.28 from 2007 to 2026, with a drawdown of 68% against 76%; rejected.

## The claim

Hold SLV (the iShares Silver Trust) only while both NQ=F (the E-mini Nasdaq-100 futures) and SLV itself rose over the last 252 daily bars. Hold bills otherwise. Over SLV's whole history, this earns a higher Sharpe ratio than SLV bought and held, with a smaller largest loss, and the edge stays after the source's sample.

This revises `slv-follows-nasdaq-futures-weekly`, which held SLV in the weeks after a week in which NQ=F rose. The harness rejected it. Two things failed there:

- **The signal was short.** It stretched a one-day edge to a week, and its weeks in silver did worse than random weeks.
- **The rule switched too often.** Its costs took 187% of its Sharpe ratio before costs.

This revision reads a year in place of a week, which answers both. The sign of a 252-bar return changes a few times a year, not every second week. The revision also asks silver to confirm, because the parent held silver through its own long fall from 2011 to 2015 whenever Nasdaq rose.

## The mechanism

Silver is half a precious metal and half an industrial input. A year's rise in Nasdaq-100 futures says that growth and risk appetite are strong, which supports the industrial half. A year's rise in silver says that its own buyers, who include slow allocators and retail holders, are still adding. Moskowitz, Ooi and Pedersen (2012, `docs/literature/time-series-momentum.md`) find that a contract's past 12-month return predicts its next month with the same sign, in each of 58 futures. They give slow reaction to news as one reason. The holder who keeps silver through a falling year, or who buys it because it fell, loses to the rule.

## The sources

- **Moskowitz, Ooi and Pedersen (2012)**, for the 12-month window and the sign. The review page gives a sample that ends in 2009 and publication in 2012. The spec sets `source` with these dates, so the backtest is split at the end of 2009. The paper reads each contract's own return. The Nasdaq condition is this family's addition, and the paper does not support it.
- `slv-follows-nasdaq-futures-weekly`, the parent. I read its result before I wrote this thesis, so this unit is the second trial of its family.
- **Hindsight.** Silver's long fall after 2011 is known history, and the parent's drawdown shows it. The own-trend condition is chosen partly for it. The split at 2009 does not remove that: the fall is after the split. A pass here is weaker evidence than the split suggests.
- This run is unattended, so no paper was searched for it.

## What the dependency graph says

The parent rested on the edge `yahoo-finance/NQ=F -> yahoo-finance/SLV`, a daily Granger edge at a lag of one day with a positive sign, in the build as of 2020-01-01. This revision agrees with that sign, but a year's return is not a one-day lead. So it does not rest on the edge, and the spec names none. No ticker report covers SLV, and `docs/tickers/NQ.md` does not name it.

## The exact rule

- Ticker: SLV. NQ=F is only read, never held. Benchmark: SLV bought and held (the default).
- Rebalance: weekly, on daily bars.
- Signal: `return(ticker(NQ), lookback) > $zero and return(price, lookback) > $zero`, with `lookback: 252` and `zero: 0`.
- When both hold, hold SLV with the whole book. Else hold bills.
- No parameter was tuned. 252 bars is the source's 12 months. Only this one rule is run.

## The result expected, and what refutes it

Expected: a Sharpe ratio above SLV's, a largest loss well under SLV's 76%, and costs far below the parent's. The rule should be in silver for less than half of the time. It enters late, so it misses the first part of each rebound, such as 2009 and 2020.

Refuted if any of these is true:

- The net Sharpe ratio is not above SLV's.
- The largest loss is not smaller than SLV's.
- After 2009, the Sharpe ratio is not above SLV's.

## The test

`uv run python scripts/backtest.py slv-nasdaq-silver-year-trend --family`, on 2026-12-25. It ran on daily bars from 2007-05-08 to 2026-12-24 (4,941 bars), with a weekly rebalance. The first year of SLV's history fills the 252-bar window. It is the second trial of its family. The same run counted the parent's trials again: the parent stays `rejected`, and its deflated Sharpe ratio is now 0.447 over 2 trials. The record is `backtests/slv-nasdaq-silver-year-trend.json`.

## The result

**Verdict: `rejected`.** These four checks decide it:

- The deflated Sharpe ratio is 0.713 over 2 trials, below the level of 0.95.
- StepM does not reject a zero alpha at a family-wise error of 10%.
- After costs and UK tax, the monthly Sharpe ratio over bills is 0.038 below SLV's, with a one-sided p of 0.81.
- The largest loss is 68.2%, over the cap of 50%.

The returns below are net of costs and before UK tax.

| | The rule | SLV bought and held |
| --- | --- | --- |
| Return a year | +5.5% | +5.5% |
| Volatility | 25.7% | 33.4% |
| Sharpe ratio | +0.281 | +0.283 |
| Max drawdown | -68.2% | -76.3% |

**What the revision fixed.** Costs took 9% of the Sharpe ratio before costs, against 193% for the parent in the same run. The turnover fell from 10.0% to 1.2% a rebalance. The rule held silver in 29 spells over 19 years, for 51% of the time.

**What it did not fix.** The timing adds nothing that the harness can tell from chance. In the market, the rule earned 0.060% a day over bills, against 0.064% for SLV on the same measure. The exposure null's p-value is 0.326: about a third of random books with the same exposure did as well or better. The FF5 and momentum alpha is +0.058 ± 0.056 a year, about one standard error from zero. The mean excess over GLD, the competitor, is negative.

**After the source.** After 2009, the Sharpe ratio was +0.34 against SLV's +0.32, with a mean excess of -0.004% a day. The gap in Sharpe ratio is above zero but far too small to be evidence. Before 2010, over only 670 bars, it was +0.35 against +0.40.

**Did the thesis hold?** No. One of the three refutations is met: the net Sharpe ratio is not above SLV's, by 0.002. The other two are not met, but only narrowly. The largest loss is 8 points smaller, not "well under" SLV's as expected. The rule was in silver for 51% of the time, not less than half.

The parent's failure had two parts, and only the cost was cured. A slow signal lost far less than a fast one, but it did not find the weeks in which silver pays. This test does not say how much of the result comes from Nasdaq and how much from silver's own trend. Each condition alone would be a new trial.

## What the unit had to do without

- SLV starts in April 2006, so only 670 bars come before the end of the source's sample.
- The source holds 58 futures, long and short, scaled by volatility. This unit holds one fund, long only and unscaled, so it does not test the source's diversified result.
- No dataset is added under `wanted`. A longer silver history would add bars, but the rule matched its benchmark over 19 years, so more bars would be unlikely to change the verdict.

## Literature issues opened

None. The one source is already reviewed in `docs/literature/time-series-momentum.md`. No other source was read, because the run was unattended.
