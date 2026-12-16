## The claim

At the start of each month, hold DBE (the Invesco DB Energy Fund: WTI and Brent crude, heating oil, RBOB gasoline and natural gas futures) unless the euro area's 12-month inflation rate rose in the month five months before. Hold bills otherwise. This earns a higher Sharpe ratio than DBE bought and held, and the edge stays after 2020-01-01.

## The mechanism

Two effects point the same way.

- **Reversal.** Energy is a large part of the euro-area HICP, so a month in which inflation speeds up often shows a rise in energy prices that has already happened. A rise in front-month energy futures tends to reverse in part some months later, as supply and storage answer the price. The rule steps out of energy for the month that the edge points at.
- **Demand.** The euro area imports most of its oil and gas. When its inflation speeds up, the European Central Bank tightens and real incomes fall, so the demand for energy slows some months later.

The holders who buy energy after a rise that is already in the consumer prices lose to the rule. The euro HICP for a month is public in the middle of the next month, so the thesis is that the energy market takes more than that to price its news.

## The sources

- The dependency graph's build as of 2020-01-01 (`all-2020-01-01`) found the edge `fred/CP0000EZ19M086NEST -> yahoo-finance/DBE`: lag 5, sign −1, Granger, monthly, q 1.3e-07. The draw (`draw-1216043555`) suggested this edge. The build saw only the data up to 2020-01-01, so the span from 2020 is out of sample for the edge. The spec gives `source` with `published: 2020-01-01`, as `choose-next-experiment` says.
- The graph's Granger test reads each member's change from one month to the next, in economic time: the HICP's value for a month, as first published, sits at that month (`open_familyoffice/graphs.py`, `changes`). Each test is one lag at a time. So the edge says: the HICP's one-month log change in month t − 5 predicts DBE's return in month t, with a negative sign.
- No ticker report covers DBE or the HICP. No paper is the source: the step from the edge to a rule is this thesis's own.
- A sibling: `uso-euro-inflation-easing` used the same build's edge to USO, with another rule (the 12-month rate against its value five months before). It was `rejected`, with a Sharpe ratio of +0.18 against USO's −0.05. This unit tests the other target, DBE, with a rule closer to the single lag that the graph tested. It is a new family, not a revision of that unit, because its target and its rule differ. The write-up says what that choice means for the deflated Sharpe ratio.

## What the dependency graph says

The thesis rests on one edge: the euro-area HICP predicts DBE at a lag of five months with a negative sign. The thesis agrees with the sign.

The HICP series is not seasonally adjusted, so its one-month change has a large seasonal part (January sales, the spring rise in package holidays). A rule on the raw one-month change would mostly time the calendar. So the rule reads the change in the 12-month rate over one month, which is close to the month's change less the same month's change one year before, with no seasonal part. The rule asks whether that was above zero five months before the month that it holds.

**The timing.** At the start of month t, the newest HICP value public is usually for month t − 2 (Eurostat publishes the full release about 17 days after the month). So the month t − 5 is three values back from the newest, and the month before it four values back. The harness counts a series' own values in a node that reads only the series (`registry/README.md`, *Offsets and clocks*).

## The exact rule

- Ticker: DBE, with distributions reinvested. Benchmark: DBE bought and held (the default).
- Rebalance: monthly, on daily bars.
- Signal: hold DBE unless `lag(return(series(fred.CP0000EZ19M086NEST), year), back) > lag(return(series(fred.CP0000EZ19M086NEST), year), before)`, with `year: 12`, `back: 3` and `before: 4`. That is, unless the HICP's 12-month rate, three values back from the newest public value, is above the rate four values back. Each value is read as it was public then.
- When DBE is held, it has the whole book. Else the book holds bills.
- No parameter was tuned. Twelve months is the usual window for an inflation rate. Three and four values back give the month t − 5 of the edge, with the release lag above.

## The result expected, and what refutes it

Expected: a Sharpe ratio above DBE's over the whole span, with a smaller largest loss, because the rule steps out of energy some months after euro inflation speeds up, as in late 2008 and late 2022. A one-month signal changes often, so the rule will trade more than the USO sibling, and costs will take part of the edge.

Refuted if the net Sharpe ratio is not above DBE's, or if the mean excess over DBE after 2020-01-01 is not above zero.
