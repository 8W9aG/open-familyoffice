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
