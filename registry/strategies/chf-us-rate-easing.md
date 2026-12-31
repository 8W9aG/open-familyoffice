# The Swiss franc against the dollar unless US money-market rates have risen

## In brief

- **Claim:** CHFUSD earns more for its risk unless US money-market rates rose over the last three months.
- **Rule:** Each month, hold CHFUSD unless the US three-month interbank rate is above its value three months before, else bills.
- **Result:** Sharpe +0.07 against CHFUSD's +0.05 from 2003 to 2026, with a drawdown of 22% against 34%; rejected.

## The claim

At the end of each month, hold CHFUSD (the Swiss franc, bought with US dollars) unless the US three-month interbank rate is higher than three monthly values before. Hold bills while it is higher. From the start of the data to now, this earns a higher Sharpe ratio than CHFUSD bought and held, with a smaller largest loss, and the edge stays after 2020.

## The mechanism

A rise of US short rates makes the dollar pay more against the franc, whose rates have been low for most of the sample. Investors who fund in francs and hold dollars earn more, so money flows to the dollar and the franc weakens. The Federal Reserve raises its rates in steps over many months, and the market does not price the whole path at the first step, so a rise that has begun tends to go on and to keep the dollar firm. When US rates fall or stay flat, the dollar's yield edge shrinks and the franc, a haven currency, tends to gain. The holders of francs who stay in through a US tightening cycle lose to the rule. The rule also avoids paying the negative carry of a long franc position while the US rate gap widens.

## The sources

- The dependency graph's build as of 2020-01-01 (`all-2020-01-01`) found the edge `fred/IR3TIB01USM156N -> yahoo-finance/CHFUSD=X`: lag 2, sign −1, Granger, monthly, q 1.6e-15. A rise of the US three-month rate predicts a lower CHFUSD return two months later. The draw suggested this edge. The build saw only the data up to 2020-01-01, so the span from 2020 is out of sample for the edge. The spec gives `source` with `published: 2020-01-01`, as `choose-next-experiment` says.
- The draw also suggested edges to CHFUSD from USDCHF and from FRED's DEXSZUS, each at lag 4 on daily data with a negative sign. These are the same price quoted the other way, so they say the pair reverts over a few days. They do not fit a monthly rule, and the rule does not use them.
- `efa-euro-rate-easing` (candidate) and `hyg-uk-rate-easing` (rejected) tested the same form of rule on other assets with other rates. This unit tests the form on a currency pair with the US rate, so it is a new family, not a revision.
- No ticker report covers CHFUSD. No paper is the source: the step from the edge to a rule is this thesis's own. This run is unattended, so no paper was searched for it.

## What the dependency graph says

The thesis rests on one edge, from the build of 2020-01-01: IR3TIB01USM156N predicts CHFUSD at a lag of two months with a negative sign. The thesis agrees with the sign. The rule reads the edge as the change of the rate over three monthly values, not one, so that it covers the two-month lag, and so that one month's noise does not move the book.

## The exact rule

