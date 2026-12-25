# The dollar before the FOMC, in the direction of the expected rate change

Draw `draw-1209020007`: a revise draw for an hourly strategy in the fx market, on `fomc-eurusd-dollar-short`. This thesis is committed before any test.

## In brief

- **Claim:** The dollar moves before an FOMC statement in the direction of the rate change that the Treasury market expects.
- **Rule:** For the 48 hours before each statement, hold EURUSD and GBPUSD long if a cut is expected and short if a rise is, else bills.
- **Result:** Sharpe -0.76 and +3.5% a year, against bills' +4.4% a year, from 2024 to 2026, with a drawdown of 2%; rejected.

## The claim

In the two days before a scheduled FOMC statement, the dollar moves in the direction of the rate change that the Treasury market already expects. So a strategy that is short the dollar before an expected cut, long the dollar before an expected rise, and in bills otherwise, earns more than three-month bills after costs and tax.

## What failed in the earlier unit

`fomc-eurusd-dollar-short` was long EURUSD around every scheduled statement, from 24 hours before it to 3 hours after it. EURUSD fell by 17 bp a meeting on average, before costs, over 23 meetings. That unit had no view on the direction of the decision, and it held through the statement itself. This revision changes both. The expected rate change sets the direction, or keeps the strategy out, and the position closes at the statement.

## The mechanism

Karnaukh (2018) finds that the fed funds futures price a target change days or weeks before the meeting, and that the dollar follows only in the last two days. The paper's explanation is limited attention and market segmentation. Currency investors look at the Fed when the meeting is near, and some wait until then so that they carry less unrelated risk. The investors who adjust late lose to those who read the rates market first.

## Sources

