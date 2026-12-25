# High-yield bonds in the 24 hours before each FOMC statement

## In brief

- **Claim:** High-yield bonds rise in the 24 hours before each scheduled FOMC statement, as stocks do.
- **Rule:** Hold HYG from 24 hours before each scheduled FOMC statement to 2 hours before it, else bills.
- **Result:** +1.9% a year against bills' +1.6% from 2007 to 2026, Sharpe +0.24, with a drawdown of 4.1%; rejected.

## The claim

High-yield bonds rise in the hours before each scheduled FOMC statement, as stocks do. So holding `HYG` from about 24 hours before each statement to two hours before it, and three-month Treasury bills at all other times, earns more than bills.

## The mechanism

Lucca and Moench (2015) find that the S&P 500 rose about 49 bp on average in the 24 hours before each scheduled FOMC statement from 1994 to 2011, and that Treasuries and money-market futures show no such drift. The drift is therefore in the price of risk, not in the level of interest rates. A high-yield bond is part a Treasury and part a short put on the firm, so its price carries an equity-like premium for default risk. If the pre-FOMC drift is a fall in that price of risk before the uncertainty about the decision resolves, then the credit part of `HYG` must rise too, in proportion to its equity beta. The Treasury part must show no drift, as the paper found.

Who loses: the investors who sell risk, or hedge it, before the statement and buy it back after it. That is the same counterparty as in the equity drift.

The equity beta of `HYG` is small. `docs/tickers/BAMLH0A0HYM2.md`, section 4, gives a beta of the high-yield spread on SPY of −4.54 bp of spread for each 1% of SPY. With a spread duration of about 4, that is about 0.18% of price for each 1% of SPY. So the drift in `HYG` is expected to be a small part of the drift in SPY: about 9 bp a window at the paper's 49 bp, and about 2 bp a window at the weaker drift after 2011 that `docs/literature/pre-fomc-drift.md` reports. The cost of a window is a round trip, which is 1 bp at `HYG`'s quoted spread since 2024 and more under the range estimate before 2024. So the claim can fail on costs alone.

## The sources

- Lucca, D. O. and Moench, E. (2015). The pre-FOMC announcement drift. *Journal of Finance* 70(1), 329–371. Reviewed in `docs/literature/pre-fomc-drift.md`. The intraday sample ends in March 2011 (`sample_end: 2011-03-31`), and the paper was published in 2015. The paper tests stocks, Treasuries and money-market futures, not corporate credit, so a drift in `HYG` is a further claim that the paper does not make.
- The window copies `pre-fomc-drift-hourly`, which holds SPY in the same 24-hour window on Alpha Vantage's hourly bars. I knew before this test that that unit has the verdict `paper trade`. That knowledge chose the window. It did not choose the asset, which the draw (bonds, hourly) chose. No parameter is searched here.

## What the dependency graph says

`HYG` has no ticker report. The draw's suggested edges into `HYG` (from `VWEHX` at a lag of 5 days, and from the UK three-month rate at a lag of 5 months, both in the graph as of 2020-01-01) are daily and monthly, and they say nothing about the hours before a statement. The report on the high-yield spread (`docs/tickers/BAMLH0A0HYM2.md`, section 4) finds no usable edge in the latest build. This rule uses no edge.

## The exact rule

- Ticker: `HYG`, on Alpha Vantage's hourly bars (`alpha-vantage-intraday`), from 2007.
- Horizon: hourly. Benchmark: cash (`DTB3`).
- Event dates: `macro-calendar`, `fomc.statement`, scheduled statements only, known from 1 January of each year.
- Parameters: `lead_hours: 24`, `cutoff_hours: 2`.
- In the market when the next scheduled statement is at most 24 hours ahead and more than 2 hours ahead: `before(24) and not before(2)`. On a 14:00 statement that holds `HYG` from the 15:30 bar the day before to the close of the 12:30 bar on the day.
- Long only, all of the book in `HYG` when in the market, bills otherwise.

## The result expected, and what refutes it

Expected: a small positive excess over bills before costs, about 9 bp a window before 2011 and less after it, so a net return a little above bills, with a low drawdown because the book is in `HYG` for only about 3% of the hours.

