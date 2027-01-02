# The Australian dollar keeps moving with its RBA reaction

Draw `draw-0102025211`: an explore draw for an hourly strategy in the FX market. This thesis was written before any test.

## In brief

- **Claim:** The Australian dollar goes on moving against the US dollar in the direction of its reaction to each RBA decision.
- **Rule:** Hold AUDUSD for five days after each decision, by the sign of its three-hour reaction, with a trading buffer, else bills.
- **Result:** Sharpe +0.03 and +1.8% a year, against bills' +1.8% a year, from 2003 to 2026, with a drawdown of 23.5%; rejected.

## The claim

The Australian dollar goes on moving against the US dollar in the direction of its own reaction to each scheduled decision of the Reserve Bank of Australia (RBA). So a rule that holds `AUDUSD` long for five trading days after a rise in the decision's three hours, and short after a fall, earns more than three-month Treasury bills after costs.

## The mechanism

A policy decision changes the expected path of Australian rates. Dealing desks trade on it within minutes. Slower investors, such as bond funds, reserve managers and companies that hedge, change their currency positions over the next days. Dealers take the other side, but they can hold only so much risk, so each later flow moves the price again. Brooks, Katz and Lustig (2018) give this slow-capital explanation for the drift of US Treasury yields after FOMC decisions. That it holds for the Australian dollar is this unit's own claim, not the paper's.

The loser is the investor who trades late and pays the price that earlier flows have already moved.

**Why the RBA.** [`eurusd-post-ecb-drift-buffered`](eurusd-post-ecb-drift-buffered.md) made this bet on the euro after ECB decisions. It earned a Sharpe ratio over bills of about +0.3 and was rejected by the deflated Sharpe ratio. Its write-up names two weaknesses, and this test answers both:

- **The sign.** The ECB's three hours also hold US news, such as jobless claims. The RBA announces at 14:30 in Sydney, which is the middle of the night in New York. No scheduled US release falls in the three hours, so the reaction is a cleaner reading of the decision.
- **The evidence.** It says that other central banks' decisions on their own currencies would be a separate test of the same claim. This is one.

## The sources

- The research report on `AUDUSD`, section 8 ([report](../../docs/tickers/AUDUSD.md), `data_through: 2026-12-25`). It proposes a drift after RBA decisions on hourly bars, held for 24 to 72 hours on the sign of the first hour. The idea comes from a reader of the full history, so it carries hindsight, and no span after the source exists to test it on.
- Brooks, J., Katz, M. and Lustig, H. (2018, revised 2019). Post-FOMC announcement drift in U.S. bond markets. NBER Working Paper 25127. Issue #1139 asks for its review. This unattended run read no web page, so it rests on the summary in this repo.

## What is known before the test

- The euro's result above is known, and so is its sign. So this unit joins the family `eurusd-post-ecb-drift`, and the deflated Sharpe ratio counts all three trials.
- `tlt-post-fomc-drift`, `metals-post-fomc-drift` and `haven-fx-cpi-payroll-drift` found no drift after other announcements.
- The report's section 7 gives the daily moves of `AUDUSD` around the decisions of November and December 2026. They are 2 of about 200 decisions.
- No unit in the registry trades on an RBA decision.

## What the dependency graph says

The latest build has no usable edge into `AUDUSD` (the report, section 4). This rule uses no edge.

## The exact rule

Every value is the one that `eurusd-post-ecb-drift-buffered` used, so nothing is chosen for this pair. The report's shorter hold and one-hour reaction are not tried.

- **Ticker:** `AUDUSD`, on Dukascopy's hourly mid bars.
- **Event:** `macro-calendar` / `rba.decision`, with `scheduled` not 0. The series starts in February 2008. Before December 2007 the RBA published a statement only when it changed the rate, so the book holds bills until then.
- **Reaction:** the return over the bar that holds the decision and the two bars after it (`reaction: 3`), 14:00 to 17:00 in Sydney. Since 2024 that includes the press conference.
- **Position:** long when the reaction is above 0 and short when it is below 0, with the whole book, for 120 hourly bars (`hold: 120`). The order fills one bar after the reaction ends. Then the book holds bills until the next decision.
- **Buffer:** 0.10 of the held share, so that each position is opened once and closed once.
- **Benchmark:** `cash`, because the rule is long and short.

