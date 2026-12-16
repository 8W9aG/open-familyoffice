# Silver after a rising week for Nasdaq-100 futures

## The claim

At the start of each week, hold SLV (the iShares Silver Trust) when NQ=F (the E-mini Nasdaq-100 futures, front month, back-adjusted) rose over the last five daily bars. Hold bills when NQ=F fell. Over SLV's whole history, this earns a higher Sharpe ratio than SLV bought and held, with a smaller largest loss, and the edge stays after 2020.

## The mechanism

Silver is half a precious metal and half an industrial input, used in solar panels and electronics. Nasdaq-100 futures are a fast, liquid read of risk appetite and of the demand for technology hardware, which uses silver. Futures traders act on news about growth and risk faster than holders of a silver trust, many of whom are slow retail and allocator money. If silver takes in that news with a lag, a rise in NQ=F leads a rise in SLV. Lo and MacKinlay (1990, `docs/literature/contrarian-profits-overreaction.md`) show that such positive cross-autocorrelation, where one asset's return predicts another's, exists in US stocks. The holder who stays long silver through a week in which risk appetite turned down loses to the rule.

## The sources

- The dependency graph's build as of 2020-01-01 (`all-2020-01-01`) found the edge `yahoo-finance/NQ=F -> yahoo-finance/SLV`: lag 1, sign +1, Granger, daily, q 2.2e-04. A rise of NQ=F on a day predicts a higher SLV return on the next day. The draw suggested this edge. The build saw only the data up to 2020-01-01, so the span from 2020 is out of sample for the edge. The spec gives `source` with `published: 2020-01-01`.
- Lo and MacKinlay (1990), already in `docs/literature/`, for the lead-lag mechanism. It is not the rule's source and gives no dates for this rule.
- `slv-follows-eem-hourly` tested a related edge (EEM to SLV) at an hourly horizon and was rejected. `dbb-follows-eza-weekly` tested the same weekly stretch of a one-day edge on another pair and was rejected. This unit tests a different edge, so it is a new family, not a revision.
- This run is unattended, so no paper was searched for it.

## What the dependency graph says

The thesis rests on one edge, from the build of 2020-01-01: NQ=F predicts SLV at a lag of one day with a positive sign. The thesis agrees with the sign. No ticker report covers SLV, and section 4 of `docs/tickers/NQ.md` does not name SLV. The draw's horizon is weekly, so the rule reads NQ=F's return over one week (five daily bars), not one day, and holds for one week. This is a stretch of the edge: part of a one-day effect may be gone before the week of the hold starts, as `dbb-follows-eza-weekly` found for its edge. The draw also suggested edges from the euro area's CPI to DBE and USO, from Denmark's interbank rate to DBB, and from EZA to DBB; the rule does not use them.

## The exact rule

- Ticker: SLV. NQ=F is only read, never held. Benchmark: SLV bought and held (the default).
- Rebalance: weekly, on daily bars.
- Signal: `return(ticker(NQ=F), lookback) > $zero`, with `lookback: 5` and `zero: 0`.
- When the signal holds, hold SLV with the whole book. Else hold bills.
- No parameter was tuned. Five bars is one week, the draw's horizon.

## The result expected, and what refutes it

Expected: a Sharpe ratio above SLV's, with a smaller largest loss, because the rule is out of SLV in many weeks of the risk-off falls of 2008, 2011 to 2013, 2020 and 2022. Nasdaq rises in more weeks than it falls, so the rule is in SLV more than half of the time. It can switch each week, so costs take part of the gain.

Refuted if the net Sharpe ratio is not above SLV's, or if the largest loss is not smaller, or if the edge does not hold after 2020-01-01 (the Sharpe ratio after the source is not above SLV's).
