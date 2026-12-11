# The yen follows last week's gold price

Draw `draw-1211153227`: an explore draw for a weekly strategy in the FX market. This thesis was written before any test.

## The claim

Each week, hold the Japanese yen long against the US dollar (JPYUSD) when gold rose over the last five daily bars, and short when gold fell. Over the whole sample this earns a Sharpe ratio above zero against bills, and the edge stays after 2020-01-01.

## The mechanism

Gold and the yen are both safe havens: in a risk-off week, investors buy gold, and Japanese investors bring money home, so the yen rises (Ranaldo and Söderlind 2010; Baur and Lucey 2010). Gold trades nearly around the clock on COMEX and in London, and macro investors buy or sell it at once when news arrives. The yen's move comes in part from slower flows: Japanese life insurers, pension funds and exporters that change their hedges and repatriate over days, not hours. If the yen's part of a risk-off move takes days to arrive, then a week of rising gold predicts a stronger yen next week. The holders who hedge or repatriate late lose to the rule, because they buy yen after its price has moved.

## The sources

- The dependency graph's build as of 2020-01-01 (`all-2020-01-01`) found the edge `yahoo-finance/MGC=F -> yahoo-finance/JPYUSD=X`: lag 2, sign +1, Granger, daily, q 1.4e-06. A rise of the micro gold future predicts a higher JPYUSD two days later. The draw suggested this edge. This build saw only the data up to 2020-01-01, so the span from 2020 is out of sample for the edge. The spec gives `source` with `published: 2020-01-01`, as `choose-next-experiment` says.
- Ranaldo and Söderlind (2010), "Safe haven currencies", find that the yen and the franc rise against the dollar when US stocks fall. Open literature issue #1082.
- Baur and Lucey (2010), "Is gold a hedge or a safe haven?", find that gold holds its value in the days of the largest stock falls. Open literature issue #1079.
- Neither paper gives a rule that reads gold to trade the yen. The step from the edge to a rule is this thesis's own. No paper's backtest is evidence here.

## What the dependency graph says

No ticker report covers JPYUSD or MGC, and the latest build's summary (`registry/graphs/all.json`) lists no edges into JPYUSD. The thesis rests on one edge, from the build of 2020-01-01: MGC=F predicts JPYUSD=X at a lag of two days with a positive sign. The thesis agrees with the sign. The rule reads the edge as gold's return over a week, not one day, because the draw's horizon is weekly and a lag of two days falls inside a week. The same build also gives `fred/DEXJPUS -> JPYUSD=X` (lag 5, sign −1), which is likely the gap between the noon New York fix and Yahoo's midnight close, and `MO -> JPYUSD=X`, which has no clear mechanism. The rule uses neither.

## The exact rule

- Ticker: JPYUSD. Benchmark: bills (cash).
- Rebalance: weekly, on daily bars.
- Score: gold's return over its last 5 daily bars, `return(series(yahoo-finance MGC=F Close), 5)`, read only as a signal.
- Hold JPYUSD with the whole book, long when the score is above zero and short when it is below. JPYUSD earns or pays its short-rate gap as carry (#1081), so a long yen mostly pays carry.
- No parameter was tuned. Five daily bars are one week.

## The result expected, and what refutes it

Expected: a small positive Sharpe ratio over bills, about +0.2 to +0.4, from the whole sample, and a positive mean return after 2020-01-01.

Refuted if the net Sharpe ratio over bills is not above zero, or if the mean return after 2020-01-01 is not above zero.
