# Fade a two-sigma stretch in the ratio of the Australian to the New Zealand dollar

Draw `draw-1226220915`: strategies, explore, FX, daily. The draw suggested CADUSD, CHFUSD, JPYUSD, USDCAD and USDCHF and the `yahoo-finance` dataset. This unit uses the dataset, and takes two other registered pairs from it, because no unit yet trades one currency against its closest neighbour.

## In brief

- **Claim:** A stretch of two standard deviations in the ratio of the Australian to the New Zealand dollar returns to its one-year mean.
- **Rule:** Each day, short the dearer and long the cheaper of the two beyond two deviations, until the ratio is at its mean; else bills.
- **Result:** +1.5% a year against bills' +1.5% a year from 2007 to 2026, with a Sharpe of -0.01 and a drawdown of 12%; rejected.

## The claim

The Australian and New Zealand dollars move together. When their ratio is more than two standard deviations from its mean of the last year, it returns to that mean often enough to pay for the trade.

## The mechanism

The two economies are neighbours. They trade freely with each other, export commodities to the same Asian buyers, and attract the same carry investors. So most news moves both currencies against the US dollar at once, and that common part cancels in the ratio. What is left is the gap between two central banks' cycles, and flows into one currency and not the other. A gap between two cycles closes when the second bank follows the first. A flow stops.

The trade supplies liquidity to that flow. The loser is the investor who buys the stronger of the two after it has already run. The risk is a lasting change, such as a mining boom in one country only. Then the ratio does not come back, and the rolling mean moves to it at a loss.

That the pair is linked in this way is my argument, not a finding of the papers below, which are about US stocks.

## Sources

- **Gatev, Goetzmann and Rouwenhorst (2006),** "Pairs Trading: Performance of a Relative-Value Arbitrage Rule", *Review of Financial Studies* 19(3) ([review](../../docs/literature/pairs-trading.md)). It is the main source. The review gives 2002 as the end of the journal version's sample. The harness splits the backtest there.
- **Do and Faff (2010),** "Does Simple Pairs Trading Still Work?" ([review](../../docs/literature/simple-pairs-trading.md)). The rule's profit fell from 0.86% a month before 1989 to 0.24% after 2002, before costs. Most of the fall came from pairs that opened and never converged.

Both are reviewed already, so this unit opens no literature issue.

## What the dependency graph says

It is not used. `docs/tickers/` on `main` has no report for `AUDUSD` or `NZDUSD`, and the committed list of suggested edges is empty. The rule reads only the two prices, so the spec has no `edges`.

## The exact rule

- Tickers: AUDUSD and NZDUSD, daily, from Yahoo Finance. Each held pair earns or pays its short-rate gap (#1081).
- Each day, take the ratio R = AUDUSD / NZDUSD. Its z-score is over the last 252 bars, the source's 12 months of formation.
- When the z-score rises above 2, go short AUDUSD and long NZDUSD, each half of the book. When it falls below −2, take the reverse position.
- Close when the z-score is back at 0, the source's crossing of the two prices. Close also 126 bars after the last bar beyond two standard deviations, close to the source's six months of trading.
- Hold bills otherwise.
- One expression gives both legs. On AUDUSD the score reads 1 − R, and on NZDUSD R − 1, so the two z-scores are exact opposites.
- One set of values, all from the source: `formation: 252`, `open: 2`, `close: 0`, `hold: 126`. None is searched.

The rule differs from the source in three ways. The pair is chosen by economics and not by distance. The mean and deviation roll each day, and do not stay fixed from the formation period. The 126 bars count from the last extreme bar, and not from the start of a trading period.

The benchmark is cash, because the two legs offset each other's dollar exposure.

## The result expected, and what refutes it

I expect a few trades a year, a small positive return before costs, and a Sharpe ratio over bills between 0 and 0.3. Costs should matter less than for `fx-majors-weekly-reversal`, which traded each week. The evidence is one pair, so few independent trades support any answer.

The thesis is refuted if the Sharpe ratio over bills is at or below 0 after costs, or if the verdict is `rejected`. If the mean excess after 2002 is not above 0, the source's edge did not carry over to this pair.

## The test

`uv run python scripts/backtest.py aud-nzd-ratio-stretch-fade`, one run, with the values that the thesis gives. The harness ran from 2007-08-13 to 2026-12-25, 5,041 daily bars. It cannot start earlier, because Yahoo Finance's AUDUSD history has only 5,364 daily bars and the z-score needs 252 of them.

## The result

The verdict is **rejected** (`backtests/aud-nzd-ratio-stretch-fade.json`).

| Measure | Value |
| --- | --- |
| Return a year, net of costs, before UK tax | +1.5% |
| Bills, a year | +1.5% |
| Sharpe ratio over bills, net of costs | +0.01 |
| Volatility | 2.4% |
| Maximum drawdown | −12.0% |
| Costs, summed, as a share of capital | 12.4% |
| Deflated Sharpe ratio | 0.51, against 0.95 |
| Exposure null p-value | 0.53 |
| Time in market | 47.9% |
| Beta to the stock market | 0.01 |

The thesis did not hold. The Sharpe ratio is above 0 by 0.01, which the errors cannot tell from 0, and the verdict is `rejected`, which the thesis named as a refutation. The rule did no better than random holdings of the same exposure: it sits at their 47th percentile.

**Many small gains, two large losses.** The record has 24 trades. I compounded the recorded daily returns over bills across each one. 18 gained and 6 lost. The median trade gained 0.6%, and the best gained 2.2%. Two trades lost far more:

| Trade | Bars held | Net return over bills |
| --- | --- | --- |
| 2012-09-24 to 2014-07-22 | 475 | −9.0% |
| 2025-09-21 to 2026-10-01 | 267 | −6.2% |

In both, the ratio kept moving away. The 126-bar limit counts from the last extreme bar, so each new extreme kept the losing trade open. This is the failure that Do and Faff describe: pairs that open and never converge.

**By period,** in Sharpe ratio over bills, from the recorded daily series: −0.12 from 2007 to 2013, +0.07 from 2014 to 2019, and +0.13 from 2020 to 2026. None is far from 0.

**Costs** took what there was. They sum to 12.4% of capital, or about 0.6% a year. So before costs the rule earned about 0.6% a year over bills at a volatility of 2.4%, a Sharpe ratio near 0.27. That is my estimate from the recorded figures, not a harness number. Over 19 years, a ratio of that size is still within about 1.2 standard errors of 0, so it is no proof of an edge before costs.

**After the source.** The source's sample ends in 2002, before the first bar here, so the whole backtest is after it and there is no earlier span to compare. The mean excess over bills is +0.00005% a day. That is above 0 only in name, so the source's edge did not carry over to this pair.

## What it had to do without

- The pair's history starts in the 2000s on Yahoo Finance, so the run has only 24 trades. That is too few to separate a small edge from none.
- The ratio comes from two dollar pairs, whose closes can be read at slightly different moments, and each leg pays its own spread. A quoted AUD/NZD cross would need one spread (`wanted` in the spec).
- The harness's tax rules do not cover short positions, so its comparison with the benchmark is before UK tax.

## If it is revised

A time limit that counts from the day a trade opens would have closed both large losses sooner. I saw that after the test, so it is hindsight. A unit that uses it is a new trial in this family.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.51% | +1.49% |
| Sharpe ratio, net | +0.006 | -0.005 |
| Maximum drawdown | -12.0% | -12.0% |
| Costs, of capital | 12.4% | 12.9% |
| Deflated Sharpe ratio | 0.510 | 0.491 |

The verdict does not change.
