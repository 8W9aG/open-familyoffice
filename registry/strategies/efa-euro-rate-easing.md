# Developed markets outside the US unless euro money-market rates have risen

## In brief

- **Claim:** EFA earns more for its risk unless euro-area money-market rates rose over the last six months.
- **Rule:** Each week, hold EFA unless the euro area's three-month interbank rate is above its value six months before, else bills.
- **Result:** Sharpe +0.41 against EFA's +0.32 from 2001 to 2026, with a drawdown of 34% against 61%; rejected.

## The claim

At the end of each week, hold EFA (the iShares MSCI EAFE ETF, of developed-market stocks outside North America), with its dividends reinvested, unless the euro area's three-month interbank rate is higher than six monthly values before. Hold bills while it is higher. From 2001 to now, this earns a higher Sharpe ratio than EFA bought and held, with a smaller largest loss, and the edge stays after 2020.

## The mechanism

Europe is about two thirds of EFA's weight. The euro area's three-month interbank rate follows the European Central Bank's rates, and it rises when the Bank tightens. A tightening raises the cost of credit to European firms and households, lowers the value of future earnings, and comes before a slower economy. The thesis is that EFA's price takes some months to show all of this. The OECD's monthly rate for a month is public in the month after, so the rule reads it with a delay. The holders who stay in EFA through a tightening cycle lose to the rule.

## The sources

- The dependency graph's build as of 2020-01-01 (`all-2020-01-01`) found the edge `fred/IR3TIB01EZM156N -> yahoo-finance/EFA`: lag 5, sign −1, Granger, monthly, q 1.5e-10. A rise of the euro-area rate predicts a lower EFA return five months later. The draw suggested this edge. The build saw only the data up to 2020-01-01, so the span from 2020 is out of sample for the edge. The spec gives `source` with `published: 2020-01-01`, as `choose-next-experiment` says.
- The same build also found edges to EFA from the UK's rate (`IR3TIB01GBM156N`, q 3.7e-06) and Norway's (`IR3TIB01NOM156N`, q 6.5e-08), each at lag 5 with a negative sign. The rule does not use them. They are signs of the same cycle, and the euro-area edge has the smallest q and the largest weight in EFA.
- `hyg-uk-rate-easing` (rejected) tested the same form of rule on HYG with the UK rate. It earned a higher Sharpe ratio than HYG, mostly by holding bills in 2022 and 2023, but one trial was not enough evidence. This unit tests the form on another asset and another edge, so it is a new family, not a revision.
- No ticker report covers EFA or IR3TIB01EZM156N. No paper is the source: the step from the edge to a rule is this thesis's own. This run is unattended, so no paper was searched for it.

## What the dependency graph says

The thesis rests on one edge, from the build of 2020-01-01: IR3TIB01EZM156N predicts EFA at a lag of five months with a negative sign. The thesis agrees with the sign. The rule reads the edge as the change of the rate over six monthly values, not as one month's change, so that it covers the five-month lag, and so that one month's noise does not move the book.

## The exact rule

- Ticker: EFA, with dividends reinvested. Benchmark: EFA bought and held (the default).
- Rebalance: weekly, on daily bars.
- Signal: `difference(series(fred.IR3TIB01EZM156N), lag(series(fred.IR3TIB01EZM156N), months)) > $zero`, with `months: 6` and `zero: 0`. Each value is read as it was public then.
- When the signal holds, hold bills. Else hold EFA with the whole book.
- No parameter was tuned. Six months is the first span of whole half-years that covers the edge's lag of five, and it is the value that `hyg-uk-rate-easing` used.

## The result expected, and what refutes it

Expected: a Sharpe ratio above EFA's from 2001, with a smaller largest loss, because the rule steps out in 2005 to 2008, when the ECB raised its rate from 2% to 4.25%, and in 2022 and 2023, when it raised its rate from −0.5% to 4%. The rule may lose in 2023, when EFA rose while the rate still rose, and in 2009, when the rate fell fast but the rule only went back in after the fall.

Refuted if the net Sharpe ratio is not above EFA's, or if the largest loss is not smaller, or if the mean excess over EFA after 2020-01-01 is not above zero.

## The test

