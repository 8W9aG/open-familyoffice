# The yen and the franc carry on with last week's move

Draw `draw-1213073216`: an explore draw for a weekly strategy in the FX market. This thesis was written before any test.

## The claim

Each week, hold the Japanese yen (JPYUSD) and the Swiss franc (CHFUSD) against the US dollar, each in the direction of its own return over the last five daily bars, in equal shares. Over the span after 2020-01-01, this earns a Sharpe ratio above zero against bills, after spreads and carry.

## The mechanism

The yen and the franc are the two safe-haven currencies (Ranaldo and Söderlind 2010). Their large moves come from changes in risk appetite and in hedging: in a risk-off week, Japanese and Swiss investors bring money home and close the hedges on their foreign holdings, and carry traders close the short yen and franc positions that fund their trades. These flows do not all come on one day. Pension funds, life insurers and exporters change their hedge ratios at their own meetings and month ends, and a carry trader with a stop-loss closes only when the loss reaches it. So a move that starts in one week can carry on into the next. The investors who hedge or close late lose to the rule, because they buy or sell after the price has moved.

Against this, the pooled test of seven major pairs, `fx-majors-weekly-reversal`, found no reversal at one week: it returned +0.1% a year against bills' +2.3%. So the seven pairs, taken together, show neither a reversal nor a strong continuation. This thesis says only that the two havens continue, not every pair.

## The sources

- **The dependency graph's build as of 2020-01-01** (`all-2020-01-01`), the main source. Its sample end and its publication are both 2020-01-01. The draw suggested two of its edges:
  - `fred/DEXJPUS -> yahoo-finance/JPYUSD=X`: lag 5, sign −1, Granger, daily, q 1.5e-04. DEXJPUS is the Fed's noon New York rate in yen for one dollar, so its rise is a fall of JPYUSD. A sign of −1 then says that a yen move continues: a weaker yen five days ago predicts a weaker yen today.
  - `yahoo-finance/USDCHF=X -> yahoo-finance/CHFUSD=X`: lag 4, sign −1, Granger, daily, q 2.8e-13. USDCHF is the inverse of CHFUSD, so the edge says the same of the franc: a franc move four days ago predicts a move in the same direction today.
  - The build saw every day before 2020-01-01, so the span from then on is out of sample for both edges. The spec gives `source` with `published: 2020-01-01`.
- **Menkhoff, Sarno, Schmeling and Schrimpf (2012), "Currency momentum strategies"** ([review](../../docs/literature/currency-momentum.md)). Currencies that rose over the last 1 to 12 months beat those that fell, across 48 currencies to January 2010, but the gain is mostly in minor currencies with high costs. It sorts across currencies by the month. It does not test one week, or the havens alone. So it is support for the direction only, not for this horizon.
- **Ranaldo and Söderlind (2010), "Safe haven currencies"**, for the havens' common behaviour. Open literature issue #1082.
- No source gives this rule. The step from the two edges to a weekly rule is this thesis's own, and no source's backtest is evidence here.

## What the dependency graph says

No ticker report covers JPYUSD or CHFUSD, so there is no section 4 to read. The thesis rests on the two edges above, from the build of 2020-01-01, and agrees with their signs. Both edges are a currency's own past move, quoted the other way up, predicting its later move. The earlier write-up `jpy-follows-gold-weekly` read the DEXJPUS edge as a likely artefact of the gap between the noon New York fix and Yahoo's close. A gap in timing would show at a lag of one day, not five, so this thesis reads it as a real continuation, and the test decides. The draw also suggested `fred/IR3TIB01USM156N -> CHFUSD=X`, which `chf-us-rate-easing` tested and rejected, `fred/DEXSZUS -> CHFUSD=X` (lag 4, sign −1), which says the same as the USDCHF edge, and `MO -> JPYUSD=X`, which has no clear mechanism. The rule names the two edges it reads and uses no other.

## The exact rule

- Tickers: JPYUSD and CHFUSD. Benchmark: bills (cash).
- Rebalance: weekly, on daily bars.
- Score of each pair: its own return over its last 5 daily bars, `return(price, 5)`.
- Hold each pair with half of the book, long when its score is above zero and short when it is below. Each pair earns or pays its short-rate gap as carry (#1081). A long yen or franc mostly pays carry, and a short one earns it.
- No parameter was tuned. Five daily bars are one week, the edges' lags of four and five days fall inside it, and the draw's horizon is weekly.

## The result expected, and what refutes it

Expected: a small positive Sharpe ratio over bills, about +0.1 to +0.3, after 2020-01-01. Both edges are daily Granger results, and such edges keep only part of their size after the build that found them (`papers/graph-edges-out-of-time/`), so a small edge is the most that is likely.

Refuted if the net Sharpe ratio over bills after 2020-01-01 is not above zero, or if the harness's verdict on that window is `rejected`.
