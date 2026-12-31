# The Canadian dollar with the change in the rate gap

## In brief

- **Claim:** CADUSD keeps moving with the change in the Canada–US rate gap, so following that change beats holding the pair.
- **Rule:** Each day, hold CADUSD long when the rate gap rose over 63 bars and short when it fell.
- **Result:** Sharpe -0.17 against CADUSD's -0.05 from 2003 to 2026, with a drawdown of 46% against 34%; rejected.

## The claim

When the Canadian short rate rose against the US short rate over the last three months, `CADUSD` keeps rising, and when it fell, `CADUSD` keeps falling. So a rule that holds `CADUSD` long after the gap rose and short after it fell, and checks this each day, earns a higher Sharpe ratio than holding the pair. The Sharpe ratio is after spreads, commission and carry.

## The mechanism

- **Central banks move rates in steps.** The Bank of Canada and the Federal Reserve usually change their rates in a series of moves in one direction. So a gap that widened in the last quarter is likely to widen more. If the market prices the next moves too slowly, the currency whose rate rises keeps gaining.
- **Carry follows the gap.** A higher Canadian rate raises the carry that a long position earns (#1081). The carry review finds that carry predicts currency returns ([review](../../docs/literature/carry.md)). A change in the gap is a change in that carry, and investors who chase carry move into the currency after the gap moves.
- **Who loses.** Holders of the pair who price the rate path from the current gap only, and who sell the currency of the bank that is still tightening.

## The sources

- **The main source** is the idea "The change in the rate gap, on one pair" in section 8 of the research report on `CADUSD` (`docs/tickers/CADUSD.md`, `data_through: 2026-12-11`). The report reads the full history up to its `data_through`, so this idea carries hindsight. The spec sets `source` with `sample_end: 2026-12-11`, so the span after the source is about zero.
- **The carry review** (`docs/literature/carry.md`) gives the channel. It tests the level of carry, not its change, and not one pair.
- **A related rejected unit:** `fx-carry-change` ranked seven dollar pairs each quarter by the change in their carry over 63 days, and held the top two long and the bottom two short. It was rejected, with a Sharpe of −0.07 against its benchmark's +0.22. This rule differs: one pair, its own sign and not a rank, and a check each day, not each quarter. The report calls it a different form, not a revision, so the spec names no `family`.

No source gives a sample end or a publication date for this rule.

## Why this idea, and not the first one

The draw's first idea for `CADUSD` was its Bank of Canada and FOMC decision days. That idea needs `macro-calendar/boc.decision`, and its pull still fails with HTTP 403 (#2898, open). The third idea, out in turbulent conditions, is `cad-out-in-turbulent`, already tested. The fourth idea waits for the review of #2585. So this thesis takes the second idea. It was written before any test of it.

## What the dependency graph says

Section 4 of the report says that the latest build has no usable edge into `CADUSD`. The 2020-01-01 build that this draw suggests has edges into `JPYUSD` and `CHFUSD` only. So the thesis uses no edge.

## The rule

- **Ticker:** `CADUSD`, at the daily horizon.
- **Score:** `difference(carry, lag(carry, 63))`: the carry now less the carry 63 bars before. The carry is the OECD's Canadian three-month interbank rate (`IR3TIB01CAM156N`) less the US one (`IR3TIB01USM156N`), each as it was known at the bar.
- **Sizing:** the whole book in the pair, on the side of the score's sign: long when the gap rose, short when it fell, and bills when it did not change. The rates are monthly, so the side changes at most once a month, when a new value is known.
- **Carry:** a long position earns the gap, and a short position pays it (#1081).
- **Benchmark:** `CADUSD` bought and held.
- **Parameters:** the window of 63 bars, about three months, from the idea. No other value is tried.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio above that of holding the pair, with most of the gain in the long cycles of rate moves, such as 2004 to 2006, 2017 to 2019 and 2022 to 2023.
- **Refuted** if the rule's Sharpe is not above the Sharpe of holding `CADUSD`, after spreads, commission and carry, over the whole sample. The idea also asks for this from `data_through` on, but that span is about one bar, so it can't judge.

## The test

`uv run python scripts/backtest.py cad-rate-gap-change`, one run, on daily bars from 2003-12-17 to 2026-12-12 (5,979 bars), with spreads, the `ibkr-fx` commission and carry. The record is `backtests/cad-rate-gap-change.json`.

## The result

| | The rule | `CADUSD` bought and held |
| --- | --- | --- |
| Return a year | +0.1% | +1.0% |
| Volatility | 8.4% | 8.5% |
| Sharpe ratio | −0.17 | −0.05 |
| Largest drawdown | 45.9% | 33.9% |

- **Verdict: rejected.** The deflated Sharpe ratio is 0.211, against the level 0.95, over 1 trial. StepM at a family-wise error of 10% does not reject a zero alpha. The mean excess over the benchmark after costs is −0.004% a day.
- **Time in the market: 97%.** The gap changed over almost every 63-bar window, so the rule held the pair, long or short, on 97% of days. It changed side rarely, with a turnover of 3.6%.
- **The exposure test.** On its held days the rule earned −0.006% a day, with an in-market PSR of 0.21. Random exposure of the same size did at least as well on every draw (null p 1.00).
- **After the source:** one bar after the report's `data_through` of 2026-12-11, under the 36 needed, so the check can't judge.
- **Costs** came to 22% of capital over the 23 years. The harness's trading-speed warning says they take 70% of the Sharpe ratio before costs, because that Sharpe is near zero.
- **Tax:** the rule holds short positions, which the tax rules don't cover, so the result is before tax.

**Did the thesis hold?** No. The rule's Sharpe is below that of holding the pair, and its drawdown is larger. The sign of the change in the rate gap gave no edge on the side of the pair. This agrees with `fx-carry-change`, which found the same on seven pairs at the quarterly horizon.

## What it had to do without

- **Daily rates.** The OECD's rates are monthly averages, known about a month later. So the rule sees a change in the gap one to two months after the central banks act, when the market has priced it.
- **The market's expected rate path.** Overnight index swaps or rate futures would show the change in expected rates. The rule reads only past rates.
- **No span after the source.** The idea comes from a report with `data_through` 2026-12-11, so the test is all in sample to the report.

## Literature

No literature issue was opened. The carry review (`docs/literature/carry.md`) covers the channel, and the research report is in the repo.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +0.08% | +0.03% |
| Sharpe ratio, net | -0.166 | -0.172 |
| Maximum drawdown | -45.9% | -46.2% |
| Costs, of capital | 22.1% | 23.2% |
| Deflated Sharpe ratio | 0.213 | 0.205 |

The verdict does not change.

## Rerun with no hole in the interbank rates (2027-01-01, #2764)

ALFRED kept no vintage of the OECD's interbank rates for months at a time. The store now dates each value in such a hole by the series' usual lag, which is an estimate. The old run read a stale rate where ALFRED kept no vintage: until 2018 for the euro, for months in 2013 and 2014 for the other currencies, and in 2022 and 2023 for the franc. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +0.03% | +0.39% |
| Sharpe ratio, net | −0.172 | −0.126 |
| Maximum drawdown | −46.2% | −35.6% |
| Deflated Sharpe ratio | 0.205 | 0.272 |

The verdict does not change.
