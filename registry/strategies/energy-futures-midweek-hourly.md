# Energy futures held from Tuesday's close to Friday's close

## In brief

- **Claim:** Energy futures earn more from Tuesday's close to Friday's close than over the weekend and Monday.
- **Rule:** Hold CL, HO and NG long in equal weights from Tuesday's close to Friday's close, found from the EIA report's release, else bills.
- **Result:** Sharpe -0.31 against buy and hold's +0.13 from 2024 to 2026, with a drawdown of 45% against 35%; rejected.

## The claim

Crude oil, heating oil and natural gas futures earn more from Tuesday's close to Friday's close than from Friday's close to Tuesday's close. So a rule that holds `CL`, `HO` and `NG` long only over the middle of the week, and bills over the weekend and Monday, earns a higher Sharpe ratio than holding the three futures all week.

## The mechanism

- **Monday is the weak day in two energy reports.** The research report on `CL` finds Monday's mean daily return the lowest, −0.131% ± 0.077%, and Thursday's (+0.162% ± 0.073%) and Friday's (+0.173% ± 0.064%) the highest (`docs/tickers/CL.md`, section 4). The report on `HO` finds the same low Monday (−0.217% ± 0.074%) and a high Wednesday and Thursday (`docs/tickers/HO.md`, section 4).
- **A possible reason, not tested here.** News over the weekend can't be traded until Sunday evening, and holders of a long position bear it. Hedgers who sell ahead of the weekly EIA report on Wednesday, and buy back after it, would also put a pattern into the week. Neither reason is from a source that this repo has reviewed. So the thesis rests on the reports' tables only.
- **Who loses.** Holders who keep a long position over the weekend and Monday, if the pattern is real.

## The sources

- **The main source** is the idea "Skip the start of the week" in section 8 of the research report on `CL` (`docs/tickers/CL.md`, `data_through: 2026-12-15`). The report calls it a weak idea from its own table only, in a table of 17 means that nobody chose in advance. It reads the full history up to its `data_through`, so the idea carries hindsight. It counts as a trial in its family, and the spec sets `source` with `sample_end: 2026-12-15`. Yahoo's hourly bars start about 730 days before the test, so nearly all of the test is inside the report's sample, and the span after the source is about zero.
- **The report's own check.** The idea is "also refuted if `NG` and the gasoline future show no such pattern". `NG` is in neither report, so it gives a part of the test that the reports did not see. The repo has no gasoline future (`RB`) registered, so the test can't read it. `HO` and `CL` move together, so `HO` does not confirm `CL`, as the `CL` report says.
- No literature page in `docs/literature/` covers a day-of-the-week effect in commodity futures. This unattended run did not search for one.

## What the dependency graph says

Section 4 of both reports says that the latest build has no usable edge into `CL` or `HO`. The draw's suggested edges, from the build as of 2020-01-01, go into `MGC`, `6E` and `HE`, not into energy futures. So the thesis uses no edge.

## The rule

- **Tickers:** `CL`, `HO` and `NG`, at the hourly horizon, in equal weights, long only.
- **When:** the grammar has no weekday operator. The rule finds the week from the EIA's Weekly Petroleum Status Report (`macro-calendar/wpsr.release`), usually released on Wednesday at 10:30 New York time and known from the day before. At each hourly bar, it holds the three futures for the next bar when a release falls within 19 hours after the bar's start, or within 53 hours before it. In a normal week, that holds the futures from Tuesday's last bar to Friday's last bar: from Tuesday's close to Friday's close, as the idea says. In a week with a holiday, the release moves to Thursday, and the held span moves one day later with it.
- **Else:** bills.
- **Benchmark:** the three futures, bought and held in equal weights.
- **Parameters:** 19 and 53 hours. They come from the clock: they put the held span on Tuesday's close and Friday's close, and no other value is tried.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio above that of the three futures held all week, with about 60% of the time in the market.
- **Refuted** if the rule's Sharpe ratio is not above the benchmark's, after spreads and rolls. Also refuted if the held hours' mean return of `NG` alone is not above its mean in the other hours, because `NG` is the part that the reports did not see. The harness's verdict must also not be a rejection. A test of about 100 weeks has little power for an edge of this size, so a pass would still be weak evidence.

## The test

`scripts/backtest.py energy-futures-midweek-hourly` ran the spec on Yahoo's hourly bars of `CL=F`, `HO=F` and `NG=F` from 2024-07-15 to 2026-12-16, 13,956 hourly periods. The record is `backtests/energy-futures-midweek-hourly.json`.

- **The held span.** The rule opened 125 positions. 104 of them opened on the first bar after Tuesday's close (Tuesday 18:00 New York time), and the others one day later, in weeks when the EIA report came on Thursday. 87 of them closed before Friday's last hour, and 32 held over the weekend, in weeks with a late report or a short Friday session. So the held span is Tuesday's close to Friday's close within about an hour, as the thesis says, except in holiday weeks.
- **Net result:** −9.4% a year and a Sharpe ratio of −0.31, against +0.6% a year and +0.13 for the three futures bought and held, with a drawdown of 44.7% against 35.4%. It was in the market 57% of the time. Costs summed to 48% of capital, on spreads estimated from the hourly ranges (#1175).
- **Verdict: rejected.** It failed the deflated Sharpe ratio (0.31 against 0.95), StepM, and the excess over the benchmark after costs and tax. It passed the look-ahead oracle and the drawdown cap.
- **After the source:** the record has 18 hourly periods after 2026-12-15, too few to judge. Nearly all of the test is inside the report's sample.
- **Gross, by future.** From the stored bars, the mean hourly return in the held hours, against the other hours: `CL` +0.61 ± 0.66 bp against −0.70 ± 0.84 bp; `HO` +0.23 ± 0.86 bp against +0.83 ± 1.02 bp; `NG` +1.44 ± 1.08 bp against +0.79 ± 1.17 bp. These are close-to-close returns of Yahoo's unadjusted front month, without bars that moved more than 15%, so they are rough. No difference is near two standard errors. `HO`, which the report found weak on Monday, was weaker in the held hours here.

## Did the thesis hold?

No. The rule's Sharpe ratio is below the benchmark's, so the first test refutes the thesis. `NG`, the part that the reports did not see, did a little better in the held hours, so the second test does not refute it. But the gap is 0.65 bp an hour with a standard error of about 1.6 bp, which is no evidence for the pattern. The benchmark's mean return was higher in the held hours (+0.22 bp an hour against +0.09 bp), but that gross gap is about 1.2% of capital over the test. That is far less than the 48% that the range-estimated costs took.

## What it had to do without

- **A short sample.** Yahoo keeps about 730 days of hourly bars, so the test has about 125 weeks. The report's Monday mean was 1.7 standard errors from zero over 26 years. A test of 2.4 years can't confirm an edge of that size.
- **A weekday operator.** The grammar has none, so the rule reads the week from the EIA report's release time. In holiday weeks, the held span moves by a day.
- **True spreads.** The futures' spreads are estimated from hourly ranges, which mostly measure volatility (#1175). A rule that trades twice a week pays that estimate 250 times a year on each of three futures.
- **The gasoline future.** The report's check names it, but the repo has no `RB` registered.

## Literature issues opened

None. The thesis rests on the repo's own research reports, and cites no outside source.