- Karnaukh, N. (2018). The Dollar Ahead of FOMC Target Rate Changes. Dice Center Working Paper 2018-14, Ohio State University (<https://ideas.repec.org/p/ecl/ohidic/2018-14.html>). The version read is dated 26 July 2018. Its sample is January 1994 to December 2015, with 176 scheduled meetings. Its rule traded 57 times, with a mean of 25 bp a trade before costs and 15 bp after them. So the whole of this backtest is after the paper's sample and its date.
- `fomc-eurusd-dollar-short` and `fomc-week-dollar-short` (this registry), which found no premium for a dollar short around every statement.

## The exact rule

- **Tickers:** EURUSD and GBPUSD, on Yahoo's hourly bars. The paper uses equal weights of the euro, the pound, the Swiss franc and the yen. USDCHF and USDJPY have the dollar as their base, so they need the opposite sign, and the grammar has no fixed sign for each ticker.
- **Signal:** FRED's `T3MFF`, the 3-month Treasury yield less the effective federal funds rate, in percent, at its last value public at each hour.
- **Direction:** at −0.125 or less, the market expects a cut, and the strategy holds both pairs long (short the dollar). At +0.125 or more, it expects a rise, and the strategy holds both pairs short (long the dollar). Between them, it holds bills. The 12.5 bp threshold is the paper's.
- **Window:** the paper holds from 14:00 New York time two days before the statement to 14:00 on its day. An order fills one hour after the rule acts, so the rule acts from 49 hours before the statement until 1 hour before it.
- **Sizing:** equal shares with the sign of the signal, at a gross exposure of 1.
- **Benchmark:** cash (three-month bills).
- **Parameters:** `enter_hours: 49`, `exit_hours: 1`, `rise: 0.125`, `cut: -0.125`, `zero: 0`. None is tuned on returns.

## What was known before the test

- **The signal is a stand-in.** The paper reads the next-month fed funds future, and the registry has none. In the paper's Table A.2, the 3-month Treasury yield's spread over the target forecasts the direction of the decision with an R² of 58%, against 74% for that future.
- **The choice of the stand-in used the Fed's decisions, not currency returns.** Before this thesis, the one-month bill, commercial paper, and the 3-month and 6-month Treasury spreads were compared with the decisions from 2024 to 2026. Five days before each meeting, `T3MFF` was past its threshold on the right side for all six cuts and the one rise. It also signalled a rise before six meetings that made no change. So the signal's accuracy here is partly hindsight.
- **The earlier unit's returns were known.** Its write-up names some of the meetings where EURUSD fell, such as December 2024 and September 2026. September 2026 was a rise, so the new direction is known to suit that meeting, although the window is different.

## The result expected, and what refutes it

Expected: a mean return before costs above 0 a traded meeting, near the paper's 25 bp, and a mean excess over bills above 0 after costs and tax. There are about 13 trades in the sample, so the deflated Sharpe ratio may fail even if the effect is real.

These refute the thesis: a mean return before costs of 0 or less over the traded meetings, or a mean excess over bills of 0 or less after costs and tax.

## The test

`scripts/backtest.py fomc-dollar-expected-move --family` ran the spec once, with one set of parameters, on Yahoo's hourly bars from 15 February 2024 to 9 December 2026 (17,396 periods). The result is before tax, because the tax rules here don't cover short positions.

| | This unit | `fomc-eurusd-dollar-short` |
| --- | --- | --- |
| Return a year, net | +3.5% | +2.5% |
| Bills a year | +4.4% | +4.4% |
| Sharpe ratio over bills, net | -0.76 | -1.11 |
| Maximum drawdown | 1.9% | 1.6% |
| Mean gross exposure | 3.7% | 3.5% |
| Costs over the span, share of capital | 2.8% | 1.5% |
| DSR, over the family's 2 trials | 0.056 | 0.014 |
| Verdict | rejected | rejected |

The unit failed the deflated Sharpe ratio, StepM, and the excess after costs and tax. The earlier unit's record now counts 2 trials, and its verdict didn't change.

**The signal before costs.** This table takes the signal as known at each entry and the spot return of the two pairs over the paper's 48 hours, with no carry and no costs. It leaves out the meeting of 9 December 2026, which was still open when the data ended.

| Expected change | Meetings | Mean return | t-statistic | Meetings with a gain |
| --- | --- | --- | --- | --- |
| Cut (long both pairs) | 6 | -9.8 bp | -0.52 | 3 |
| Rise (short both pairs) | 8 | +17.2 bp | +0.97 | 6 |
| All | 14 | +5.6 bp | +0.43 | 9 |

The harness's return differs a little from this table. The rule reads the signal at each hour, and at two meetings (May 2024 and June 2025) the spread was past the threshold at the entry but not at the exit.

**The thesis did not hold.** The mean return before costs was above 0, but it was a fifth of the paper's 25 bp and can't be told from 0. After costs, the mean excess over bills was below 0, which the thesis named as a refutation. The whole sample is after the paper's, so the `after the source` check fails too.

- **The gain came from the wrong forecasts.** The Fed raised its rate at only one of the eight meetings where the signal expected a rise. The other seven made no change. So the gain on that side isn't the paper's effect, which is a move before a change that the market expects correctly.
- **The expected cuts lost.** The signal was right at all six, and the paper's effect should be clearest there. The largest loss, -81 bp in November 2024, has another cause: the window held the US election of 5 November.
- **The sample is too small to settle the effect.** With 14 trades, the standard error of the mean is about 13 bp, so the paper's 25 bp is about 1.5 standard errors above this result. The test rejects the strategy. It doesn't show that the paper's effect was never there.

## What it had to do without

- **Fed funds futures.** The 3-month Treasury yield also prices the meetings after the next one, which can explain the false signals of a rise.
- **A long hourly sample.** Yahoo's hourly bars cover 22 completed meetings, against the paper's 176.
- **The franc and the yen.** The grammar can't give USDCHF and USDJPY the opposite sign to EURUSD and GBPUSD.

## Literature issues opened

- Karnaukh (2018), The Dollar Ahead of FOMC Target Rate Changes: #2325.

## Rerun on Dukascopy's history from 2003 (2026-12-18, #3287)

The pairs now read Dukascopy's hourly mid bars (`dukascopy`), not Yahoo's. The test spans 2003-05-04 to 2026-12-18, 147,550 hourly periods. Yahoo's history started on 2024-02-15.

| | Yahoo, from 2024 | Dukascopy, from 2003 |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +3.4% | +1.1% |
| Sharpe ratio, net | -0.83 | -0.61 |
| Maximum drawdown | -1.9% | -3.0% |
| Costs, of capital | 2.9% | 20.6% |
| Deflated Sharpe ratio | 0.06 | 0.00 |

The longer test agrees with the short one: the rule does not beat bills after costs over 23 years.

The `wanted` entry for Dukascopy's hourly bars is met, so the YAML no longer lists it.

## Rerun at the quoted spread (2026-12-20, #3296)

A fill on these pairs now pays the bar's own quoted spread, or the registry's minimum when that is wider (`open_familyoffice/costs/quotes.py`). Before, a fill before 2024 paid an estimate from the bars' ranges, which is mostly volatility. Both runs use the same bars, 2003-05-04 to 2026-12-18, 147,550 hourly periods.

| | Estimated spread before 2024 | Quoted spread |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.1% | +1.1% |
| Sharpe ratio, net | -0.61 | -0.55 |
| Maximum drawdown | -3.0% | -3.0% |
| Costs, of capital | 20.6% | 19.1% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The costs are lower at the quoted spread, but the verdict does not change. So the high estimate was not the cause of the rejection.

## Rerun with uncapped fills (2026-12-23, #3910)

The harness cut each fill on a Dukascopy bar to 10% of the bank's own volume, read as units of the currency. So a position was built in slices over many hours, and each slice paid the minimum commission. A bank's own volume isn't the market's, so it no longer caps a fill (`open_familyoffice/costs/quotes.py`). Both runs use the same bars and the same rule.

| | Capped fills | Uncapped fills |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.1% | +1.5% |
| Sharpe ratio, net | -0.55 | -0.22 |
| Maximum drawdown | -3.0% | -2.3% |
| Costs, of capital | 19.1% | 14.1% |
| Mean gross exposure | 1.7% | 2.1% |
| Deflated Sharpe ratio | 0.00 | 0.03 |

The verdict does not change.
