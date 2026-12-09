# The dollar before the FOMC, in the direction of the expected rate change

Draw `draw-1209020007`: a revise draw for an hourly strategy in the fx market, on `fomc-eurusd-dollar-short`. This thesis is committed before any test.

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
