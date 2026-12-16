# S&P 500 each week unless Danish money-market rates have risen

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
