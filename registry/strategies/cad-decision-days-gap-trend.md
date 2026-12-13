# The Canadian dollar on decision days, with the trend of the rate gap

## The claim

On the days when the Bank of Canada or the FOMC announces a policy decision, `CADUSD` moves on the side of the recent change in the gap between the Canadian and the US short rates. So a rule that holds `CADUSD` only on those days, long when the gap rose over the last three months and short when it fell, earns more than bills after spreads and carry.

## The mechanism

- **Rate cycles persist.** A central bank moves its rate in a run of steps of one sign, and it rarely reverses at once. When the Canadian rate rose against the US rate over the last quarter, the next decision of either bank is more likely to widen the gap again than to close it.
- **The market prices the next step only in part.** On a decision day, the decision and its statement resolve what was still uncertain. If the market prices a continuing cycle too little, the surprise on the day tends to have the sign of the cycle, and the pair moves with it. The carry channel says that a currency whose rate rises against the other gains ([review](../../docs/literature/carry.md)).
- **Who loses.** Traders who expect the cycle to pause, or who hedge a decision day without a view, and pay the move.
- **Why only those days.** Holding the pair only on about 16 days a year keeps the carry paid by a short and the spreads small, and avoids the many days when no news on rates comes. The carry-volatility review says that carry trades lose when FX volatility jumps ([review](../../docs/literature/carry-fx-volatility.md)). A one-day hold on a scheduled day takes less of that risk than a held carry position.

## The sources

- **The main source** is the idea "The two central banks' decision days" in section 8 of the research report on `CADUSD` (`docs/tickers/CADUSD.md`, `data_through: 2026-12-11`, written 2026-12-12). The report reads the full history up to its `data_through`, so this idea carries hindsight. It counts as a trial in its family, and the spec sets `source` with `sample_end: 2026-12-11`. So the span after the source is about zero, and the after-the-source check has almost no bars.
- **The decision days** come from the `macro-calendar` dataset: `boc.decision` (each Bank of Canada decision from 5 December 2000, at 09:00 ET, 10:00 from 2013 and 09:45 from 2024) and `fomc.statement` (each FOMC event, with `statement` 1 when the decision was announced that day). A scheduled decision is known from 1 January of its year.
- **The rate gap** is the harness's `carry` of `CADUSD`: the OECD's Canadian three-month interbank rate (`IR3TIB01CAM156N`) less the US one (`IR3TIB01USM156N`), each as known at the bar (`registry/tickers/CADUSD.yaml`).
- **The carry review** (Koijen, Moskowitz, Pedersen and Vrugt) gives the channel from the rate to the currency. It does not test decision days.

Neither literature page gives a sample end or a publication date for this rule, so the split is at the report's `data_through`.

## What the dependency graph says

Section 4 of the report says that the latest build has no usable edge into `CADUSD`. The 2020-01-01 build that this draw suggests has edges into `JPYUSD` and `CHFUSD` only. So the thesis uses no edge, and no edge agrees or disagrees with it.

## The rule

- **Ticker:** `CADUSD`, at the daily horizon. A daily bar is stamped at 00:00 UTC on the day of its close (`open_familyoffice/yahoo_fx.py`). From 2010-08-04, the bar that closes at D+1 00:00 UTC holds the New York day D.
- **When:** hold the pair at a close when a Bank of Canada decision or an FOMC statement falls in the next 24 hours: `before(macro-calendar boc.decision, 24 hours)` or `before(macro-calendar fomc.statement, 24 hours, field statement)`. At other closes, hold bills.
- **Side:** the sign of the change in `carry` over the last 63 bars, about three months: `difference(carry, lag(carry, 63))`. Long when the Canadian rate rose against the US rate, short when it fell. No position when it did not change.
- **Sizing:** the whole book in the one pair.
- **Benchmark:** bills (cash), because the rule holds bills on most days.
- **Parameters:** the window of 24 hours and the 63 bars. Both are fixed before the test, and no other value is tried.

## The result expected, and what refutes it

- **Expected:** a small positive mean on the held days, and a return above bills' after spreads and carry, with a low volatility because the rule is in the market on about 16 days a year.
- **Refuted** if the rule's Sharpe over bills is not above zero after spreads and carry over the whole sample. Also refuted if its return on the held days is not above that of random entries on the same number of days (the harness's random-entry check), and if the harness's verdict is not a pass.
