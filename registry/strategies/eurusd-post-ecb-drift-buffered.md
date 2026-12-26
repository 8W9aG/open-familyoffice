# The euro keeps moving with its ECB reaction, held without hourly resets

Draw `draw-1226144504`. This unit revises [`eurusd-post-ecb-drift`](eurusd-post-ecb-drift.md), the first trial of the same draw. This thesis was written after that trial's result and before any run of this unit.

## The claim

The claim is the first trial's: the euro goes on moving against the dollar in the direction of its own reaction to each scheduled ECB decision. This unit adds that the drift is large enough to beat three-month Treasury bills when each five-day position is opened once and closed once.

## What the first trial showed, and what this one changes

The first trial was rejected, with a Sharpe ratio of −0.17. Its costs came to 59.8% of the starting capital over 236 positions, about 20 basis points for each. The harness reset the position to exactly the whole book each hour, and each small trade paid IBKR's minimum commission of USD 2. On a book of USD 100,000, 120 such trades cost about 24 basis points. So it didn't trade the few round trips that its thesis describes.

**One change:** `buffer: 0.10`. A held share stays while its target differs by at most a tenth of it. `usd-funding-hourly-calm` and `aud-nzd-sydney-session-votes` use the same value for the same reason. The event, the reaction and the hold don't change, and no other value of the buffer is tried.

**What was known before this run.** After the first trial, a check of its 236 positions gave a mean move before costs of +17.3 basis points for each (t = 2.16). It was +12.6 on the long side and +21.1 on the short side. It was +4.7 up to 2008-10-29 and +22.1 after it. So this unit's sign before costs is known, and its result is not an independent test of the claim. The deflated Sharpe ratio counts both trials.

## The mechanism

It is the first trial's: slow investors change their currency positions over the days after a decision, and dealers with limited capital take the other side. The loser is the investor who trades late.

## The sources

- Brooks, J., Katz, M. and Lustig, H. (2018, revised 2019). Post-FOMC announcement drift in U.S. bond markets. NBER Working Paper 25127. Its baseline sample ends on 2008-10-29, and it was published in 2018. It covers Treasury yields after FOMC decisions, not the euro after ECB decisions. #1139 asks for its review.

## What the dependency graph says

The latest build has no usable edge into `EURUSD` (section 4 of its [report](../../docs/tickers/EURUSD.md), `data_through: 2026-12-17`). This rule uses no edge.

## The exact rule

- **Ticker:** `EURUSD`, on Dukascopy's hourly mid bars from 2003.
- **Event:** `macro-calendar` / `ecb.decision`, with `scheduled` not 0.
- **Reaction:** the return over the bar that holds the decision and the two bars after it (`reaction: 3`).
- **Position:** long when the reaction is above 0 and short when it is below 0, with the whole book, for 120 hourly bars (`hold: 120`). Then the book holds bills until the next decision.
- **Buffer:** 0.10 of the held share.
- **Benchmark:** `cash`.

## The result expected, and what refutes it

**Expected:** costs of about 2 basis points for each position in place of 20, and so a positive Sharpe ratio over bills. A pass of the deflated Sharpe ratio at 0.95 is still unlikely, because five days of currency noise is large beside the drift.

**Refuted if** the Sharpe ratio over bills after costs is at or below 0, or if the exposure null puts the rule no higher than random entries with the same exposure.
