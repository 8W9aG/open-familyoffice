# Base metals after a rising week for South African stocks

## The claim

At the start of each week, hold DBB (the Invesco DB Base Metals Fund, of aluminium, zinc and copper futures) when EZA (the iShares MSCI South Africa ETF) rose over the last five daily bars. Hold bills when EZA fell. From 2007 to now, this earns a higher Sharpe ratio than DBB bought and held, with a smaller largest loss, and the edge stays after 2020.

## The mechanism

South Africa's stock market is heavy in miners and in firms that live on the world's demand for raw materials, and the rand moves with the prices of metals. EZA is priced in US dollars, so it carries both the stocks and the rand. Equity and currency traders who follow the demand of China and of the emerging markets act on news about it faster than the holders of a fund of base-metal futures, which is held mostly by slow allocators. So a rise of EZA is a sign of better demand for metals that DBB shows only some days later. The holders who stay long DBB through a week in which the emerging-market demand story turned down lose to the rule.

## The sources

- The dependency graph's build as of 2020-01-01 (`all-2020-01-01`) found the edge `yahoo-finance/EZA -> yahoo-finance/DBB`: lag 1, sign +1, Granger, daily, q 8.2e-04. A rise of EZA on a day predicts a higher DBB return on the next day. The draw suggested this edge. The build saw only the data up to 2020-01-01, so the span from 2020 is out of sample for the edge. The spec gives `source` with `published: 2020-01-01`, as `choose-next-experiment` says.
- `slv-follows-eem-hourly` tested a related edge (EEM to SLV) at an hourly horizon, and `dbb-danish-rate-easing` tested another edge to DBB at a monthly horizon. This unit tests a different edge, at a weekly horizon, so it is a new family, not a revision.
- No ticker report covers DBB or EZA. No paper is the source: the step from the edge to a rule is this thesis's own. This run is unattended, so no paper was searched for it.

## What the dependency graph says

The thesis rests on one edge, from the build of 2020-01-01: EZA predicts DBB at a lag of one day with a positive sign. The thesis agrees with the sign. The draw's horizon is weekly, so the rule reads EZA's return over one week (five daily bars), not one day, and holds for one week. This is a stretch of the edge: the edge is for one day, and part of its effect may be gone before the week of the hold starts. The draw also suggested edges from the euro area's CPI to DBE and USO, from Denmark's interbank rate to DBB, and from EEM to SLV; the rule does not use them.

## The exact rule

- Ticker: DBB, with distributions reinvested. EZA is only read, never held. Benchmark: DBB bought and held (the default).
- Rebalance: weekly, on daily bars.
- Signal: `return(ticker(EZA), lookback) > $zero`, with `lookback: 5` and `zero: 0`.
- When the signal holds, hold DBB with the whole book. Else hold bills.
- No parameter was tuned. Five bars is one week, the draw's horizon.

## The result expected, and what refutes it

Expected: a Sharpe ratio above DBB's from 2007, with a smaller largest loss, because the rule is out of DBB in most weeks of the falls of late 2008, 2011, 2015 and 2022, when emerging-market stocks fell with metals or before them. The rule turns over often (it can switch each week), so costs take part of the gain, and it is in DBB about half of the time.

Refuted if the net Sharpe ratio is not above DBB's, or if the largest loss is not smaller, or if the edge does not hold after 2020-01-01 (the Sharpe ratio after the source is not above DBB's).