- Ticker: CHFUSD. A held pair earns the Swiss three-month rate less the US one each day (the ticker's `rates`). Benchmark: CHFUSD bought and held (the default).
- Rebalance: monthly, on daily bars.
- Signal: `difference(series(fred.IR3TIB01USM156N), lag(series(fred.IR3TIB01USM156N), months)) > $zero`, with `months: 3` and `zero: 0`. Each value is read as it was public then.
- When the signal holds, hold bills. Else hold CHFUSD with the whole book.
- No parameter was tuned. Three months is the first whole span that covers the edge's lag of two, by the same step that `efa-euro-rate-easing` took from a lag of five to six months.

## The result expected, and what refutes it

Expected: a Sharpe ratio above CHFUSD's, with a smaller largest loss, because the rule steps out in 2004 to 2006 and 2022 to 2023, when the Fed raised its rate, and in 2017 to 2018. The rule may lose in 2022 if the franc fell before the monthly rate showed the rise, and in 2011, when the franc rose and then fell when the Swiss National Bank set a floor against the euro, while US rates were flat.

Refuted if the net Sharpe ratio is not above CHFUSD's, or if the largest loss is not smaller, or if the mean excess over CHFUSD after 2020-01-01 is not above zero.

## The test

`uv run python scripts/backtest.py chf-us-rate-easing`, on 2026-12-11. It ran on daily bars from 2003-10-02 to 2026-12-10 (6,030 bars), as the first trial of its family. The spec states the signal as `not (difference(...) > $zero)`, which holds CHFUSD when the rate is not higher than three monthly values before. This is the rule of the thesis, written as the condition to hold.

## The result

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.613 over 1 trial, below the level of 0.95. StepM does not reject a zero alpha at a family-wise error of 10%. The look-ahead oracle was caught. The mean excess over CHFUSD after costs and tax is about zero.

**Protocol version 8 (#2744).** From 2026-12-11, the verdict reads only the 1,806 days after the graph's build of 2020-01-01. The build saw every day before it. On that window, the deflated Sharpe ratio is 0.619 over 1 trial, below the level of 0.95. StepM does not reject a zero alpha. The mean excess after costs and tax is +0.0075% a day. The verdict is `rejected`. The numbers below are for the whole span, as a report.

| | The rule, net | CHFUSD bought and held |
| --- | --- | --- |
| Return a year | +2.0% | +1.7% |
| Volatility | 8.2% | 10.7% |
| Sharpe ratio | +0.06 | +0.04 |
| Max drawdown | −23.4% | −34.0% |

The rule held CHFUSD for 51% of the time, with a beta of 0.59 to it. Its costs took 3% of its Sharpe ratio before costs. In the market it earned no more than CHFUSD: the in-market excess is slightly below zero, and the exposure null's p-value is 0.42, so it does not qualify for the shared pool. The FF5 and momentum alpha is not distinct from zero (+0.006 ± 0.016).

By calendar year, the rule gained most where it held bills while the Fed raised rates and the franc fell: 2005 (+3.2% against −12.8%) and 2022 (+2.0% against −1.5%). It lost most where it held bills while the franc rose: 2003 to 2004, 2006 to 2008, 2010 and 2023 (+5.3% against +8.9%). The franc's largest moves came from Swiss events that the US rate cannot see: the floor against the euro in 2011, and its end on 2015-01-15, a rise of 19% in one day.

**After the source.** From 2020-01-01, the edge's out-of-sample span (1,806 bars), the harness's after-the-source check gives the rule a Sharpe ratio of +0.62 against CHFUSD's +0.20, with a positive mean excess (+0.008% a period). Before 2020 it is +0.19 against +0.21. So the edge held after the build that found it, but over one tightening cycle (2022 to 2023) and about seven years, which is too little to tell from luck.

**Did the thesis hold?** On its own three tests, yes, but only just: the net Sharpe ratio is above CHFUSD's by 0.02, the largest loss is smaller, and the mean excess after 2020-01-01 is above zero. The evidence is weak: both Sharpe ratios are near zero, the deflated Sharpe ratio is far below the level, and in the market the rule earns nothing over the pair. Most of the gain in risk comes from holding bills half of the time, which cuts volatility and drawdown, not from choosing better months. The harness rejects it.

## What it had to do without

- The OECD's monthly rate is an average over the month, and it is public a month later, so a Fed move shows in it a month or two late. The `wanted` entry asks for a daily rate.
- Yahoo's CHFUSD history starts in 2003, so the test covers only three Fed tightening cycles: 2004 to 2006, 2015 to 2018, and 2022 to 2023.
- The rule reads only the US rate, not the gap to the Swiss rate, so it cannot see Swiss National Bank moves.

## Literature issues

None. The thesis cites no paper, only the dependency graph's build as of 2020-01-01, and no web source was read in this unattended run.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.97% | +1.96% |
| Sharpe ratio, net | +0.063 | +0.062 |
| Maximum drawdown | -23.4% | -23.4% |
| Costs, of capital | 1.7% | 2.0% |
| Deflated Sharpe ratio | 0.621 | 0.620 |

The verdict does not change.
