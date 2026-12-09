# S&P 100 stocks with an abnormal jump in attention

Draw `draw-1202114320`: an explore draw for a weekly strategy in the equities market. This thesis was written before any test. Its operator, `views`, was added for it in its own PR (#1334, merged as #1343).

## In brief

- **Claim:** A stock with abnormally many Wikipedia views this week rises over the next two weeks, so it beats the universe.
- **Rule:** Each week, hold in equal shares the ten S&P 100 members with the highest ratio of 5-day mean views to 252-day mean views.
- **Result:** Sharpe +0.72 against buy-and-hold's +0.81 from 2016 to 2026, with a drawdown of 36% against 35%; candidate.

## The claim

A stock whose Wikipedia article draws abnormally many views this week, against its own past year, tends to rise over the next two weeks, as the newly attentive investors buy. So each week, hold in equal shares the ten S&P 100 members with the highest ratio of their last 5 days' mean views to their last 252 days' mean. The book beats an equal-weighted holding of the universe.

## The mechanism

Retail investors buy the stocks that catch their attention, and sell only what they already own, so a jump in attention is a jump in buying pressure. Da, Engelberg and Gao find that a rise in Google search volume, a direct measure of attention, predicts higher prices over the next two weeks, and a reversal within the year. The ones who lose are the late buyers who pay the pressured price. `bitcoin-attention` found the same pattern in bitcoin: views above their yearly mean preceded higher returns.

## The sources

- Da, Z., Engelberg, J. and Gao, P. (2011). In search of attention. *Journal of Finance* 66(5), 1461–1499. Only summaries were read: an increase in Google's search volume index predicts higher prices in the next two weeks and a reversal within the year. A 2023 paper by Da and coauthors notes that the price pressure and reversal are significant only among smaller stocks.
- `bitcoin-attention` (#1328), on bitcoin's own article.
- Wikipedia page views stand in for Google search volume.

## The exact rule

- Universe: graham-defensive's 140 tickers, the S&P 100 of 2026-11-29 and the 39 former members still trading, held only while `member(sp100)` is 1 as known then. A ticker with no `wikipedia` article has no value and isn't held.
- Horizon: weekly.
- Score: `ratio(mean(views, recent), mean(views, year))`, with `recent: 5` and `year: 252` daily values of the ticker's own article's views.
- Sizing: the top `holdings: 10` scores long, in equal shares.
- Benchmark: the default, 1/N of the universe.

## The result expected, and what refutes it

Expected: a small positive excess over 1/N at most. The S&P 100 holds the largest stocks, where the 2023 paper finds the effect insignificant, so a null result is likely.

Refuted if the mean excess over 1/N after costs and tax is at or below zero, or the deflated Sharpe ratio is below the harness's level. The views start in July 2015, so the sample is about ten years.

## The result

**Note, 2026-12-09 (#2363): the verdict holds up to 5.5 times the quoted spreads.** The rerun on 2026-12-09 gives the same numbers as the run below it. `scripts/spread_breakeven.py` then multiplied every S&P 100 stock's quoted spread by k, from 2013 on, and ran the test again at each k ([the study of spreads](../../docs/analyses/spread-breakeven.md)). At k = 5.5 the rule is still a candidate: Sharpe +0.53, DSR 0.956. At k = 6 it is rejected: Sharpe +0.51, DSR 0.950, under the 0.95 that it needs by a hair. The median quote of its stocks is 2.76 bp, so the verdict changes at about 15 to 17 bp a stock, in every month of the ten years. In a sample of S&P 500 stocks from January to April 2020, which holds the crash of March 2020, the mean daily quoted spread was 4 bp and the 75th percentile 5 bp (Baig and others, 2020, Table 1). So a spread that varies by month is unlikely to change the verdict, unless the weeks that the rule trades have spreads far wider than a crisis's mean. The DSR margin is thin: it falls from 0.989 to 0.962 at 5 times. A measured spread for each month waits for a dataset of quotes (#2403).

**Note, 2026-12-09 (#2302): rerun with quoted spreads, now a candidate, not rejected.** From 2013 on, each stock pays its quoted spread, about 2.5 bp for the median stock, and no longer an estimate from daily ranges (`registry/README.md`, *Universes*). Over the whole test, the costs are 28.6% of the starting capital, against 158.3% before. The Sharpe ratio is +0.72, against +0.02, and the return a year is 16.0%, against 0.9%. Buy-and-hold has a Sharpe ratio of +0.81. The DSR is 0.989 over 1 trial, against 0.530. The test now ends on 2026-12-08. Each week the rule buys the ten stocks whose attention jumped most, which are often the stocks with the most volatile days. The estimate from daily ranges is mostly volatility, so it charged these trades about 1.6% of their value: the returns differ by 14.6% a year, on about 9.4 times the capital traded a year. A quoted spread from 2013 is probably too low for these weeks, because spreads widen on news and in a crisis. So the verdict now depends on a spread that this run does not measure, and the candidate needs a test with spreads that vary over time (#2363). The numbers below are from the earlier runs.

The test: `scripts/backtest.py sp100-attention`, on Yahoo's daily prices for the 140 tickers and Wikipedia's daily page views, with idle cash at the three-month bill rate and UK tax. The prices start in 1962 and the views in 2015, so the first trade is on 2016-07-06.

**Verdict label: candidate, but it doesn't reflect the rule.** The harness evaluated 16,337 periods from 1962, about 54 years of them in bills before the rule could act. Over that whole span it reports a DSR of 1.000, StepM passing, and a net Sharpe ratio of 0.58. The years in bills drive those numbers (#1353).

On the span the rule could trade, from 2016-07-06 to 2026-12-01 (2,617 periods), on raw daily returns:

| Metric | Strategy | Buy and hold (the harness's column) |
| --- | --- | --- |
| A year | +1.5% | +7.9% |
| Sharpe ratio | +0.18 | +0.53 |

Over the whole run, costs took 88% of the Sharpe ratio before costs. Turnover was 2.9% a period, from swapping the top ten each week.

**The thesis did not hold.** It named a mean excess over 1/N at or below zero as a refutation. The harness reports −0.000327 a period over the whole run, and on its trading span the rule earned a fifth of the benchmark's return. Holding the ten S&P 100 members with the biggest jump in attention, each week, didn't pay. That fits the 2023 follow-up, which finds the attention effect only among smaller stocks. And the weekly churn of ten names cost most of what the signal earned.

## What it did without

- **Google search volume.** Wikipedia page views stand in for it.
- **Smaller stocks.** Where the effect is found. These are the largest US stocks.
- **A span that starts with the signal.** The harness counts the years before the views existed (#1353).

## Literature issues opened

- Issue #1355: Da, Engelberg & Gao (2011), *Journal of Finance*.
- Issue #1353, not literature: the harness counts the years before a signal exists.

### Update after #1353

Trimming pre-signal years starts the backtest on 2016-07-06 (2,661 periods). The verdict changes from `candidate` to **`rejected`** (net Sharpe −0.02, DSR 0.471 against 0.95).
