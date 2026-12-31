# Base metals unless Danish money-market rates have risen

## In brief

- **Claim:** DBB earns more for its risk unless Danish money-market rates rose over the last three months.
- **Rule:** Each month, hold DBB unless Denmark's three-month interbank rate is above its value three months before, else bills.
- **Result:** Sharpe +0.41 against DBB's +0.09 from 2007 to 2026, with a drawdown of 37% against 61%; candidate.

## The claim

At the end of each month, hold DBB (the Invesco DB Base Metals Fund, of aluminium, zinc and copper futures) unless Denmark's three-month interbank rate is higher than three monthly values before. Hold bills while it is higher. From 2007 to now, this earns a higher Sharpe ratio than DBB bought and held, with a smaller largest loss, and the edge stays after 2020.

## The mechanism

The Danish krone is pegged to the euro, so Danmarks Nationalbank moves its rates with the European Central Bank's, and Denmark's three-month interbank rate is a close sign of the euro area's money-market rate. A rise of that rate is a tightening in Europe, one of the largest users of industrial metals. A tightening raises the cost of credit and of holding inventory, and it comes before slower industrial output, so demand for base metals falls after it. The thesis is that the futures prices of base metals take some months to show this. The OECD's rate for a month is public in the month after, so the rule reads it with a delay. The holders who stay long base metals through a European tightening lose to the rule.

## The sources

- The dependency graph's build as of 2020-01-01 (`all-2020-01-01`) found the edge `fred/IR3TIB01DKM156N -> yahoo-finance/DBB`: lag 3, sign −1, Granger, monthly, q 2.1e-10. A rise of the Danish rate predicts a lower DBB return three months later. The draw suggested this edge. The build saw only the data up to 2020-01-01, so the span from 2020 is out of sample for the edge. The spec gives `source` with `published: 2020-01-01`, as `choose-next-experiment` says.
- `efa-euro-rate-easing` (rejected) tested the same form of rule on EFA with the euro area's rate, and `hyg-uk-rate-easing` (rejected) on HYG with the UK's rate. This unit tests the form on another market, another asset and another edge, so it is a new family, not a revision.
- No ticker report covers DBB or IR3TIB01DKM156N. No paper is the source: the step from the edge to a rule is this thesis's own. This run is unattended, so no paper was searched for it.

## What the dependency graph says

The thesis rests on one edge, from the build of 2020-01-01: IR3TIB01DKM156N predicts DBB at a lag of three months with a negative sign. The thesis agrees with the sign. The rule reads the edge as the change of the rate over three monthly values, not as one month's change, so that it covers the three-month lag, and so that one month's noise does not move the book. The draw also suggested an edge from EZA to DBB (lag 1 day, sign +1); the rule does not use it.

## The exact rule

- Ticker: DBB. Benchmark: DBB bought and held (the default).
- Rebalance: monthly, on daily bars.
- Signal: `difference(series(fred.IR3TIB01DKM156N), lag(series(fred.IR3TIB01DKM156N), months)) > $zero`, with `months: 3` and `zero: 0`. Each value is read as it was public then.
- When the signal holds, hold bills. Else hold DBB with the whole book.
- No parameter was tuned. Three months is the span equal to the edge's lag, the first whole quarter that covers it.

## The result expected, and what refutes it

Expected: a Sharpe ratio above DBB's from 2007, with a smaller largest loss, because the rule steps out in 2007 and 2008, when the ECB raised its rate to 4.25% before the fall of metals in late 2008, in 2011, when the ECB raised its rate twice before metals fell, and from mid-2022, when the ECB raised its rate from −0.5% to 4% while metals fell. The rule may lose in early 2022, when metals fell before rates rose, and in 2009, when it goes back in only after the rate has fallen.

Refuted if the net Sharpe ratio is not above DBB's, or if the largest loss is not smaller, or if the mean excess over DBB after 2020-01-01 is not above zero.

## The test

