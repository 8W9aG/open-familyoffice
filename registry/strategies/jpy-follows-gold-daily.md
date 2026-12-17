## The claim

Each day, hold the Japanese yen long against the US dollar (JPYUSD) when gold rose over its last two daily bars, and short when gold fell. This is the dependency graph's edge at its own lag. Over the whole sample this earns a Sharpe ratio above zero against bills, after costs and carry, and the edge stays after 2020-01-01.

## Why this is a revision

`jpy-follows-gold-weekly` tested the same edge as a weekly rule, reading gold's last five daily bars. Its verdict was `rejected`. Its write-up gave three gaps between the rule and the edge. The rule read a week, but the edge is at a lag of two days. The closes of MGC=F and JPYUSD are hours apart, and a week hides that. The rule did not trade until a week had passed. This revision tests the edge as the graph found it: daily, with gold's last two daily bars. So it is a new trial in the family `jpy-follows-gold-weekly`, and the family's DSR counts both trials (#1217).

I read the weekly unit's result before writing this thesis. I saw its summary line and its before/after split: a Sharpe ratio of +0.33 before 2020-01-01 and −0.04 after. So the hypothesis is not blind to how the edge did after its build in weekly form. A daily form is a different test of the same edge, but my prior from that result is that the edge did not last.

## The mechanism

Gold and the yen are both safe havens. In a risk-off spell, investors buy gold and Japanese investors bring money home, so the yen rises (Ranaldo and Söderlind 2010; Baur and Lucey 2010). Gold trades nearly around the clock, and macro investors buy or sell it at once when news arrives. Part of the yen's move comes from slower flows: Japanese insurers, pension funds and exporters change their hedges over days. If the yen's part of the move comes a day or two later, then gold's last two days predict the yen's next day. The holders who hedge or repatriate late lose to the rule, because they buy the yen after its price has moved.

## The sources

- The dependency graph's build as of 2020-01-01 (`all-2020-01-01`) found the edge `yahoo-finance/MGC=F -> yahoo-finance/JPYUSD=X`: lag 2, sign +1, Granger, daily, q 1.4e-06. The draw suggested it. A Granger test at lag 2 regresses JPYUSD's daily return on its own two lags and on gold's two lags (`open_familyoffice/graph.py`, `_design`). The sign is the sign of the sum of gold's two coefficients. So the closest rule is the sign of gold's return over its last two daily bars. The build saw only the data up to 2020-01-01, so the span from 2020 is out of sample. The spec gives `source` with `published: 2020-01-01`.
- Ranaldo and Söderlind (2010), "Safe haven currencies". Open literature issue #1082.
- Baur and Lucey (2010), "Is gold a hedge or a safe haven?". Open literature issue #1079.
- Neither paper gives a rule that reads gold to trade the yen. The step from the edge to a rule is this thesis's own.

## What the dependency graph says

No ticker report covers JPYUSD or MGC (`docs/tickers/` has neither). The thesis rests on one edge, from the build of 2020-01-01: MGC=F predicts JPYUSD=X at a lag of two days with a positive sign. The thesis agrees with that sign and uses that lag. The same build gives `fred/DEXJPUS -> JPYUSD=X` (lag 5, sign −1). That edge is likely the gap between the noon New York fix and Yahoo's midnight close, and the rule does not use it.

## The exact rule

- Ticker: JPYUSD. Benchmark: bills (cash).
- Rebalance: daily, on daily bars.
- Score: gold's return over its last 2 daily bars, `return(series(yahoo-finance MGC=F Close), 2)`, read only as a signal.
- Hold JPYUSD with the whole book, long when the score is above zero and short when it is below. JPYUSD earns or pays its short-rate gap as carry (#1081).
- No parameter was tuned. The window of 2 is the edge's lag.

## The result expected, and what refutes it

Expected: a Sharpe ratio over bills near zero after costs. The sign flips on about half of the days, and each flip trades twice the book at JPYUSD's spread of 1 basis point. Before costs, a Sharpe ratio of about +0.2 to +0.4 before 2020, as the weekly form earned.

Refuted if the net Sharpe ratio over bills is not above zero, or if the mean return after 2020-01-01 is not above zero.
