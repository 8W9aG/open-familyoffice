# The euro keeps moving with its ECB reaction

Draw `draw-1226144504`: an explore draw for an hourly strategy in the FX market. This thesis was written before any test.

## In brief

- **Claim:** The euro goes on moving against the dollar in the direction of its reaction to each ECB decision.
- **Rule:** Hold EURUSD for five days after each decision, by the sign of its three-hour reaction, reset each hour, else bills.
- **Result:** Sharpe -0.17 and +1.0% a year, against bills' +1.8% a year, from 2003 to 2026, with a drawdown of 12.6%; rejected.

## The claim

The euro goes on moving against the dollar in the direction of its own reaction to each scheduled ECB decision. So a rule that holds `EURUSD` long for five trading days after a rise in the decision's three hours, and short after a fall, earns more than three-month Treasury bills after costs.

## The mechanism

A policy decision and its press conference change the expected path of euro rates. Traders on dealing desks act within minutes. Slower investors, such as bond funds, reserve managers and companies that hedge, change their currency positions over the next days. Dealers take the other side, but they can hold only so much risk, so the price moves again with each flow. Brooks, Katz and Lustig (2018) give this slow-capital explanation for the drift of US Treasury yields after FOMC decisions. That the same holds for the euro after ECB decisions is this unit's own claim, not the paper's.

The loser is the investor who trades late and pays the price that earlier flows have already moved.

**Why hourly.** The decision comes at 13:45 Frankfurt time (14:15 from 21 July 2022), and the press conference follows within 45 minutes. A daily return mixes the reaction with the Asian and European mornings. Three hourly bars hold the decision and the press conference, and little else.

**Why few trades.** Nearly every hourly currency unit here failed on costs, because it traded each day. This rule makes at most one round trip for each decision, which is 8 to 12 a year.

## The sources

- Brooks, J., Katz, M. and Lustig, H. (2018, revised 2019). Post-FOMC announcement drift in U.S. bond markets. NBER Working Paper 25127. Its baseline sample ends on 2008-10-29, and it was published in 2018, as `tlt-post-fomc-drift` records both dates. It has no review here yet: #1139 asks for one. This unattended run read no web page, so it rests on the summary in this repo.

## What the project already knows

- `tlt-post-fomc-drift` made the same bet on Treasuries after FOMC statements. It earned no more than bills and was rejected.
- `metals-post-fomc-drift` made it on metal futures over 19 meetings, and was rejected.
- `haven-fx-cpi-payroll-drift` found no drift in the yen and the franc after US CPI and payrolls.
- `cad-decision-days-gap-trend` traded the decision days of the Bank of Canada and the FOMC by the trend of the rate gap, and was rejected.
- No unit reads the hourly reaction to an ECB decision. So this is a new family, and its deflated Sharpe ratio doesn't count the trials above. These failures make a rejection likely here too.
- The ticker report on `EURUSD` ([report](../../docs/tickers/EURUSD.md), `data_through: 2026-12-17`) was read before this thesis. It proposes a different rule on ECB days, which trades the rate gap on the decision's own bars. It also lists the euro's largest days, one of them the day of an ECB decision, 2015-12-03. The rule and its values were not fitted to that list.

## What the dependency graph says

The latest build has no usable edge into `EURUSD` (section 4 of the report). The draw suggests no edge. This rule reads only the pair's own bars and the ECB's calendar, so it uses no edge.

## The exact rule

- **Ticker:** `EURUSD`, on Dukascopy's hourly mid bars from 2003.
- **Event:** `macro-calendar` / `ecb.decision`, with `scheduled` not 0.
- **Reaction:** the return over the bar that holds the decision and the two bars after it (`reaction: 3`). For a decision at 13:45 in Frankfurt, that is 13:00 to 16:00 there. For one at 14:15, it is 14:00 to 17:00.
- **Position:** long when the reaction is above 0 and short when it is below 0, with the whole book. The order fills one bar after the reaction ends, and the position is held for 120 bars, five trading days (`hold: 120`). Then the book holds bills until the next decision.
- **Benchmark:** `cash`, because the rule is long and short.

Five days was chosen before the test: it gives slow flows time to arrive and stays well inside the four weeks between the closest regular meetings. No other value is tried.

## The result expected, and what refutes it

**Expected:** a small positive mean return over bills for each decision, from both the long and the short side, with small costs. Five days of currency noise is large beside any such drift, so a pass of the deflated Sharpe ratio at 0.95 is unlikely.

**Refuted if** the Sharpe ratio over bills after costs is at or below 0. A gain from one side alone would point to a trend of the euro in the sample, not to drift. A gain only before 2008-10-29 would mean that the edge ended with the source's sample.

## The result

The test: `scripts/backtest.py eurusd-post-ecb-drift`, on hourly bars from 2003-05-12 to 2026-12-25 (147,528 periods). The figures are net of costs and carry, and before UK tax.

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.042 over the family's 2 trials, against the level 0.95.

| | The rule, net | Bills |
| --- | --- | --- |
| Total return | +26.5% | +52.5% |
| Return a year | +1.0% | +1.8% |
| Volatility | 4.2% | 0.1% |
| Sharpe ratio over bills | −0.17 | |
| Largest drawdown | 12.6% | 0.0% |

**The unit as specified is refuted:** its Sharpe ratio over bills is below 0. The exposure null puts it at percentile 19 of random entries.

**Hourly resets caused the loss.** Costs came to 59.8% of the starting capital over 236 positions, about 20 basis points for each. The spec had no trading buffer, so the harness reset the position to exactly the whole book each hour. Each small trade paid IBKR's minimum commission of USD 2. The thesis expected small costs, so the spec did not do what the thesis describes.

**The positions.** This table was computed after the test. The first column is the pair's signed move, before costs and carry. The second is the record's return less bills.

| Positions | Count | Move, bps (t) | Net excess, bps (t) |
| --- | --- | --- | --- |
| All | 236 | +17.3 (+2.16) | −6.3 (−0.79) |
| Long, after a rise | 106 | +12.6 (+1.11) | −11.9 (−1.05) |
| Short, after a fall | 130 | +21.1 (+1.88) | −1.8 (−0.16) |
| To 2008-10-29 | 66 | +4.7 (+0.30) | −21.3 (−1.38) |
| After it | 170 | +22.1 (+2.37) | −0.5 (−0.06) |

**After the source.** The mean excess over bills is below zero both before and after 2008-10-29.

**The revision.** [`eurusd-post-ecb-drift-buffered`](eurusd-post-ecb-drift-buffered.md) adds a buffer that stops the resets, and changes nothing else. It is a second trial of this family.

**Note, 2027-01-02.** [`audusd-post-rba-drift`](audusd-post-rba-drift.md) joined this family as its third trial. The returns here did not change. The deflated Sharpe ratio is now 0.032 over 3 trials, and the verdict is still `rejected`.

## What it had to do without

- **The policy surprise.** The rule reads the sign from the euro's own move, which also holds US news. US jobless claims often come out in the same three hours.

## Literature

Issue #1139 already asks for a review of the paper, so no new literature issue was opened.
