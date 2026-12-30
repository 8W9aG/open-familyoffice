# Equity ETFs follow their own closing half-hour of earlier days

Draw `draw-1218051925`: an explore draw for an hourly strategy in the equities market. This thesis was written before any test.

## In brief

- **Claim:** An equity ETF's return over the last half-hour of the session repeats in that half-hour on later days.
- **Rule:** Hold SPY, IWM, EEM, SMH, VNQ and SPYD long or short from 15:30 to 16:00 by the sign of their compounded closing half-hour return over the last 20 days.
- **Result:** Sharpe −15.46 against 1/N's +0.23 from 2000 to 2026, with a drawdown of 100% against 64%; rejected.

## The claim

An equity ETF's return over the last half-hour of the session, 15:30 to 16:00 New York time, tends to repeat in that half-hour on later days. So for each of SPY, IWM, EEM, SMH, VNQ and SPYD, the sign of its compounded closing half-hour return over the last 20 trading days gives the sign of its closing half-hour return today. Holding each ETF long or short by that sign, in the last half-hour only, earns a positive return after costs.

## The mechanism

Index funds, ETF market makers and funds that rebalance to the close put their orders into the closing auction and the minutes before it. When such a trader works a large order over several days, it pushes the price the same way near the close on each day. A rule that follows the pattern is paid by those traders, as a liquidity provider who learns the pattern is paid. Heston, Korajczyk and Sadka find this periodicity in US stocks' half-hour returns at lags of whole days. They find it strongest in the first and the last half-hours, and the closing effect larger for S&P 500 members, which they link to index funds that trade at the close.

The difference from `commodity-etf-same-hour-periodicity` is cost. That unit traded every hour, so its sign flipped on half the bars, and the spreads took all its capital. This rule holds only the closing half-hour, the one where the source finds the largest effect. So it opens and closes one position a day in each ETF. Its cost is about one spread a day, near 1 bp for SPY and IWM and 2 bp for EEM and SPYD (`registry/tickers/`). SMH and VNQ have no quoted spread in the registry and pay the range estimate.

## The sources

- Heston, S. L., Korajczyk, R. A. and Sadka, R. (2010). Intraday patterns in the cross-section of stock returns. *Journal of Finance* 65(4), 1369–1407. Its sample is all NYSE common stocks from January 2001 to December 2005, so its sample end is 2005-12-31. It was published in 2010. Reviewed in `docs/literature/intraday-periodicity.md`. The daily strategy earns about 3 bp a half-hour before costs over the whole day, and over 8 bp in the closing half-hour (Table IV, as the review reports it). The review says the paper tests stocks only, and says nothing about whether ETFs show the pattern themselves. This test asks that question, in the half-hour where the effect is largest and the cost a day is smallest.
- `commodity-etf-same-hour-periodicity` (rejected) found no periodicity before costs in GLD or SLV, and a small one in USO, over all hours of the day. That is the only earlier test of the pattern on ETFs here.

## What the dependency graph says

The reports on IWM and SPYD (`docs/tickers/IWM.md`, `docs/tickers/SPYD.md`, section 4) say the latest build has no usable edge for either. The other four tickers have no report. The graph is built on daily and monthly series, and this rule reads only each ticker's own hourly bars, so the thesis uses no edge.

## The exact rule

