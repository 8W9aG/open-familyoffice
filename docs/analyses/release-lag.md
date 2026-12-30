# Which companies file their earnings 8-K after the release (#2696)

`sec-edgar` times an earnings release by its 8-K under Item 2.02. Its field `8-K 2.02 close` is the first New York close that can react. When a company files after the close for a release that came before it, that field is a session late. #2696 found this for Charles Schwab. This study asks which S&P 100 companies do it, and which rules it touches.

## Decisions

- **Three companies are late filers: `BRK-B`, `FCX` and `SCHW`.** The text of `sec-edgar` names them.
- **`8-K 2.02 close` stays the SEC's clock.** It is late for these companies, never early, so it leaks nothing. No free source gives the release's time well enough to change it.
- **No strategy needs a rerun.** With the earlier closes, `pead-sp100-sue` gives the same return in every period.

## The method

`scripts/release_lag_study.py` reads the universe of `pead-sp100-sue`. It takes each release that the SEC accepted on a weekday, at or after 16:00 in New York. A company is a late filer when it has four or more of these, and two sources each say that at least half came early:

- **The price.** The stock's return less that of `SPY` is larger, in absolute value, on the filing day than on the day of `8-K 2.02 close`.
- **Alpha Vantage.** `alpha-vantage-earnings` puts the report at an earlier close than the 8-K does.

A first look at the same data came before this rule, so the rule is not a blind test. The thresholds are this repo's choice. The lines are in [release-lag.jsonl](release-lag.jsonl), one for each company.

## The result

There are 2,080 such releases, from 93 companies. In 378 of them (18%) the filing day moved more. For the 90 companies that are not late filers the share is 17%. A quiet release gives either day the larger move by chance, so the price alone shows no habit.

| Company | Releases after the close | Moved more on the filing day | Earlier in Alpha Vantage | Median move, filing day | Median move, reacting day | Surprise bars that change |
| --- | --- | --- | --- | --- | --- | --- |
| `SCHW` | 20 | 17 | 17 | 3.18% | 0.96% | 0 of 16 |
| `BRK-B` | 15 | 9 | 14 | 0.86% | 0.71% | 9 of 26 |
| `FCX` | 10 | 6 | 9 | 2.97% | 2.33% | 0 of 46 |

- **`SCHW`** is the clear case. Its filing day moves three times as much as the next one.
- **`BRK-B`** releases its results on a Saturday, and files the 8-K one or more sessions later. Its moves are small, so the price says little.
- **`FCX`** filed late from 2015 to January 2020. Its later results 8-Ks came before the close.
- **`HAL`** misses the rule. Alpha Vantage puts all 7 of its releases earlier, but only 3 moved more on the filing day.

**Alpha Vantage can't replace the SEC's clock.** It puts 12 of 38 releases of `COST` and 12 of 24 of `AIG` at an earlier close. But these stocks move on the day after the 8-K: a median of 2.38% against 0.54% for `COST`, and 2.78% against 1.00% for `AIG`. So its session is wrong for them, and a clock set from it would read the future.

**The period of report doesn't help either.** The 8-K's header gives a day with no session. On 2026-12-29 it was the day of acceptance for all 21 of Schwab's filings. It came before that day for all 36 of Berkshire's.

## The rules that read it

`pead-sp100-sue` and the other post-earnings rules stamp a surprise at the later of two times: `8-K 2.02 close`, and the time that the quarter's EPS is known. The EPS comes from the 10-Q or 10-K, which is often weeks after the release. So an earlier release time changes few surprise bars: 13 of 2,633 over the 93 companies, and 9 of 88 for the late filers.

This corrects #2696. It said that these rules enter `SCHW` a day after the news. In all 16 of its surprise bars, the 10-Q decides the time.

`--backtest` evaluates `pead-sp100-sue` again, at the time of its record, with each late filer's earlier closes. It writes no record. This table is from 2026-12-29, before the fix of #4916:

| Run | Verdict | DSR | Periods that differ, of 3,805 |
| --- | --- | --- | --- |
| As it is | candidate | 0.9716 | |
| With the earlier closes | candidate | 0.9716 | 0 |
| Control: no filings of the three companies | candidate | 0.9724 | 2,611 |

**After the fix of #4916, the answer is the same.** I ran the strategy again on 2026-12-30, without the judging. With the earlier closes, 0 of its 3,811 periods change. With no filings of the three companies, 224 change.

The control shows that the run reads these filings. So none of the late filers' bars that move changed what the strategy held. The other post-earnings strategies were not run. The change stays out of the data, so their records don't change.

The study counts the surprise bars from each quarter's first filed EPS. It also found a separate fault: a release could pair with the quarter before the one that it reports. #4916 fixed it. The counts of bars on this page are from after the fix. Before it, 20 of 2,657 bars changed, and 14 of 90 for the late filers.

## Limits

- The universe is the S&P 100's. Other companies in `sec-edgar` were not read.
- A company with prices only from Alpha Vantage, such as a departed member, has no line.
- A late 8-K that comes before the close is not counted. Its reacting close can still be a day late.
