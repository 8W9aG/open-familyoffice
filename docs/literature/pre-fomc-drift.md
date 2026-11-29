# The Pre-FOMC Announcement Drift

**Citation.** David O. Lucca and Emanuel Moench (Federal Reserve Bank of New York). "The pre-FOMC announcement drift". *Journal of Finance* 70(1), 2015, pp. 329–371. [doi.org/10.1111/jofi.12196](https://doi.org/10.1111/jofi.12196). Working paper: [Federal Reserve Bank of New York Staff Report No. 512](https://www.newyorkfed.org/research/staff_reports/sr512.html), September 2011, revised August 2013. The journal details come from Crossref. The authors work at the New York Fed, and the report states that its views are not the Fed's. The data are intraday S&P 500 and futures prices, and the release dates of macroeconomic news. No code is shared.

**Status.** **Planned.** #425 lists a pre-FOMC drift strategy on SPY, at the hourly or daily horizon, which rests on this paper. No code in the repo uses it yet.

**Read.** Read on 2026-11-29 from the Staff Report revised in August 2013, 63 pages. I extracted its text and read the introduction, Sections 1 and 2, in the source's own text. I also read the parts of Section 3 on robustness, data snooping and futures. I read Table 2 where the text quotes it. I skimmed the sections on explanations. I didn't read the 2015 journal version, whose sample may differ, or the Internet Appendix.

## Summary

**Claim.** Since 1994, the S&P 500 has risen by about 49 bps on average in the 24 hours before each scheduled FOMC announcement. That window accounts for about 80% of the period's realised excess return. The return doesn't reverse later, and it isn't found before other macroeconomic news, or in Treasuries and money-market futures. Other major stock markets show it too. Standard asset pricing theory has trouble explaining it.

**Method.**

- **The events.** Scheduled FOMC meetings, from the Fed's calendar. Unscheduled meetings and conference calls are left out. Since 1994, decisions are announced at about 14:15 ET, and the authors find none earlier than 14:10.
- **The window.** From 14:00 on the day before a scheduled announcement to 14:00 on its day, so it ends before the decision. Close-to-close, close-to-14:00 and two-day windows are checks.
- **The test.** A regression of each window's excess return on a dummy for the pre-FOMC window, with Huber–White errors. The intraday sample runs from September 1994 to March 2011, 131 announcements. A daily sample runs from 1960, using the day of each meeting before 1994.
- **The strategy.** Buy the index at 14:00 the day before, sell 15 minutes before the announcement, and hold cash otherwise. The annual Sharpe ratio is $\sqrt{8}$ times the per-meeting one.
- **Checks.** Outliers, and industry and size portfolios. A search across ten kinds of news for the highest t-statistic. Foreign indices, E-mini futures from 1997, Treasuries and money-market futures.

**Findings, as the source reports them.** September 1994 to March 2011, unless stated.

| Setting | Number | Value |
| --- | --- | --- |
| 14:00 to 14:00 before the announcement (Table 2) | mean excess return, t | 49 bps, over 4.5 |
| All other 14:00-to-14:00 windows | mean excess return | under 0.5 bps |
| The pre-FOMC window | yearly excess return, against all other days | 3.89% against 0.88% |
| The strategy | annual Sharpe ratio | 1.14 |
| 14:00 to the close, on the day | mean excess return | about 0 |
| Close to close on the day | mean excess return, annual Sharpe ratio | about 33 bps, 0.84 |
| Close to 14:00 | annual Sharpe ratio | 1.43 |
| The 131 pre-FOMC returns | positive, negative | 98, 33 |
| Pre-FOMC and other windows | standard deviation | about 1.2% each |
| Daily, 1980–1993, the meeting day | mean excess return | 20 bps |
| Daily, 1980–2011 | mean, t, annual Sharpe ratio | 36 bps, 4.86, 0.92 |

## Where the claims go beyond the evidence

**A short sample for a big share.** The 80% share comes from 131 events over 17 years. A small number of events carries a large share of the equity premium, so a few large events can move that share. The authors check outliers and report that the result holds. But a share of the premium is a ratio of two noisy means, and its own error isn't given.

**The search is checked, and it remains a search.** The authors take the largest t-statistic among dummies for ten kinds of news, and find that one as large as theirs is unlikely by chance. That is a real check on one kind of snooping. It doesn't cover the choice of the window, which the paper varies, or the sample's start in 1994.

**No costs, which matter little here.** The strategy trades eight round trips a year in the index or E-mini futures, so costs are small. The paper doesn't charge them.

**The cause is open.** The authors discuss risk, information and liquidity explanations, and find each hard to square with the data. The paper is clear that it documents a pattern it can't fully explain.

**Credit.** The window ends before the decision, so no announcement is in it. The paper checks foreign markets, futures, other assets and other news, and reports where the drift is absent. It states its annualisation, $\sqrt{8}$ times the per-event Sharpe ratio.

## Use in this repo

**The rule, with a point-in-time calendar (point 1).** The macro calendar dataset holds each scheduled FOMC statement (`fomc.statement`, #570, #576). A scheduled meeting is known from 1 January of its year. Its statement has its time: 14:15 ET from 1994 to 2012, and 14:00 from 2013. Its `statement` field is 0 before 1994, when no decision was announced on the day. So a strategy unit can buy SPY at 14:00 the day before, and sell before the statement, with no look-ahead in the dates.

- **Hourly:** Yahoo's hourly bars start on the half-hour, so the bar that starts at 13:30 ends at 14:30, after a 14:00 statement. The nearest trade before the statement is the 12:30 bar's close at 13:30. That shifts the window by half an hour.
- **Daily:** the close-to-close version, on the statement's day, is the paper's own check. It keeps a Sharpe ratio of 0.84 in the paper's sample, and it needs only daily bars, from 1993.

**The record since the sample weakened (point 2, #65).** I ran a rough check on 2026-11-29. It used the macro calendar's parser for the scheduled statement days. It used SPY's daily close-to-close total returns from Yahoo, not in excess of the bill rate. This is my own check, not the paper's, and the window includes each statement's reaction.

| Period | FOMC days | mean return on the day | t |
| --- | --- | --- | --- |
| April 2011 to October 2026 | 124 | 12.2 bps | 1.18 |
| All other days, same period | 3,836 | 5.4 bps | 3.11 |
| 2011–2015 | 38 | 32.2 bps | 1.56 |
| 2016–2020 | 39 | 4.9 bps | 0.38 |
| 2021–2026 | 47 | 2.1 bps | 0.11 |

The paper's close-to-close figure was about 33 bps for 1994–2011. Since 2016, the day's return has been close to that of any other day. That is consistent with the decay that `post-publication-decay.md` predicts. The paper's working version came out in 2011. The 14:00-to-14:00 window could still differ, and #425's run should test it on hourly bars for the last two years.

**How many years the evaluator needs (point 3).** At eight events a year, power depends on the per-event Sharpe ratio. In the paper's sample it was about 0.41 for the 24-hour window, which gives $t = 2$ after about $(2/0.41)^2 \approx 24$ events, or three years. In my check since 2011 it is about 0.11, which needs about $(2/0.106)^2 \approx 360$ events, or about 45 years. That is my own estimate, with normal returns. The soundness checklist gives the same message for events (`docs/soundness.md`, P2): about 60 events detect a 0.5% abnormal return half the time at a 2% volatility. A strategy with a decayed edge of this size can't be told from noise in any record the repo has.

**Against MacKinlay's event study (point 4, `event-studies.md`).** The paper's test is a time-series event study of one asset, the index.

- Its normal return is the constant mean of every other window, which is MacKinlay's constant-mean model with the whole sample as the estimation window. It isn't a separate window before each event.
- Its events never overlap in time, because each is one date for one asset. So MacKinlay's worry about clustering doesn't arise, and neither does the cross-correlation that `event-study-cross-correlation.md` treats.
- Its error is Huber–White, which allows the variance to differ between event and other windows. MacKinlay's fix for a higher variance around events is to estimate it from the cross-section. With one asset, that isn't possible.

**Benchmark (#261).** The strategy is in the market about 8 days a year, and in cash otherwise. Its mean return will be far below buy-and-hold's, so the verdict's comparison with buy-and-hold is the market-neutral question again (`docs/soundness.md`, decision 6). The pool score judges it better, by what it adds at a set risk, because its capital is free on the other days.
