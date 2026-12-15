# Developed markets outside the US unless Norway's money-market rates have risen

## The claim

At the end of each quarter, hold EFA (the iShares MSCI EAFE ETF, of developed-market stocks outside North America), with its dividends reinvested, unless Norway's three-month interbank rate is higher than six monthly values before. Hold bills while it is higher. From 2001 to now, this earns a higher Sharpe ratio than EFA bought and held, with a smaller largest loss, and the edge stays after 2020.

## The mechanism

Norway is a small open economy whose central bank, Norges Bank, sets its rate on oil prices, global demand and imported inflation. Its three-month interbank rate (NIBOR) rises when global growth and prices run hot, and it often moves before the larger central banks do. The thesis is that a rise in it marks a global tightening cycle. Such a cycle raises the cost of credit, lowers the value of future earnings and comes before slower growth in the economies that make up EFA. EFA's price takes some months to show this. The OECD's monthly rate for a month is public in the month after, so the rule reads it with a delay. The holders who stay in EFA through a tightening cycle lose to the rule.

This is also a test of a weakness found in `efa-euro-rate-easing`. There, the euro rate was near or below zero from 2014 to 2018, and rises of a few hundredths of a percent kept the rule in bills for almost all of those years. Norway's rate stayed above zero for all but a short time in 2020 and 2021, so a rise in it is less often noise around zero.

## The sources

- The dependency graph's build as of 2020-01-01 (`all-2020-01-01`) found the edge `fred/IR3TIB01NOM156N -> yahoo-finance/EFA`: lag 5, sign −1, Granger, monthly, q 6.5e-08. A rise of Norway's rate predicts a lower EFA return five months later. The draw `draw-1215222928` suggested this edge first. The build saw only the data up to 2020-01-01, so the span from 2020 is out of sample for the edge. The spec gives `source` with `published: 2020-01-01`, as `choose-next-experiment` says.
- `efa-euro-rate-easing` (rejected) tested the same form of rule on EFA with the euro-area rate. It names the Norway edge and did not use it. This unit holds the same asset with the same form of rule and another edge of the same cycle, so it is a trial in that unit's family (`family: efa-euro-rate-easing`), as `hyg-euro-rate-easing` is in `hyg-uk-rate-easing`'s.
- No ticker report covers EFA or IR3TIB01NOM156N. No paper is the source: the step from the edge to a rule is this thesis's own. This run is unattended, so no paper was searched for it.

## What the dependency graph says

The thesis rests on one edge, from the build of 2020-01-01: IR3TIB01NOM156N predicts EFA at a lag of five months with a negative sign. The same build found edges from Norway's rate to IVV (q 1.3e-04) and from the UK's rate to EFA (q 3.7e-06), each with a negative sign. The thesis agrees with the sign of the edge it uses, and uses no other edge. The rule reads the edge as the change of the rate over six monthly values, not as one month's change, so that it covers the five-month lag, and so that one month's noise does not move the book.

## The exact rule

- Ticker: EFA, with dividends reinvested. Benchmark: EFA bought and held (the default).
- Rebalance: quarterly, on daily bars.
- Signal: `difference(series(fred.IR3TIB01NOM156N), lag(series(fred.IR3TIB01NOM156N), months)) > $zero`, with `months: 6` and `zero: 0`. Each value is read as it was public then.
- When the signal holds, hold bills. Else hold EFA with the whole book.
- No parameter was tuned. Six months is the value that `efa-euro-rate-easing` and `hyg-uk-rate-easing` used. The quarterly rebalance is the draw's horizon.

## The result expected, and what refutes it

Expected: a Sharpe ratio above EFA's from 2001, with a smaller largest loss, because the rule steps out in 2005 to 2008, when Norges Bank raised its rate from 1.75% to 5.75%, and in 2022 and 2023, when it raised its rate from 0% to 4.5%. The rule may lose in 2010 and 2011, when Norway raised its rate while EFA rose, and in 2023, when EFA rose while the rate still rose. A quarterly rebalance reacts later than a weekly one, so the rule may hold EFA longer into a fall.

Refuted if the net Sharpe ratio is not above EFA's, or if the largest loss is not smaller, or if the mean excess over EFA after 2020-01-01 is not above zero.