Refuted if any of these holds:

1. The net return is not above bills, or the net Sharpe ratio is not above zero.
2. The deflated Sharpe ratio or the other checks of the harness fail.
3. The excess over bills after the source's date (2011-03-31) is not positive.

## The test and the result

The harness ran the spec with `scripts/backtest.py hyg-pre-fomc-hourly` on 34,552 hourly bars from 2007-04-11 to 2026-12-16. The record is `backtests/hyg-pre-fomc-hourly.json`. The rule held `HYG` in 157 windows, 802 bars, which is 2.3% of the bars.

| Metric | `hyg-pre-fomc-hourly`, net | Bills (`DTB3`) |
| --- | --- | --- |
| Total return | +49.0% | +36.1% |
| Return a year | +2.0% | +1.6% |
| Volatility | 1.6% | 0.2% |
| Sharpe ratio | +0.32 | — |
| Largest drawdown | 3.8% | 0.0% |

**Verdict: `rejected`.** These checks failed:

- **Deflated Sharpe ratio:** 0.922 against the level of 0.95, over 1 trial.
- **Excess after costs and tax:** after UK tax, its mean excess over the benchmark (cash) is −0.000001 a period. The return before tax is above that of bills, but the tax on the gains takes more than the difference.

These checks passed: the look-ahead oracle, StepM on alpha at a family-wise error of 10%, the largest drawdown, and the position. Costs take 21% of the Sharpe ratio before costs, within the limit of a third. The return in the market is +0.018% a bar, at the 88th percentile of random timing with the same exposure (p = 0.12). So it is not a pool candidate.

**The windows, net of costs, over bills.** I computed these from the record's net series and its trades. They are my own figures, not a check of the harness.

| Span | Windows | Mean excess a window | t | Share of windows above bills |
| --- | ---: | ---: | ---: | ---: |
| 2007 to 2026 | 157 | +9.1 bp | 2.08 | 53% |
| To 2011-03-31 (the paper's sample) | 32 | +10.5 bp | 0.61 | 56% |
| After 2011-03-31 | 125 | +8.8 bp | 2.61 | 52% |
| From 2024 (quoted spread of 1 bp) | 24 | +2.2 bp | 0.56 | 46% |

**Did the thesis hold?** In part. The size of the drift is as the thesis expected: about 9 bp a window, which is the paper's 49 bp in SPY scaled by the equity beta of the high-yield spread. Against the thesis, the drift did not become smaller after the paper's sample until 2024: it was +8.8 bp a window after 2011-03-31, with a t of 2.61. So the `after the source` check passes: the mean excess a period is +0.0000028 after the split and +0.0000024 before it. Of the three refutations, the first did not occur (the net return is above bills, and the Sharpe ratio is above zero), and the third did not occur (the excess after 2011 is positive). The second did occur: the deflated Sharpe ratio and the excess after tax fail. The book is in the market for only 2.3% of the hours, so a drift of 9 bp a window gives only about 1.4% a year before tax. That is too small an edge for one trial to clear the deflated Sharpe ratio over 19 years. A half of the windows lose, and a few large windows give most of the mean.

## What it had to do without

- **The paper's window.** The hourly bars start at 9:30 and are public an hour after they start, so the window runs from the 15:30 bar on the day before to the close of the 12:30 bar on the day. The paper's window is from 14:00 on the day before to 13:45 on the day.
- **Quoted spreads before 2024.** Before 2024 the harness estimates `HYG`'s spread from the range of its bars, which is likely more than the true quoted spread. With a 1 bp spread at all times, the cost of a window would be smaller. Since 2024 the drift is only +2.2 bp a window, so the true spreads would not change the verdict for recent years.
- **The credit part alone.** `HYG` holds both Treasury duration and credit. The paper finds no drift in Treasuries, so the drift here is likely in the credit part. A pure credit index would test that directly.

## Data that would make it better

Under `wanted` in the spec: `HYG`'s quoted spreads before 2024, and intraday prices of the CDX high-yield index.

## Literature issues

None. The only source, Lucca and Moench (2015), has its review in `docs/literature/pre-fomc-drift.md`.