`uv run python scripts/backtest.py dbb-danish-rate-easing`, on 2026-12-12, and again under protocol version 9 (#2745, Sharpe ratios annualised with Lo's η(q)) after main was merged in. It ran on daily bars from 2007-02-02 to 2026-12-11 (4,997 bars), as the first trial of its family. The spec states the signal as `not (difference(...) > $zero)`, which holds DBB when the rate is not higher than three monthly values before. This is the rule of the thesis, written as the condition to hold. DBB's distributions are reinvested.

## The result

**Verdict under protocol version 9: `candidate`.** The DSR, StepM and the excess check read only the 1,746 days after the graph's build of 2020-01-01 (#2744). On that window, the deflated Sharpe ratio is 0.981 over 1 trial, above the level of 0.95, and StepM rejects a zero alpha at a family-wise error of 10%. The look-ahead oracle was caught. The mean excess over DBB after costs and UK tax is slightly below zero (−0.0009% a day), so that check fails, but it does not set the label.

| | The rule, net | DBB bought and held |
| --- | --- | --- |
| Return a year | +7.0% | +1.0% |
| Volatility | 15.8% | 22.6% |
| Sharpe ratio | +0.44 | +0.09 |
| Max drawdown | −31.5% | −60.6% |

**After the source.** Before 2020-01-01, the Sharpe ratio was +0.36 against DBB's +0.02. After it, the Sharpe ratio was +1.04 against DBB's +0.49, with a mean excess before tax of +0.011% a day. So the edge held after the build that found it.

The rule was in DBB for 56% of the time, with a beta of 0.49 to it. Its costs took 7% of its Sharpe ratio before costs. In the market, its return was +0.047% a day, its in-market PSR 0.977, and the exposure null's p-value 0.016, so it qualifies for the shared pool. The FF5 and momentum alpha is +0.047 ± 0.032, not distinct from zero at two standard errors.

**Did the thesis hold?** Yes on its three tests: the Sharpe ratio is above DBB's, the largest loss is about half of DBB's, and the mean excess after 2020 is above zero before tax. The rule was out of DBB from June 2008 to February 2009, from April 2022 to February 2024 and from November 2025, as expected. Two cautions:

- It was also out from January to September 2020, so it missed the Covid crash. That exit came from a drift of the interbank rate from −0.45% in September 2019 to −0.40% in December 2019, which was not a tightening. The Nationalbank's rise of its rate in March 2020, to defend the krone in the Covid sell-off, and the spike of the interbank rate to −0.12% in April then kept the rule out. Part of the edge after 2020 is luck of this kind.
- Most of the gain over DBB comes from holding bills while DBB fell, not from a better return in the market: the in-market excess over DBB is slightly below zero. The competitor check fails too: the rule earned less than GLD bought and held.

## What it had to do without

- FRED's OECD rate is a monthly average, public about a month later, so the rule reads a tightening late. `wanted` asks for the Nationalbank's daily rates.
- DBB starts in 2007, so the sample has four European tightening cycles at most (2007–2008, 2011, 2022–2023, and the krone defence of 2020).
- The rule reads Denmark's rate as a sign of the euro area's. The edge from the euro area's own rate to DBB was not tested, and a test of it would be a new trial.

## Literature issues opened

None. The source is the dependency graph, not a paper, and this unattended run did not search for one.

## Note, 2026-12-14: protocol version 11

From 2026-12-14 (#2948), the check "excess after costs and tax" reads the Sharpe ratio over the bills, after costs and tax, less the benchmark's. It read the mean excess return before. On the rerun, the rule's Sharpe ratio beats its benchmark's by 0.0081 a period, and its mean excess is -0.000009 a period. The returns are the same as before, apart from new data at the end. The verdict moves from "candidate" to "paper trade".

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBB`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 5 bp. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Return a year, net | +6.71% | +6.73% |
| Sharpe ratio, net | +0.417 | +0.419 |
| Maximum drawdown | -32.4% | -32.4% |
| Costs, of capital | 26.6% | 25.5% |
| Deflated Sharpe ratio | 0.979 | 0.979 |

The verdict does not change.
