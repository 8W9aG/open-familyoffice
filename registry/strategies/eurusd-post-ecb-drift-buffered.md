# The euro keeps moving with its ECB reaction, held without hourly resets

Draw `draw-1226144504`. This unit revises [`eurusd-post-ecb-drift`](eurusd-post-ecb-drift.md), the first trial of the same draw. This thesis was written after that trial's result and before any run of this unit.

## In brief

- **Claim:** The euro's drift after each ECB decision beats bills when each position is opened and closed once.
- **Rule:** Hold EURUSD for five days after each decision, by the sign of its three-hour reaction, with a trading buffer, else bills.
- **Result:** Sharpe +0.32 and +3.1% a year, against bills' +1.8% a year, from 2003 to 2026, with a drawdown of 7.7%; rejected.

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

## The result

The test: `scripts/backtest.py eurusd-post-ecb-drift-buffered --family`, on hourly bars from 2003-05-12 to 2026-12-25 (147,528 periods). The figures are net of costs and carry, and before UK tax.

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.769 over 2 trials, against the level 0.95.

| | The rule, net | First trial, net | Bills |
| --- | --- | --- | --- |
| Total return | +107.4% | +26.5% | +52.5% |
| Return a year | +3.1% | +1.0% | +1.8% |
| Volatility | 4.1% | 4.2% | 0.1% |
| Sharpe ratio over bills | +0.34 | −0.17 | |
| Largest drawdown | 7.7% | 12.6% | 0.0% |
| Costs, share of starting capital | 10.7% | 59.8% | |

- **Time in the market:** 19.2%, 28,286 bars.
- **The exposure test:** the rule did better than 95.5% of random entries with the same exposure (null p 0.046).
- **The excess check** passes: the monthly Sharpe ratio is 0.193 above that of bills (one-sided p = 0.053). The harness has no tax rules for short positions, so this figure is before tax.
- **Factors:** the alpha on the five factors and momentum is +1.5% a year, with a standard error of 0.8%.

**The positions.** Each figure is the record's return less bills over one position, net of costs and carry. The table was computed after the test.

| Positions | Count | Mean (bps) | t-statistic | Positive |
| --- | --- | --- | --- | --- |
| All | 236 | +14.6 | +1.83 | 54% |
| Long, after a rise | 106 | +8.5 | +0.75 | 55% |
| Short, after a fall | 130 | +19.5 | +1.76 | 54% |
| To 2008-10-29 | 66 | +3.1 | +0.20 | 47% |
| After it | 170 | +19.0 | +2.05 | 57% |

**Note, 2027-01-02.** [`audusd-post-rba-drift`](audusd-post-rba-drift.md) put the same rule on the Australian dollar after RBA decisions, and it joined this family. The returns here did not change. Over 3 trials the deflated Sharpe ratio is 0.707, and the StepM check no longer passes. The verdict is still `rejected`. The Australian dollar showed no drift, so the second central bank does not support this claim.

## Did the thesis hold?

**It was not refuted, and it was not shown.** The Sharpe ratio over bills is above 0 and the rule beat most random entries, so neither refuting result came. But the verdict is rejected, and the t-statistic of the mean position is +1.83.

Two things weaken the evidence further. The sign before costs was known before this run, because the first trial showed it. And similar bets on Treasuries, metals, the yen and the franc after other announcements all failed. They are in other families, so the deflated Sharpe ratio doesn't count them.

**Both sides gained,** so a trend of the euro alone doesn't explain the result. The short side gained more, and the euro fell over most of the sample.

**After the source.** The mean excess over bills is above zero before and after 2008-10-29, and larger after it. The paper is about US Treasuries, so this is not a replication of it.

**One expectation was wrong.** Costs were about 4.5 basis points of the starting capital for each position, not 2. The book grew over the sample, so the later positions cost more in dollars, but that explains only part of the gap. I did not split the costs further.

## What it had to do without

- **The policy surprise.** The rule reads the sign from the euro's own move, which also holds US news. US jobless claims often come out in the same three hours. The move in euro short-rate futures around the decision and the press conference would be cleaner. It is recorded under `wanted`.
- **More decisions.** The ECB makes 8 scheduled decisions a year since 2015, so new evidence comes slowly. The other central banks' decisions on their own currencies would be a separate test of the same claim.

## Literature

Issue #1139 already asks for a review of the paper, so no new literature issue was opened.