`uv run python scripts/backtest.py efa-euro-rate-easing`, on 2026-12-11. It ran on daily bars from 2001-09-05 to 2026-12-10 (6,354 bars), as the first trial of its family. The spec states the signal as `not (difference(...) > $zero)`, which holds EFA when the rate is not higher than six monthly values before. This is the rule of the thesis, written as the condition to hold.

## The result

**Verdict under protocol version 7: `candidate`.** The deflated Sharpe ratio was 0.963 over 1 trial, above the level of 0.95. StepM rejects a zero alpha at a family-wise error of 10%. The look-ahead oracle was caught. The mean excess over EFA after costs and tax is below zero (−0.007% a period), so that check fails, but it does not set the label.

**Protocol version 8 (#2744).** From 2026-12-11, the verdict reads only the 1,746 days after the graph's build of 2020-01-01. The build saw every day before it. On that window, the deflated Sharpe ratio is 0.654 over 1 trial, below the level of 0.95. StepM does not reject a zero alpha. The mean excess after costs and tax is -0.0238% a day. The verdict is `rejected`. The numbers below are for the whole span, as a report.

| | The rule, net | EFA bought and held |
| --- | --- | --- |
| Return a year | +5.8% | +5.9% |
| Volatility | 13.2% | 20.7% |
| Sharpe ratio | +0.36 | +0.30 |
| Max drawdown | −33.9% | −61.4% |

The rule was in EFA for 40% of the time, with a beta of 0.40 to it. Its costs took 3% of its Sharpe ratio before costs. In the market, it earned no more than EFA: the in-market excess over EFA is slightly below zero, and the exposure null's p-value is 0.126, so it does not qualify for the shared pool. The FF5 and momentum alpha is not distinct from zero (+0.007 ± 0.021). So the higher Sharpe ratio comes from holding EFA for only part of the time and from stepping out of 2008, not from choosing better weeks inside the market.

**After the source.** From 2020-01-01, the edge's out-of-sample span (1,745 bars), the rule's Sharpe ratio is +0.35 against EFA's +0.48, with a mean excess of −0.016% a period. Before 2020 it is +0.56 against +0.35. The edge did not hold after the build that found it. The rule held EFA in the first months of 2022 and lost 10% that year, because the monthly rate showed the ECB's tightening only from the spring. It then held bills through 2023, while EFA rose, and through most of 2026.

**Did the thesis hold?** Not in full. The net Sharpe ratio is above EFA's, and the largest loss is much smaller, so two of its three tests pass. The third fails: the mean excess over EFA after 2020-01-01 is below zero. So the thesis is refuted by its own test. Protocol version 7 labelled the unit a candidate on its whole history, and version 8 rejects it on the window after 2020-01-01. Most of the gain is before 2020, when the build saw the data, and comes from the years 2006 to 2008, when the rule held bills while the ECB tightened and then while the crisis began. From 2014 to 2018 the rule also held bills for almost all of the time: the rate was near or below zero, and a rise of a few hundredths of a percent over six months was enough to keep the rule out. A threshold above zero might stop this, but it would be a second trial, fitted after this test. The largest loss, from 2020-01-17 to 2020-03-23, came while the rule held EFA: the euro rate was flat and negative before Covid, so the rule could not see that crash.

## What it had to do without

- The OECD's monthly rate is an average over the month, and it is public a month later, so a change shows up in it later than in a daily rate. The `wanted` entry asks for the ECB's daily rates.
- EFA starts in 2001, so the test covers only three ECB tightening cycles: 2005 to 2008, 2011, and 2022 to 2023.
- The UK's and Norway's edges to EFA were not used, so that the test is of one edge.

## Literature issues

None. The thesis cites no paper, only the dependency graph's build as of 2020-01-01, and no web source was read in this unattended run.

## Rerun with no hole in the interbank rates (2027-01-01, #2764)

ALFRED kept no vintage of the OECD's interbank rates for months at a time. The store now dates each value in such a hole by the series' usual lag, which is an estimate. The rule now holds EFA from 2014-07 to 2017-11, where the stale rate kept it in bills. In 2014 to 2017 it returns +8.8% against EFA's +15.7%, where it returned +1.3%. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +5.76% | +6.22% |
| Sharpe ratio, net | +0.399 | +0.407 |
| Maximum drawdown | −33.9% | −33.9% |
| Deflated Sharpe ratio | 0.385 | 0.385 |

The verdict does not change.
