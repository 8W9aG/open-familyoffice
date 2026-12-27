# Seven currencies on the side of the dollar index's own trend

Draw `draw-1223165800`: an explore draw for a daily strategy in the FX market. This thesis was written before any test.

## In brief

- **Claim:** The dollar's broad trend lasts, so seven currencies held together on its side earn more than bills.
- **Rule:** Each day, hold seven currencies short while the dollar index is in an uptrend, long while it is in a downtrend, else bills.
- **Result:** Return +1.8% a year against bills' +2.3% from 1996 to 2026, with a Sharpe of -0.02 and a drawdown of 34%; rejected.

## The claim

The US dollar's broad moves last for months. So a rule that reads one trend, that of the ICE US Dollar Index, and holds seven currencies together on that side earns more than bills, after spreads, commissions and carry.

## The mechanism

- **One factor moves the pairs.** Most of a dollar pair's move is the dollar's own move, shared with the other pairs. The rest is news about one country. Lustig, Roussanov and Verdelhan (2014) build their dollar carry trade on that common part.
- **An index has less noise than a pair.** A trend read from one pair also reads that country's news, such as the Swiss National Bank's floor of 2011 to 2015. An average of six currencies removes part of it. So its trend should change sign on noise less often.
- **Why a trend lasts.** Moskowitz, Ooi and Pedersen (2012) find that the past 12 months' return predicts the next month's in futures, currencies among them. Central banks change rates in long cycles. Hedgers and reserve managers change their positions slowly.
- **Who loses.** Hedgers and reserve managers who trade against the move, at set dates or to a set share.
- **The case against.** `fx-majors-tsmom` and its three revisions followed each pair's own trend, and all four were rejected. Their Sharpe ratios after 2009 were from +0.05 to +0.17. If the dollar's trend is also gone, a cleaner reading of it earns nothing. The seven positions are also one bet, so this rule has less diversification than a pair-by-pair rule.

## The sources

- **Moskowitz, Ooi and Pedersen (2012), "Time series momentum"** ([review](../../docs/literature/time-series-momentum.md)) is the main source. Its sample ends in 2009, and it was published in 2012. It tests each currency on its own past return. The step to one common signal is this test's own.
- **Lustig, Roussanov and Verdelhan (2014)** gives the common dollar factor. It does not test a trend. #1506 asks for its review.

This was an unattended run, so no web page was read.

## What the dependency graph says

The reports on [CADUSD](../../docs/tickers/CADUSD.md) and [USDCHF](../../docs/tickers/USDCHF.md) say that the latest build has no usable edge into either pair. The draw suggested edges from the build of 2020-01-01 into `CHFUSD` and `JPYUSD`, at lags of 2 to 5 values. None has the dollar index as its source. The thesis uses none of them, so the spec names no edge.

## The exact rule

