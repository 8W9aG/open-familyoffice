# The Australian dollar keeps moving with its RBA reaction

Draw `draw-0102025211`: an explore draw for an hourly strategy in the FX market. This thesis was written before any test.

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
