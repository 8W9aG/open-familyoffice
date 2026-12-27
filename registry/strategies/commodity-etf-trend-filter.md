# Faber's trend filter on five commodity ETFs, checked daily

Draw `draw-1202031847`: an explore draw for a daily strategy in the commodities market. This thesis was written before any test.

## In brief

- **Claim:** A commodity below its 10-month average keeps falling, and one above it keeps rising.
- **Rule:** Each day, hold each of DBA, DBB, DBE, GLD and SLV, a fifth each, while its close is above its 210-day mean, else bills.
- **Result:** Sharpe +0.21 against the benchmark's +0.29 from 2005 to 2026, with a drawdown of 37% against 56%; rejected.

## The claim

A commodity below its 10-month average tends to keep falling, and one above tends to keep rising. So hold each of five commodity ETFs with a fifth of the book while its close is above its 210-day mean, and leave that fifth in bills while it is below. This keeps most of the commodities' return with a much smaller drawdown than holding all five.

## The mechanism

Commodity prices move in long trends, through supply that takes years to respond and through investors who chase them. A falling market's losses come in long spells, and a simple filter is out of the market for most of them. The ones who lose to the rule are those who hold through long falls, and those who sell to it as it re-enters a rise.

## The sources

- Faber, M. T. (2007). A quantitative approach to tactical asset allocation. *The Journal of Wealth Management*, Spring 2007. The volume and pages weren't checked. Working paper SSRN 962461, with updates in 2009 and 2013. Only summaries were read: on five asset classes from 1973, including the GSCI, holding each class only while its monthly close is above its 10-month simple moving average gave equity-like returns with bond-like volatility and drawdown. The rule checks monthly.
- `docs/literature/century-of-trend-following.md` (Hurst, Ooi and Pedersen), on trend following across a century and many markets.

## The exact rule

- Tickers: DBA (agriculture), DBB (base metals), DBE (energy), GLD (gold) and SLV (silver).
- Horizon: daily. Faber checks monthly, so this tests his filter checked each day. It reacts faster but may whipsaw more.
- Signal: hold a ticker while `price > mean(price, window)`, with `window: 210` daily bars, about 10 months.
- Sizing: equal weights capped at `cap: 0.2`, so each held ticker has a fifth of the book and each one out of the market leaves its fifth in bills, as in Faber's allocation.
- Benchmark: the default, 1/N of the five held long.

## The result expected, and what refutes it

Expected: a lower return than 1/N but a higher Sharpe ratio and a much smaller drawdown, as Faber reports.

Refuted if the Sharpe ratio is at or below 1/N's, or the maximum drawdown isn't smaller than 1/N's, or the deflated Sharpe ratio is below the harness's level.

## The result

The test: `scripts/backtest.py commodity-etf-trend-filter`, on Yahoo's daily prices from 2004-11-19 to 2026-12-01 (5,542 periods), with idle cash at the three-month bill rate and UK tax.

**Note, 2026-12-03 (#1562): the verdict is now rejected, not candidate.** Decision rule version 6 takes the PSR, the DSR and the trials' Sharpe variance over the excess over the bills, not over the raw returns. The bill rate alone no longer counts as skill. The rerun (`backtests/commodity-etf-trend-filter.json`) has a DSR of 0.873, against 0.973 before. The failed gating checks are: deflated Sharpe ratio, StepM, excess after costs and tax. The text below is from the run before the change.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.970 against the level 0.95, over 1 trial. The mean excess over the benchmark after costs and tax is −0.000270 a period, so it isn't a paper trade.

| Metric | Strategy, net | Buy and hold (in effect GLD) | 1/N of the five, from 2007, before costs |
| --- | --- | --- | --- |
| Total | +128.9% | +644.9% | +203.8% |
| A year | +3.8% | +9.5% | +5.8% |
| Volatility | 10.6% | 18.3% | 16.9% |
| Sharpe ratio | +0.41 | +0.59 | +0.42 |
| Max drawdown | −36.2% | −45.6% | −54.7% |

Mean gross exposure was 47.8%. Costs came to 69.3% of capital, 42% of the Sharpe ratio before costs, over Carver's limit of a third.

**The harness's buy-and-hold column is in effect GLD alone.** Only GLD traded in November 2004, when the run starts, and the column matches GLD's own figures in `gold-real-value.md`. So I computed the 1/N the thesis compares with from the same stored prices: the five held in equal shares, rebalanced daily, from 2007-01-05 when all five trade, before costs and with no bills. It is the third column. Its span and costs differ from the strategy's, so the comparison is rough.

**The thesis did not hold.** It named a Sharpe ratio at or below 1/N's as a refutation. The filter's 0.41 is level with 1/N's 0.42, and that 1/N figure is before costs. The drawdown was much smaller, −36.2% against −54.7%, as Faber reports, but the rule gave up as much return as it saved in risk. Checking daily, it paid 42% of its Sharpe ratio in costs. Faber's monthly check would trade far less, so this result doesn't speak to his rule as he wrote it.

## What it did without

- **Faber's monthly check.** The draw is daily, so the filter is checked each day.
- **A full 1/N in the harness.** The default benchmark's buy-and-hold starts with the one ticker trading on the first day (#1184).
- **The paper.** Only summaries of Faber (2007) were read.

## Literature issues opened

- Issue #1185: Faber (2007), *The Journal of Wealth Management*.
- Issue #1184, not literature: the table's buy-and-hold column holds only the tickers listed on the first day.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB` and `DBE`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`). Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +3.58% | +3.73% |
| Sharpe ratio, net | +0.213 | +0.227 |
| Maximum drawdown | -37.2% | -37.2% |
| Costs, of capital | 70.5% | 65.0% |
| Deflated Sharpe ratio | 0.837 | 0.852 |

The verdict does not change.
