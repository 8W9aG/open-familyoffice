# The Canadian dollar on decision days, with the trend of the rate gap

## In brief

- **Claim:** On Bank of Canada and FOMC decision days, CADUSD moves on the side of the three-month change in the rate gap.
- **Rule:** Hold CADUSD on the close before each decision, long when the rate gap rose over 63 bars and short when it fell.
- **Result:** Sharpe −0.28 over bills from 2003 to 2026, in the market 5.7% of days, with a drawdown of 14.6%; rejected.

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

- **Ticker:** `CADUSD`, at the daily horizon. A daily bar is stamped at 00:00 UTC on the day of its close (`open_familyoffice/data/markets/yahoo_fx.py`). From 2010-08-04, the bar that closes at D+1 00:00 UTC holds the New York day D.
- **When:** hold the pair at a close when a Bank of Canada decision or an FOMC statement falls in the next 24 hours: `before(macro-calendar boc.decision, 24 hours)` or `before(macro-calendar fomc.statement, 24 hours, field statement)`. At other closes, hold bills.
- **Side:** the sign of the change in `carry` over the last 63 bars, about three months: `difference(carry, lag(carry, 63))`. Long when the Canadian rate rose against the US rate, short when it fell. No position when it did not change.
- **Sizing:** the whole book in the one pair.
- **Benchmark:** bills (cash), because the rule holds bills on most days.
- **Parameters:** the window of 24 hours and the 63 bars. Both are fixed before the test, and no other value is tried.

## The result expected, and what refutes it

- **Expected:** a small positive mean on the held days, and a return above bills' after spreads and carry, with a low volatility because the rule is in the market on about 16 days a year.
- **Refuted** if the rule's Sharpe over bills is not above zero after spreads and carry over the whole sample. Also refuted if its return on the held days is not above that of random entries on the same number of days (the harness's random-entry check), and if the harness's verdict is not a pass.

## The test

`uv run python scripts/backtest.py cad-decision-days-gap-trend`, one run, on daily bars from 2003-12-17 to 2026-12-12 (5,979 bars), with spreads, the `ibkr-fx` commission and carry. The record is `backtests/cad-decision-days-gap-trend.json`. The test waited for #2898: the Bank of Canada's pages refused the `boc.decision` pull, and the fetcher now reads the Bank's RSS feeds. The decisions from the feeds are the same 212 days to 2026-10-28 as the stored record, and they add 9 December 2026.

## The result

| | The rule | Bills (cash) |
| --- | --- | --- |
| Total return | +31.5% | +51.4% |
| Return a year | +1.2% | +1.8% |
| Volatility | 2.3% | 0.2% |
| Sharpe ratio over bills | −0.26 | — |
| Largest drawdown | 13.4% | 0.0% |

- **Verdict: rejected.** The deflated Sharpe ratio is 0.110, against the level 0.95, over 1 trial. StepM at a family-wise error of 10% does not reject a zero alpha. The mean excess over the benchmark after costs is −0.0023% a day.
- **Time in the market: 5.7%,** 342 days in 23 years, about 15 a year, as the thesis expected.
- **The exposure test.** On its held days, after the costs of each exit, the rule lost 0.040% a day against bills, with an in-market PSR of 0.10. Random exposure of the same size did at least as well on 95% of draws (null p 0.951).
- **Costs** came to 28% of capital over the 23 years. The trading-speed warning says that they take 50% of the Sharpe ratio before costs. So the signal before costs is near zero too, and costs alone don't explain the result.
- **After the source:** one bar after the report's `data_through` of 2026-12-11, under the 36 needed, so the check can't judge.
- **Tax:** the rule holds short positions, which the tax rules don't cover, so the result is before tax.

**Did the thesis hold?** No. The rule's return is below that of bills, and its held days earn no more than random days. The sign of the rate gap's change gave no edge on decision days. This agrees with `cad-rate-gap-change`, which held the same side on every day and was rejected too.

## What it had to do without

- **The market's expected rate path.** The surprise on a decision day is the decision less what the market priced. Overnight index swaps or rate futures give that price. The rule reads only past monthly interbank rates, known about a month late.
- **Intraday bars.** The daily bar holds the decision with the rest of the day's moves. Hourly bars around 09:45 ET and 14:00 ET would isolate the decision.
- **No span after the source.** The idea comes from a report with `data_through` 2026-12-11, so the test is all in sample to the report.

## Literature

No literature issue was opened. The carry review (`docs/literature/carry.md`) and the carry-volatility review (`docs/literature/carry-fx-volatility.md`) cover the channel, and the research report is in the repo.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.20% | +1.02% |
| Sharpe ratio, net | -0.256 | -0.332 |
| Maximum drawdown | -13.4% | -14.5% |
| Costs, of capital | 28.1% | 31.9% |
| Deflated Sharpe ratio | 0.110 | 0.056 |

The verdict does not change.

## Rerun with no hole in the interbank rates (2027-01-01, #2764)

ALFRED kept no vintage of the OECD's interbank rates for months at a time. The store now dates each value in such a hole by the series' usual lag, which is an estimate. The old run read a stale rate where ALFRED kept no vintage: until 2018 for the euro, for months in 2013 and 2014 for the other currencies, and in 2022 and 2023 for the franc. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.02% | +1.14% |
| Sharpe ratio, net | −0.332 | −0.281 |
| Maximum drawdown | −14.5% | −14.6% |
| Deflated Sharpe ratio | 0.056 | 0.089 |

The verdict does not change.
