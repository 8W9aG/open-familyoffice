# Base metals unless Danish money-market rates have risen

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
