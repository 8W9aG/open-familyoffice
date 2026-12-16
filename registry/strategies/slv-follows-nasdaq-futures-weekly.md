# Silver after a rising week for Nasdaq-100 futures

## In brief

- **Claim:** SLV earns more for its risk in the weeks after Nasdaq-100 futures (NQ=F) rose.
- **Rule:** Each week, hold SLV when NQ=F's return over the last five bars is above zero, else bills.
- **Result:** Sharpe -0.21 against SLV's +0.27 from 2006 to 2026, with a drawdown of 85% against 76%; rejected.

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

## The test

`uv run python scripts/backtest.py slv-follows-nasdaq-futures-weekly`, on 2026-12-16. It ran on daily bars from 2006-05-09 to 2026-12-15 (5,184 bars), as the first trial of its family, with a weekly rebalance. NQ=F is the registered ticker `NQ`, read as Yahoo's front-month series, back-adjusted at each roll. The DSR, StepM and the excess check read only the 1,748 bars after the graph's build of 2020-01-01. The record is `backtests/slv-follows-nasdaq-futures-weekly.json`.

## The result

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.563 over 1 trial, below the level of 0.95, and StepM does not reject a zero alpha at a family-wise error of 10%. The Sharpe ratio over bills, after costs and UK tax, is below the benchmark's. The largest loss in the window after 2020 is 55%, over the cap of 50%. The look-ahead oracle was caught.

| | The rule, net | SLV bought and held |
| --- | --- | --- |
| Return a year | -6.4% | +5.0% |
| Volatility | 24.7% | 33.6% |
| Sharpe ratio | -0.21 | +0.27 |
| Max drawdown | -84.9% | -76.3% |

**After the source.** Before 2020-01-01, the Sharpe ratio was -0.33 against SLV's +0.20. After it, the Sharpe ratio was +0.16 against SLV's +0.52, with a mean excess of -0.059% a day. So the edge did not hold after the build that found it, and it did not hold before it at this horizon either.

The rule was in SLV for 58% of the time, with a beta of 0.54 to it. Its costs over the whole span came to 81% of the starting capital, and they take 187% of its Sharpe ratio before costs, over Carver's limit of a third. But the timing was also bad without costs. In the market, its return was -0.010% a day against SLV's +0.015%, with an in-market PSR of 0.39. The exposure null's p-value is 0.996: random weeks with the same exposure did better in all but 0.4% of draws. The FF5 and momentum alpha is -0.058 ± 0.055, not different from zero. Its mean excess over GLD, the competitor, is also negative.

**Did the thesis hold?** No, on all three tests: the Sharpe ratio is below SLV's, the largest loss is larger, and the Sharpe ratio after 2020 is below SLV's. A rise of Nasdaq-100 futures over a week did not lead a rise of silver over the next week. This is the same result as `dbb-follows-eza-weekly`: a one-day Granger edge, stretched to a weekly rule, is gone before the hold starts, and the weekly switch costs more than any edge left. The weeks in the market did worse than random weeks, which hints at a weak reversal of silver after risk-on weeks, but this test does not measure that, and a test of it would be a new trial.

## What the unit had to do without

- The edge is a one-day edge; the draw's horizon made the rule weekly. A daily rule would test the edge as found, but it would be a new trial, and its costs would be higher still.
- NQ=F's daily close is at a different time from SLV's close, so part of a day's news can be in both bars. This can only help the rule, and it did not.
- No dataset would make this unit better: the signal and the asset are both registered with full history, so nothing is added under `wanted`.

## Literature issues opened

None. The thesis cites only the dependency graph and Lo and MacKinlay (1990), which `docs/literature/contrarian-profits-overreaction.md` already covers. No other source was read: the run was unattended.
