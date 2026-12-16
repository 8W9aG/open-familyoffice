# S&P 500 each week unless Danish money-market rates have risen

## In brief

- **Claim:** IVV earns more for its risk unless Danish money-market rates rose over the last three months.
- **Rule:** Each week, hold IVV unless Denmark's three-month interbank rate is above its value three months before, else bills.
- **Result:** Sharpe +0.54 against IVV's +0.43 from 2000 to 2026, with a drawdown of 29% against 55%; candidate.

## The claim

At the end of each week, hold IVV (the iShares Core S&P 500 ETF), with its dividends reinvested, unless Denmark's three-month interbank rate is higher than three monthly values before. Hold bills while it is higher. From 2001 to now, this earns a higher Sharpe ratio than IVV bought and held, with a smaller largest loss, and the edge stays after 2020.

## The mechanism

The Danish krone is pegged to the euro, so Danmarks Nationalbank moves its rates with the European Central Bank's. Denmark's three-month interbank rate is therefore a close sign of the euro area's money-market rate, and the ECB has often tightened at the same time as the Federal Reserve. A rise of that rate is a tightening of global money: it raises the discount rate on equity cash flows and the cost of credit, and it comes before slower growth in Europe, where S&P 500 companies earn part of their sales. The thesis is that US stocks take some months to show this. The OECD's rate for a month is public in the month after, so the rule reads it with a delay. The holders who stay long US stocks through a tightening lose to the rule.

## The sources

- The dependency graph's build as of 2020-01-01 (`all-2020-01-01`) found the edge `fred/IR3TIB01DKM156N -> yahoo-finance/IVV`: lag 3, sign −1, Granger, monthly, q 4.2e-05. A rise of the Danish rate predicts a lower IVV return three months later. The draw suggested this edge. The build saw only the data up to 2020-01-01, so the span from 2020 is out of sample for the edge. The spec gives `source` with `published: 2020-01-01`, as `choose-next-experiment` says.
- `dbb-danish-rate-easing` (paper trade) tested the same form of rule on DBB, monthly, and `efa-norway-rate-easing` (rejected) on EFA, quarterly. This unit tests the form on another asset, another edge and another horizon, so it is a new family, not a revision.
- No ticker report covers IVV or IR3TIB01DKM156N. No paper is the source: the step from the edge to a rule is this thesis's own. This run is unattended, so no paper was searched for it.

## What the dependency graph says

The thesis rests on one edge, from the build of 2020-01-01: IR3TIB01DKM156N predicts IVV at a lag of three months with a negative sign. The thesis agrees with the sign. The rule reads the edge as the change of the rate over three monthly values, so that it covers the three-month lag and one month's noise does not move the book. The draw also suggested an edge from Norway's rate to IVV (lag 5, sign −1); the rule does not use it.

## The exact rule

- Ticker: IVV, dividends reinvested. Benchmark: IVV bought and held (the default).
- Rebalance: weekly, on daily bars. The draw's horizon is weekly; the signal moves only once a month, so a weekly rebalance acts on a new reading within a week of its release.
- Signal: `difference(series(fred.IR3TIB01DKM156N), lag(series(fred.IR3TIB01DKM156N), months)) > $zero`, with `months: 3` and `zero: 0`. Each value is read as it was public then.
- When the signal holds, hold bills. Else hold IVV with the whole book.
- No parameter was tuned. Three months is the span equal to the edge's lag, the same value as in `dbb-danish-rate-easing`.

## The result expected, and what refutes it

Expected: a Sharpe ratio above IVV's, with a smaller largest loss, because the rule steps out in 2005–2008, when the ECB raised its rate to 4.25% before the fall of 2008, in 2011, when the ECB raised its rate twice before the summer's fall, and from 2022, when the ECB raised its rate from −0.5% to 4% while stocks fell. The rule will lose in 2006–2007 and in 2023, when stocks rose while rates rose, and it may lose in 2020, when the krone defence raised the Danish rate.

Refuted if the net Sharpe ratio is not above IVV's, or if the largest loss is not smaller, or if the excess over IVV after 2020-01-01 is not above zero.

## The test

`uv run python scripts/backtest.py ivv-danish-rate-easing-weekly`, on 2026-12-17. It ran on daily bars from 2000-05-23 to 2026-12-15 (6,681 bars), rebalanced weekly, as the first trial of its family. The spec states the signal as `not (difference(...) > $zero)`, which holds IVV when the rate is not higher than three monthly values before. This is the rule of the thesis, written as the condition to hold. IVV's dividends are reinvested.

## The result

**Verdict: `candidate`.** The DSR, StepM and the excess check read only the 1,748 days after the graph's build of 2020-01-01 (#2744). On that window, the deflated Sharpe ratio is 0.965 over 1 trial, above the level of 0.95. StepM does not reject a zero alpha at a family-wise error of 10%. The look-ahead oracle was caught. The check "excess after costs and tax" fails: the rule's Sharpe ratio over bills is below IVV's by 0.0054 a period after costs and UK tax.

| | The rule, net | IVV bought and held |
| --- | --- | --- |
| Return a year | +7.9% | +7.8% |
| Volatility | 12.5% | 19.0% |
| Sharpe ratio | +0.54 | +0.43 |
| Max drawdown | −29.4% | −55.4% |

**After the source.** Before 2020-01-01, the Sharpe ratio was +0.63 against IVV's +0.44. After it, the Sharpe ratio was +0.97 against IVV's +0.82, but the mean excess over IVV before tax was −0.016% a day. The rule held IVV for only part of the strong years after 2020, so it earned less than IVV while it carried less risk.

The rule was in IVV for 56% of the time, with a beta of 0.43 to it. Its costs took almost none of its Sharpe ratio. In the market, its return was the same as IVV's (in-market excess −0.0001% a day), so the rule adds nothing while it holds IVV: all its edge is in when it is out. The exposure null's p-value is 0.089, above 0.05, so it does not qualify for the shared pool. The FF5 and momentum alpha is +0.032 ± 0.018, not distinct from zero at two standard errors.

**Did the thesis hold?** In part. The Sharpe ratio is above IVV's, and the largest loss is about half of IVV's, so the first two tests hold. The third fails: after 2020-01-01, the mean excess over IVV is below zero, and the excess check after costs and tax fails on that window. The rule was out of IVV from October 2005 to February 2008 and from May 2008 to January 2009, from November 2010 to October 2011, and from March 2022 to January 2024, as expected. So it missed the falls of 2008, 2011 and 2022, and it also missed the rises of 2006–2007 and 2023. Two cautions:

- It was out from December 2019 to August 2020. That exit came from a drift of the interbank rate in late 2019, and the krone defence of March 2020 kept it out. It missed the Covid crash, but also most of the recovery after it.
- It has been out since October 2025.

## What it had to do without

- FRED's OECD rate is a monthly average, public about a month later, so the rule reads a tightening late. `wanted` asks for the Nationalbank's daily rates.
- The rule reads Denmark's rate as a sign of the euro area's, and of global money. The edges from Norway's rate (lag 5) and from the US rate to IVV were not tested, and a test of either would be a new trial.

## Literature issues opened

None. The source is the dependency graph, not a paper, and this unattended run did not search for one.
