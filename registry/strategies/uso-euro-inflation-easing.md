# Crude oil while euro-area inflation is not speeding up

Draw `draw-1212071814`: an explore draw for a monthly strategy in the commodities market. This thesis was written before any test.

## The claim

At the start of each month, hold USO (the United States Oil Fund, front-month WTI crude oil futures) when the euro area's 12-month inflation rate is not above its rate five months before. Hold bills otherwise. This earns a higher Sharpe ratio than USO bought and held, and the edge stays after 2020-01-01.

## The mechanism

Two effects point the same way.

- **Demand.** The euro area imports almost all of its crude oil. When its inflation speeds up, the European Central Bank tightens, and real incomes fall, so the demand for oil slows some months later.
- **Reversal.** Energy is a large part of the HICP, so inflation that speeds up often shows a rise in oil that has already happened. A rise in front-month crude tends to reverse in part, as supply answers the price. The rule steps out after a rise has fed through to consumer prices.

The holders who buy crude after a rise that is already in the consumer prices lose to the rule. The euro HICP for a month is published in the middle of the next month, so the thesis is that the crude market takes more than that to price its news.

## The sources

- The dependency graph's build as of 2020-01-01 (`all-2020-01-01`) found the edge `fred/CP0000EZ19M086NEST -> yahoo-finance/USO`: lag 5, sign −1, Granger, monthly, q 3.2e-09. A rise of the euro-area HICP predicts a lower USO return five months later. The draw suggested this edge. The build saw only the data up to 2020-01-01, so the span from 2020 is out of sample for the edge. The spec gives `source` with `published: 2020-01-01`, as `choose-next-experiment` says. The same build found the edge to DBE, the energy fund, with the same lag and sign (q 1.3e-07).
- No ticker report covers USO or the HICP. No paper is the source: the step from the edge to a rule is this thesis's own.

## What the dependency graph says

The thesis rests on one edge, from the build of 2020-01-01: the euro-area HICP predicts USO at a lag of five months with a negative sign. The thesis agrees with the sign. The series is not seasonally adjusted, so the rule reads the 12-month rate, which has no seasonal part, and compares it with the rate five months before, the edge's lag. So it asks whether inflation sped up over the last five months.

## The exact rule

- Ticker: USO. Benchmark: USO bought and held (the default).
- Rebalance: monthly, on daily bars.
- Signal: `return(series(fred.CP0000EZ19M086NEST), year) <= lag(return(series(fred.CP0000EZ19M086NEST), year), months)`, with `year: 12` and `months: 5`. The HICP's rise over its last twelve monthly values is not above that rise as it was five values before. Each value is read as it was public then.
- When the signal holds, hold USO with the whole book. Else hold bills.
- No parameter was tuned. Twelve months is the usual window for an inflation rate, and five is the edge's lag.

## The result expected, and what refutes it

Expected: a Sharpe ratio above USO's over the whole span, with a smaller largest loss, because the rule steps out of crude when euro inflation speeds up, as in 2008 and 2022.

Refuted if the net Sharpe ratio is not above USO's, or if the mean excess over USO after 2020-01-01 is not above zero.
