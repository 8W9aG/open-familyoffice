## In brief

- **Claim:** The dollar rises against the yen in the hour before the Tokyo fix on gotobi days and at the month's end.
- **Rule:** On those days, hold USDJPY long from 09:00 to 10:00 Tokyo time, else bills.
- **Result:** Sharpe -1.07 and +0.7% a year, against bills' +1.8% a year, from 2003 to 2026, with a drawdown of 9.3%; rejected.

## The claim

On Japan's settlement days, the US dollar rises against the yen in the hour before the Tokyo fix at 09:55. Those days are the "gotobi" days (the 5th, 10th, 15th, 20th, 25th and 30th of the month) and the month's last day. A rule that holds USDJPY long from 09:00 to 10:00 Tokyo time on those days, and bills at other times, earns more than bills after costs over Yahoo's hourly sample.

## The mechanism

Japanese banks set the day's customer exchange rate from the interbank price at 09:55 Tokyo time. Importers pay in dollars, and their payments fall due on the 5th, 10th and later gotobi days and at the month's end. So on those days, the dollar orders that banks must fill at the fix are greater than the exporters' sell orders. The banks buy dollars before 09:55 to cover that order imbalance, and the dollar rises into the fix. Ito and Yamada find that the direction of this imbalance is predictable. They also find that the price doesn't reliably revert after the Tokyo fix, unlike after the London fix. The customers who pay the fix rate lose to the rule: they pay for the banks' buying before the fix.

It is an `explore` draw on hourly `fx`. No strategy holds USDJPY on the hourly horizon yet, and no unit tests the Tokyo fix. `usd-european-fix-reversal` tests the European fixes on USDCHF and USDCAD. Krohn, Mueller and Whelan (2021), its source, left the yen out because the yen moves the other way after the London fix.

## The sources

- Ito, T. and Yamada, M. (2016). Puzzles in the Forex Tokyo "Fixing": Order Imbalances and Biased Pricing by Banks. Columbia CJEB Working Paper 352, June 2016, and NBER Working Paper 22820, November 2016. <https://www.nber.org/papers/w22820>. Published as "Puzzles in the Tokyo fixing in the forex market: Order imbalances and Bank pricing", *Journal of International Economics* 109, 214–234, November 2017. <https://doi.org/10.1016/j.jinteco.2017.09.005>. The Columbia PDF was read for the rule and the dates.
  - Its sample: "over 15 years (from January 1999 to December 2013, total of 4111 days)" for the return around the fix (its Figure 6). So its sample end is 2013-12-31, and the harness splits the backtest there. Yahoo's hourly bars start in 2024, so the whole sample is after the source.
  - The days: "It is commonly known that the USD tends to appreciate vis-à-vis the yen around the fixing time. This situation is more evident when large amounts of payments are due, typically on the days of the 5th, 10th, 15th, 20th, 25th, and 30th, (hereafter 5th and 10th days) as well as the end-of-month trading day."
  - The size: "if the switching time is at the moment of the Tokyo fixing (00:55GMT), the average return becomes 1.8bp. This return is slightly above the transaction cost from the bid-ask spread." That is long USDJPY for the five minutes before the fix and short for the five minutes after it, before costs. "The return becomes particularly high at 5th and 10th days (except for the days close to the end of month), and the 31st day of month or the end of month."
  - The window: its regressions read the order imbalance and the return "from 9:00 JST to 9:54 JST", the hour before the fix.

## The exact rule

