# Commodity ETFs follow their own return at the same hour on earlier days

Draw `draw-1204015828`: an explore draw for an hourly strategy in the commodities market. This thesis was written before any test.

## In brief

- **Claim:** A commodity ETF's return over one hour of the day repeats at that hour on later days.
- **Rule:** Each hour, hold GLD, SLV and USO long or short by the sign of their compounded return over the same hour on each of the last 20 days.
- **Result:** Sharpe −41.64 against 1/N's +0.15 from 2004 to 2026, with a drawdown of 100% against 78%; rejected.

## The claim

An ETF's return over one hour of the trading day tends to repeat at that same hour on later days. So for each of GLD, SLV and USO, the sign of its compounded return over the same hourly bar on each of the last 20 trading days gives the sign of its return over that bar today. Holding each ETF long or short by that sign, every hour, earns a positive return before costs. The test is whether anything is left after the ETFs' spreads.

## The mechanism

Some large traders work their orders at the same time each day: funds that trade at the open or near the close, dealers who hedge at a fixed hour, and in commodities the daily settlement windows and the London fixes. When such a trader works an order over several days, it pushes the price the same way at the same hour on each day. A rule that follows the pattern is paid by those traders, as liquidity providers who learn the pattern are paid. Heston, Korajczyk and Sadka find this periodicity in US stocks' half-hour returns at lags of whole days.

The risk to the claim is cost. A sign that can change from one hour to the next makes the book trade several times a day, and each trade pays half the ETF's spread.

## The sources

- Heston, S. L., Korajczyk, R. A. and Sadka, R. (2010). Intraday patterns in the cross-section of stock returns. *Journal of Finance* 65(4), 1369–1407; the working paper is arXiv:1005.3535. Its sample is all NYSE-listed firms "from January 2001 through December 2005", in half-hour returns, so its sample end is 2005-12-31. It was published in 2010. It finds "a striking pattern of return continuation at half-hour intervals that are exact multiples of a trading day", which "lasts for at least 40 trading days". The decile spread on days 2 to 5 is "roughly one basis point per half-hour": small next to an ETF's spread. Its sample is stocks, not commodity funds, so this test asks whether the pattern carries over. Reviewed in `docs/literature/intraday-periodicity.md`, which builds no standalone strategy: the authors' decile strategies earn about 3 bp a half-hour before costs, and lose after the quoted spreads of 2001 to 2005 stocks. GLD, SLV and USO quote far narrower spreads (GLD 1 bp, SLV 2 bp), so the cost that killed the stock strategy is smaller here. That is the reason to test it.

## The exact rule

- Tickers: GLD, SLV and USO. Their hourly bars come from Alpha Vantage's regular session, joined on Yahoo's grid (#1360): bars start at 09:30, 10:30 and so on to 15:30 New York time, which gives 7 bars a day.
- Horizon: hourly.
- Signal: at each bar, for each ETF, the product over k = 1 to 20 of the ETF's gross return over the bar that the position will hold, k trading days earlier, less 1. The rule acts at the start of a bar, reads the bars closed by then, fills at that bar's close and holds the next bar. So the held bar's return one day earlier is the bar from offset 6 to offset 5 (`near: 5`, `far: 6`), and each earlier day is a further `day: 7` bars back. The product is built as `g · lag(g · lag(g · …, day), day)`, so that one parameter reaches all 20 days.
- Sizing: `side: sign`, equal weights. Each ETF is held long when the score is above 0 and short when it is below, in equal shares.
- Benchmark: the default, 1/N of the three held long.
- An early close puts the 7-bar count out of step for the 20 days after it. This happens about three times a year, and it adds noise, not look-ahead.

The number of days, 20, was set before any test and is not tuned.

## The result expected, and what refutes it

Expected: a positive mean return before costs. After the spreads, the mean return may be near zero.

Refuted if the mean return after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level.

## The result

The test: `scripts/backtest.py commodity-etf-same-hour-periodicity`, on Alpha Vantage's hourly GLD, SLV and USO from 2004-12-17 to 2026-12-03 (38,659 periods). It used the ETFs' quoted spreads where the registry has them, the range-estimated spread elsewhere, idle cash at the three-month bill rate, and no tax, because the book holds shorts.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over 1 trial. StepM does not reject a zero alpha. The mean excess over 1/N after costs is −0.94% a period.

| Metric | Strategy, net | 1/N of the three, held long |
| --- | --- | --- |
| A year | −100.0% | +3.0% |
| Volatility | 35.9% | |
| Sharpe ratio | −45.58 | +0.25 |
| Max drawdown | −100% | −78% |

The book held every ETF every hour (exposure 99.9%), and it turned over its whole value each bar. Half its capital was gone by December 2005, and 99% by the end of 2008. After that, the record is a book of a few dollars that pays IBKR's minimum fee of USD 1 an order, so the loss a bar after 2008 measures the fee floor, not the signal.

**The signal before costs.** The harness has no cost-free venue. So the rule's gross return was computed directly from the same cached hourly closes, with the same offsets: at bar i, the sign of the product of the gross returns from bar i − 7k to bar i + 1 − 7k for k = 1 to 20, times the return from bar i to bar i + 1.

| ETF | First bar | Bars | Gross mean a bar | t | Bars where the sign flips |
| --- | --- | --- | --- | --- | --- |
| GLD | 2004-11-18 | 38,641 | −0.31 bp | −1.42 | 50% |
| SLV | 2006-04-28 | 36,106 | −0.08 bp | −0.20 | 51% |
| USO | 2006-04-10 | 36,203 | +1.38 bp | +2.95 | 51% |

The sign flips on half the bars, as a coin would, so the book trades on half the bars. Each flip trades twice the position and pays a full spread. A gross return of at most 1.4 bp a bar can't pay a spread of 1 bp or more on half the bars.

**The thesis is refuted.** Its refutation was a mean return after costs at or below zero, or a DSR below the level, and both apply. Before costs there is no periodicity in GLD or SLV. USO shows a small one, t = 2.95, over about twenty years. That is one of three tickers tested, in one untuned rule. It is about half the size of the stocks' 3 bp a half-hour in Heston, Korajczyk and Sadka, and it is far smaller than its cost.

**After the source.** The split is at the source's sample end, 2005-12-31. Before it, 1,827 periods of GLD alone had a Sharpe ratio of −4.94. After it, the Sharpe ratio is −48.01, which mostly measures the fee floor of a book that is already nearly empty. The edge did not hold after the source's date. It did not hold before it either.

**What the unit had to do without.** Real spreads for GLD and SLV before 2024 and for USO at any time: the harness takes a range estimate there, which `spreads.py`'s docstring says can't see a spread that is small next to a bar's volatility. The gross table above doesn't depend on any spread, and its returns are too small for a better spread to save the rule. Early closes put the 7-bar count out of step for 20 days after each one, as the thesis said.

**Literature issues.** None opened. The one source, Heston, Korajczyk and Sadka (2010), is reviewed in `docs/literature/intraday-periodicity.md` (#405). That review's verdict, that the pattern is for timing trades and not a standalone strategy, held here too.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 9.13 bp. The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -100.00% | -100.00% |
| Sharpe ratio, net | -41.636 | -41.608 |
| Maximum drawdown | -100.0% | -100.0% |
| Costs, of capital | 125.3% | 125.3% |
| Deflated Sharpe ratio | 0.000 | 0.000 |

The verdict does not change.