- Tickers: SPY, IWM, EEM, SMH, VNQ and SPYD, every equity ETF with hourly bars in the registry. Their hourly bars come from Alpha Vantage's regular session, joined on Yahoo's grid (#1360): bars start at 09:30, 10:30 and so on to 15:30 New York time, which gives 7 bars a day. The last bar is the half-hour from 15:30 to 16:00.
- Horizon: hourly.
- Signal: `commodity-etf-same-hour-periodicity`'s score, with its parameters unchanged. At each bar, for each ETF, the product over k = 1 to 20 of the ETF's gross return over the bar that the position will hold, k trading days earlier, less 1 (`near: 5`, `far: 6`, `day: 7`, `one: 1`).
- Gate: the rule acts only at the 14:30 bar's decision, so it holds only the 15:30 to 16:00 bar (`entry_start: 14.5`, `entry_end: 15`, on the New York clock), as `bond-etf-intraday-momentum` does. At every other bar it holds bills.
- Sizing: `side: sign`, equal weights. Each ETF is held long when the score is above 0 and short when it is below, in equal shares.
- Benchmark: the default, 1/N of the six held long.
- An early close puts the 7-bar count out of step for the 20 days after it, and the gate then holds a bar of the next day's morning on the early-close day. This happens about three times a year, and it adds noise, not look-ahead.

Every parameter comes from the earlier units. This test fits none.

## The result expected, and what refutes it

Expected: a positive mean return before costs, in the order of 1 to 3 bp a day for each ETF, and a small positive mean excess over bills after costs. The book is in the market half an hour a day, so its return a year is small next to 1/N held long.

Refuted if the mean return after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level.

## The result

The test: `scripts/backtest.py equity-etf-closing-half-hour-periodicity`, on Alpha Vantage's hourly bars of the six ETFs from 2000-02-01 to 2026-12-17 (47,281 periods). It used the ETFs' quoted spreads where the registry has them, the range-estimated spread elsewhere, idle cash at the three-month bill rate, and no tax, because the book holds shorts.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over 1 trial. StepM does not reject a zero alpha. The mean excess over 1/N after costs is −0.22% a period.

| Metric | Strategy, net | 1/N of the six, held long |
| --- | --- | --- |
| A year | −97.7% | +4.8% |
| Volatility | 17.8% | |
| Sharpe ratio | −14.95 | +0.23 |
| Max drawdown | −100% | −64% |

The book was in the market in 14.4% of the periods, as the gate intends: it opens at the 15:30 bar and closes at the next bar. Its mean return in those periods is −0.74%. In 2000 the book lost about 13 bp a held bar, and from 2001 to 2006 between 5 and 11 bp. Its capital fell to 5% by the end of 2006, and to 0.04% by the end of 2008. After that, the record is a book of a few dollars that pays IBKR's minimum fee on each of 12 orders a day, so the loss of about 1% a held bar after 2008 measures the fee floor, not the signal.

**The signal before costs.** The harness has no cost-free venue. So a short script read the same cached hourly closes. For each day and each ETF, it took the return of the 15:30 bar (the 15:30 close over the 14:30 close), and the sign of the product of the same return's gross values on the 20 days before. It counted days, not bars, so early closes don't put it out of step, and it skipped a day with a missing bar.

| ETF | First day | Days | Gross mean a day | t | Unconditional mean of the bar |
| --- | --- | --- | --- | --- | --- |
| SPY | 2000-01-03 | 6,431 | +0.54 bp | +1.24 | −0.31 bp |
| IWM | 2000-05-26 | 6,038 | +0.97 bp | +1.87 | +0.02 bp |
| EEM | 2003-04-14 | 5,280 | −0.25 bp | −0.50 | +0.25 bp |
| SMH | 2000-06-05 | 5,716 | +1.40 bp | +2.20 | −0.82 bp |
| VNQ | 2004-10-01 | 4,717 | +0.63 bp | +0.80 | +1.97 bp |
| SPYD | 2015-10-22 | 2,221 | +0.97 bp | +1.52 | −0.20 bp |
| 1/N of those held each day | | 6,431 | +0.52 bp | +1.35 | |

Five of the six are positive, but only SMH passes t = 2, and the pool's t is 1.35. The effect is about a tenth of the source's "over 8 bp" for stocks' closing half-hour. Each ETF's position opens and closes each day, so it pays a full spread a day. At the quoted spreads that is 1 bp for SPY and IWM and 2 bp for EEM and SPYD. Each of those is larger than the ETF's gross mean. SMH alone has a gross mean above 1 bp, and it has no quoted spread here.

**Where the costs came from.** SPY, IWM and EEM pay their quoted spreads from 2001-04-09. SMH and VNQ have no quoted spread in the registry, and SPYD has one only from 2024-01-01, so they pay the range estimate, which `spreads.py`'s docstring says is mostly the bar's volatility. A cost of 5 to 11 bp a held bar for the whole book, from 2001 to 2006, is far above the quoted ETFs' 1 to 2 bp. So most of it comes from the range-estimated ETFs. That makes the net loss larger than a real one, but the gross table does not depend on any spread, and it shows that the quoted spreads alone would take the whole edge.

**The thesis is refuted.** Its refutation was a mean return after costs at or below zero, or a DSR below the level, and both apply. Before costs, the closing half-hour of equity ETFs shows at most a weak periodicity, about 0.5 bp a day, and not significant for the pool. It is smaller than one spread.

**After the source.** The split is at the source's sample end, 2005-12-31. Before it, 10,377 periods had a Sharpe ratio of −7.32, against the benchmark's +0.17. After it, the Sharpe ratio is −17.77, against +0.59, and it mostly measures the fee floor of a book that is already nearly empty. The edge did not hold after the source's date. In the gross table it is the same size before and after 2005 for SPY and IWM, so the source's date does not mark a change.

**What the unit had to do without.**

- Quoted spreads for SMH and VNQ at any time, and for SPYD before 2024. The harness takes a range estimate there.
- The closing auction's price. The rule fills at the close of Alpha Vantage's last 30-minute bar, which is the last trade, not always the official close.
- Half-hour bars in the rest of the day. The grid joins the first two half-hours, so this unit tests only the closing half-hour, the one bar that is a half-hour on the grid.
- Early closes. The harness counts 7 bars a day, so after an early close the score reads the wrong bar for 20 days, and the gate holds a bar of the next morning. The gross table counts days and has no such error.

**Literature issues.** None opened. The one source, Heston, Korajczyk and Sadka (2010), is reviewed in `docs/literature/intraday-periodicity.md` (#405). That review's verdict, that the pattern pays for timing trades and not as a standalone strategy, held here too, for ETFs in the half-hour where the source finds the largest effect.

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -98.14% | -97.95% |
| Sharpe ratio, net | -15.591 | -15.460 |
| Maximum drawdown | -100.0% | -100.0% |
| Costs, of capital | 102.0% | 102.1% |
| Deflated Sharpe ratio | 0.000 | 0.000 |

The verdict does not change.