## The result expected, and what refutes it

**Expected:** a small positive mean return over bills for each position, from both sides. Five days of currency noise is large beside any such drift, so a pass of the deflated Sharpe ratio at 0.95 is unlikely.

**Refuted if** the Sharpe ratio over bills after costs is at or below 0, or if the exposure null puts the rule no higher than the median of random entries with the same exposure. A gain from one side alone would point to a trend of the currency, not to drift.

## The result

The test: `scripts/backtest.py audusd-post-rba-drift`, on hourly bars from 2003-08-11 to 2026-12-31 (145,210 periods). The figures are net of costs and carry, and before UK tax. The harness has no tax rules for short positions.

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.170 over the family's 3 trials, against the level 0.95.

| | The rule, net | Bills |
| --- | --- | --- |
| Total return | +51.8% | +52.3% |
| Return a year | +1.8% | +1.8% |
| Volatility | 5.6% | 0.1% |
| Sharpe ratio over bills | +0.03 | |
| Largest drawdown | 23.5% | 0.0% |
| Costs, share of starting capital | 10.1% | |

- **Time in the market:** 16.5%, 24,000 bars. Each of the 200 positions lasted exactly 120 bars.
- **The exposure test:** the rule did better than 54.6% of random entries with the same exposure (null p 0.455).
- **Factors:** the alpha on the five factors and momentum is +0.1% a year, with a standard error of 1.1%.

**The positions.** This table was computed after the test. The first figure is the pair's signed move, before costs and carry. The second is the record's return less bills. The split at 2018 was chosen after the test, to put about half of the decisions on each side.

| Positions | Count | Move, bps (t) | Net excess, bps (t) |
| --- | --- | --- | --- |
| All | 200 | +5.5 (+0.47) | +2.4 (+0.21) |
| Long, after a rise | 103 | −7.6 (−0.51) | −8.0 (−0.54) |
| Short, after a fall | 97 | +19.5 (+1.06) | +13.4 (+0.74) |
| Before 2018 | 110 | +15.7 (+0.88) | +13.2 (+0.74) |
| From 2018 | 90 | −6.9 (−0.49) | −10.8 (−0.77) |

## Did the thesis hold?

**No.** The two refuting results were missed only by a hair: the Sharpe ratio is just above 0, and the rule is just above the median of random entries. Neither differs from chance. The thesis expected a gain from both sides, and only the short side gained. `AUDUSD` fell by 13 basis points on average over the held spans, so the short side's gain fits the currency's fall as well as it fits drift.

**Costs are not the reason.** They came to about 5 basis points of the starting capital for each position. The move before costs has a t-statistic of +0.47, so a free trade would not show the drift either.

**What it says about the euro.** `eurusd-post-ecb-drift-buffered` used the same values and moved +17.3 basis points for each position (t = +2.16) before costs. The cleaner sign here gave a smaller move, not a larger one. So the second central bank does not support the claim that currencies drift after their own bank's decisions. The two means are not far enough apart to show that the euro's is different.

**After the source.** The report's data ends on 2026-12-25, and no RBA decision came after it. So the check after the source holds only bills and says nothing.

## What it had to do without

- **The policy surprise.** The rule reads the sign from the currency's own move. I did not check which Chinese or Japanese releases fall in the same three hours.
- **The years before 2008.** The book holds only bills from August 2003 to February 2008, because the calendar has no RBA decisions then. Those years add no risk and no excess return, so they pull the whole-sample volatility down.
- **More decisions.** From 2024 the RBA meets 8 times a year in place of 11, so new evidence comes slowly.

No further value of the hold or of the reaction is tried here. The report's 24 to 72 hours would be a fourth trial of a family that has found nothing that passes.

## Literature

Issue #1139 already asks for a review of Brooks, Katz and Lustig (2018), so no new literature issue was opened.
