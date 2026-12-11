# Developed markets outside the US unless euro money-market rates have risen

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