- Ticker: `USDJPY`, Yahoo Finance's hourly bars. A long position is long the dollar against the yen. It is one of the draw's suggestions.
- Horizon: hourly.
- Hours: `clock(Asia/Tokyo) >= $open and clock(Asia/Tokyo) < $close`, with `open: 8` and `close: 9`. A rule acts at a bar's start and fills at its close (`registry/README.md`, *When a rule acts*). So the rule acts on the 08:00 bar, fills at 09:00 and holds USDJPY to 10:00 Tokyo time. Japan has no daylight saving, so this is always 00:00 to 01:00 UTC. The hour holds the fix at 09:55 and the five minutes after it. The paper finds no steady reversal then, and an hourly bar can't stop at 09:55.
- Days: the rule acts at 23:00 UTC on the day before the Tokyo date. `month_start` and `month_end` read the UTC date of the newest closed bar, the 22:00 UTC bar, which is the day before the Tokyo date. So the gate holds on the Tokyo gotobi days 5, 10, 15, 20, 25 and 30 when `month_start(all)` is 4, 9, 14, 19, 24 or 29. It holds on the month's last Tokyo day when `month_end(all)` is 2.
- Two simplifications, chosen before the test. A gotobi day on a weekend isn't moved to the Friday before it, because Yahoo has no bar then. The month's last trading day is not used when the month ends on a weekend. Only its last calendar day is used, when it is a weekday.
- Score: `price`, with `side: long` and equal weights. The whole book is in USDJPY in the held hour, else bills.
- Benchmark: cash (three-month bills). The rule is in the market about seven hours a month.
- Costs: USDJPY's quoted spread of 1 bp (tastyfx, #1175), and the pair's carry (`fxcarry`).
- The values come from the paper and were not tuned.

## The result expected, and what refutes it

Expected: a positive mean return for the held hour, before costs, of a few basis points. The paper's 1.8 bp is an average over all days for five minutes on each side of the fix, and the gotobi days give more. The rule makes about seven round trips a month, at 1 bp of spread each, so the costs take about 1 to 2 bp of each hour's gain. The net excess over bills is then small and positive, of the order of 0.1 to 0.3% a year. With about 230 held hours in Yahoo's sample, the test can't show it is significant, so the verdict is likely `rejected` on the deflated Sharpe ratio or the sample length, even if the pattern holds.

Refuted: a mean return for the held hours, before costs, that isn't above 0. This says the dollar didn't rise into the Tokyo fix on settlement days in 2024–2026. A positive return before costs that the costs remove refutes the rule as a trade, not the pattern.

## The result

The test: `scripts/backtest.py usdjpy-gotobi-tokyo-fix`, on Yahoo's hourly `USDJPY=X` bars from 2024-02-19 to 2026-12-04 (17,146 periods). Idle cash earned the three-month bill rate, the held pair earned its carry (#1081), and costs came from the quoted spread of 1 bp (#1175).

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95. StepM doesn't reject a zero alpha, and the mean excess over cash is −0.0000038 a period. The book held USDJPY in 0.86% of the hours, under the harness's least exposure of 1%.

| Metric | Strategy, net | Bills |
| --- | --- | --- |
| Total | +5.6% | +12.7% |
| A year | +2.0% | +4.4% |
| Volatility | 1.1% | 0.2% |
| Sharpe ratio | −2.19 | n/a |
| Max drawdown | −0.7% | 0.0% |

The strategy's return is before UK tax, and most of it is the bill rate on the idle book. Costs came to 2.1% of capital, about 1.4 bp for each of the 147 round trips.

**The thesis didn't hold. The dollar fell in the held hour.** The rule held USDJPY in 147 hours from 09:00 to 10:00 Tokyo time. Their mean return, from the record's series, was −3.7 bp, with a standard error of 1.2 bp. This return includes the entry cost of about 0.7 bp, so before costs it was about −3.0 bp. 42% of the held hours gained. The thesis expected a gain of a few basis points before costs, and named a return before costs that isn't above 0 as the refutation. So the pattern that Ito and Yamada found from 1999 to 2013 didn't recur in 2024–2026. It went the other way, with a t-statistic of about −2.6 before costs. That is one hour on 147 days, and in a sample in which the yen had large moves, such as the carry-trade unwind of August 2024. So the result doesn't show that the pattern has reversed for good. It shows that the rule doesn't earn money in this sample.

**After the source.** The source's sample ends on 2013-12-31, so all 17,146 periods are after it. The harness's out-of-sample check reports that the mean excess over cash after the date isn't above 0. The edge didn't hold after the source.

