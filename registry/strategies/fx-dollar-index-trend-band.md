# Seven currencies on the side of the dollar index's own trend

Draw `draw-1223165800`: an explore draw for a daily strategy in the FX market. This thesis was written before any test.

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