- **Tickers:** `EURUSD`, `GBPUSD`, `AUDUSD`, `NZDUSD`, `CADUSD`, `CHFUSD` and `JPYUSD`, daily. Each is a foreign currency priced in dollars, so one sign means one side of the dollar. **Benchmark:** bills (`cash`).
- **Signal:** the z-score of the dollar index's close (Yahoo Finance `DX-Y.NYB`) over its last 252 daily values. The index is read only as a signal.
- **Short the seven currencies** (long the dollar) from the close when the z-score is above +1, until it is at or below 0.
- **Long the seven currencies** from the close when the z-score is below −1, until it is at or above 0.
- **Bills** at all other times.
- **Sizing:** equal shares of the currencies that have prices, with the whole book. Each pair earns or pays its short-rate gap as carry (#1081).
- **Parameters:** `window: 252`, `open: 1`, `close: 0` and `hold: 252`. They are those of `fx-majors-tsmom-band`, copied and not tuned. So the two units differ in the signal, the weights and the horizon. No other value is tried.

The values come from a unit whose result was known before this thesis. So this is not a fresh look at the years that it covers, and the trial count of one is too low by that measure.

## The result expected, and what refutes it

Expected: a Sharpe ratio over bills of 0 to +0.3, with a position on about two thirds of the days, and a few changes of side a year.

Refuted if the net Sharpe ratio over bills isn't above zero over the whole sample, or if the mean excess over bills after 2009 isn't above zero. Also refuted if random exposure of the same size does as well (the harness's exposure test).

## The test

`uv run python scripts/backtest.py fx-dollar-index-trend-band`, on daily bars from 1996-11-01 to 2026-12-22 (7,838 periods). It was run once, with the rule and the parameters above.

**The first seven years hold the yen alone.** Yahoo's `JPYUSD` starts in 1996. The Canadian dollar and the franc start in September 2003, the euro, the pound and the New Zealand dollar in December 2003, and the Australian dollar in May 2006.

## The result

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.455, against the level of 0.95. StepM doesn't reject a zero alpha. The excess after costs also fails.

| | The rule, net | Bills |
| --- | --- | --- |
| Total return | +72.0% | +99.7% |
| Return a year | +1.8% | +2.3% |
| Volatility | 8.1% | 0.2% |
| Sharpe ratio over bills | -0.02 | |
| Largest drawdown | 34.0% | 0.0% |

- **After the source's sample** (from 2010), the mean excess over bills is -0.0067% a day, about -1.7% a year. To the end of 2009, it is +0.0072% a day, about +1.8% a year.
- **The exposure test.** Random exposure of the same size did as well or better on 73% of the draws (null p 0.728).
- **Time in the market: 83.0%,** more than the two thirds that the thesis expected. The rule held 47 positions in 30 years, so it changed side rarely, as expected.
- **Costs** took 45% of the Sharpe ratio before costs, over the limit of a third.

**The trend is weak before costs too.** A separate calculation from the stored closes, without the interpreter, gives the spot return on the held days, before costs and carry, in basis points a day. The t-statistics are plain ones, for daily returns with no correction.

| Spot return a held day | All | To 2009 | From 2010 |
| --- | --- | --- | --- |
| All held, equal shares | +0.71 (t = +1.0) | +1.46 (t = +1.2) | +0.09 (t = +0.1) |
| EURUSD | +0.39 (t = +0.5) | +1.10 (t = +0.6) | +0.12 (t = +0.1) |
| GBPUSD | +0.08 (t = +0.1) | +1.29 (t = +0.7) | -0.39 (t = -0.4) |
| AUDUSD | +0.89 (t = +0.8) | +2.44 (t = +0.6) | +0.51 (t = +0.5) |
| NZDUSD | +1.09 (t = +1.0) | +2.73 (t = +1.0) | +0.47 (t = +0.4) |
| CADUSD | +0.38 (t = +0.5) | +0.08 (t = +0.0) | +0.50 (t = +0.6) |
| CHFUSD | +0.15 (t = +0.1) | +1.62 (t = +0.8) | -0.44 (t = -0.4) |
| JPYUSD | +0.32 (t = +0.4) | +0.87 (t = +0.5) | -0.13 (t = -0.1) |

**Did the thesis hold?** No. All three conditions that refute it are met: the net Sharpe ratio is not above zero, the mean excess after 2009 is below zero, and random exposure does as well.

- **The noise of single pairs was not the problem.** The common signal changed side rarely, yet from 2010 its spot return was about zero. Cheaper trading would not have helped.
- **It agrees with the pair-by-pair rules.** `fx-majors-tsmom-band` used the same window and band on each pair, and was rejected. Its mean excess after 2009 was -0.005% a day, close to the -0.0067% here. The two units differ also in weights and horizon, so this is not a clean test of the signal alone.
- **The years before 2010 don't show an edge.** The gain there has a t-statistic of +1.2, and about half of those days hold the yen alone.

## What it had to do without

- **Quoted spreads before 2010-09.** The registry's quotes for the pairs start on 2010-09-01 (#1358), so the costs of earlier years are estimates.
- **Some short rates.** The yen earned no carry on 1,216 of its 6,504 held days, because a rate wasn't known yet.
- **Clean closes.** Yahoo's `JPYUSD` has false bars, such as -15.0% on 2008-12-08 and +18.4% the day after. They nearly cancel in a position held over both days, but they raise the measured volatility.

No dataset is listed as wanted. Better spreads or rates would change the costs and the carry, but the spot return after 2009 leaves nothing for them to keep.

## Literature

No new issue was opened. Moskowitz, Ooi and Pedersen (2012) has its review, and #1506 holds the review of Lustig, Roussanov and Verdelhan (2014).

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.82% | +1.79% |
| Sharpe ratio, net | -0.020 | -0.023 |
| Maximum drawdown | -34.0% | -34.1% |
| Costs, of capital | 81.8% | 82.7% |
| Deflated Sharpe ratio | 0.455 | 0.449 |

The verdict does not change.
