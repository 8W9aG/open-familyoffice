# Silver while Nasdaq-100 futures and silver both rose over a year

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