**A first run, corrected.** The first run of the spec read the Tokyo date as the UTC date of the newest closed bar plus one day. On a Monday the newest closed bar is Friday's, so that run also held on the Mondays after a gotobi weekend (the 7th, 12th, 17th and so on) and missed the gotobi Mondays. That gate didn't do what the thesis says. The spec now reads, with `lag(clock(UTC), one)`, when the newest closed bar started. When that bar started at 22:00 UTC, the Tokyo date is its date plus one day. Otherwise it is Friday's bar, and the Tokyo date is its date plus three days. The days and hours of the rule didn't change. The first run's held hours had a mean of −3.9 bp, so the correction didn't change the result.

## What it had to do without

- **A long sample.** Yahoo keeps about 730 days of hourly FX bars, so the test covers 2024–2026 only, with 147 held hours. It can't check the pattern in the paper's own 1999–2013 sample.
- **Minute bars.** The paper finds the rise in the minutes before 09:55. An hourly bar holds from 09:00 to 10:00, so it holds the five minutes after the fix too, and the hour from 09:00 can't separate the slow rise from the spike at the fix.
- **Gotobi days on a weekend.** In Japan, a payment due on a weekend is usually paid on the Friday before it. The rule leaves those days out, as the thesis said. It also leaves out the month's last weekday when the month ends on a weekend. On the few weeks when Yahoo has no Sunday 23:00 UTC bar, the rule can't act for a Monday at all. It held once on the 1st of a month: in this rare case, Friday's last bar starts at 22:00 UTC, so the rule reads Friday's date as the day before Saturday, not Monday.
- **Execution at the fix.** A customer trades at the bank's fix rate, not the market. The rule trades in the market, at the quoted spread.

## Literature issues

- Issue #1876: a review of Ito and Yamada (2017), the source.

## Rerun on Dukascopy's history from 2003 (2026-12-18, #3287)

The pairs now read Dukascopy's hourly mid bars (`dukascopy`), not Yahoo's. The test spans 2003-05-05 to 2026-12-18, 147,524 hourly periods. Yahoo's history started on 2024-02-19.

| | Yahoo, from 2024 | Dukascopy, from 2003 |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.0% | -0.3% |
| Sharpe ratio, net | -2.14 | -2.08 |
| Maximum drawdown | -0.7% | -19.8% |
| Costs, of capital | 2.1% | 43.7% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The longer test agrees with the short one: the rule does not beat bills after costs over 23 years.

## Rerun at the quoted spread (2026-12-20, #3296)

A fill on these pairs now pays the bar's own quoted spread, or the registry's minimum when that is wider (`open_familyoffice/costs/quotes.py`). Before, a fill before 2024 paid an estimate from the bars' ranges, which is mostly volatility. Both runs use the same bars, 2003-05-05 to 2026-12-18, 147,524 hourly periods.

| | Estimated spread before 2024 | Quoted spread |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -0.3% | +0.9% |
| Sharpe ratio, net | -2.08 | -0.96 |
| Maximum drawdown | -19.8% | -7.0% |
| Costs, of capital | 43.7% | 20.2% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The costs are lower at the quoted spread, but the verdict does not change. So the high estimate was not the cause of the rejection.

## Rerun with uncapped fills (2026-12-23, #3910)

The harness cut each fill on a Dukascopy bar to 10% of the bank's own volume, read as units of the currency. So a position was built in slices over many hours, and each slice paid the minimum commission. A bank's own volume isn't the market's, so it no longer caps a fill (`open_familyoffice/costs/quotes.py`). Both runs use the same bars and the same rule.

| | Capped fills | Uncapped fills |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +0.9% | +0.7% |
| Sharpe ratio, net | -0.96 | -1.07 |
| Maximum drawdown | -7.0% | -9.3% |
| Costs, of capital | 20.2% | 23.7% |
| Mean gross exposure | 0.7% | 0.9% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The verdict does not change.
