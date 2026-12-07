# Post-FOMC directional drift in metal futures

Draw `draw-1207145119`: a revise draw for `metals-fomc-statement` (hourly, futures). It is the seventh trial in the family `metals-macro-announcement`, and the six earlier units stay published unchanged. This thesis was written before any test.

## What failed in `metals-fomc-statement`

Trial 6 (`metals-fomc-statement`) held COMEX gold (`GC`), silver (`SI`) and copper (`HG`) unconditionally long from 13:00 to 16:00 ET across each scheduled FOMC statement and press conference (`before(2) or after(1)`). It was rejected: after costs and tax it returned −3.5% a year against bills' +4.2% (Sharpe −1.31, DSR 0.000), losing an average of −0.94% a meeting (`t = −2.07`, only 5 of 19 meetings positive). Returns were negative before costs too, so spreads were not the primary cause. It also failed the harness's position check: holding only three hours a meeting gave 0.41% mean gross exposure, below the 1% floor.

Across all six earlier trials in `metals-macro-announcement`, every rule took an unconditional long position betting on an ex-ante announcement risk premium around CPI, payrolls or FOMC statements. None survived.

## The claim

Metal futures do not earn an unconditional long premium across scheduled FOMC statements; instead, once the statement and press conference finish, they drift directionally over the next 48 hours in the same direction as the U.S. Treasury market's monetary policy reaction. Going long `GC`, `SI` and `HG` after a dovish FOMC reaction (10-year Treasury note futures `ZN` up over the preceding 48 bars, yields down) and short after a hawkish reaction (`ZN` down, yields up) from 16:00 ET on FOMC day to 16:00 ET two days later earns a positive excess return over three-month Treasury bills after costs.

## The mechanism

Brooks, Katz and Lustig (2018) document a pronounced post-FOMC announcement drift in U.S. Treasury markets: while the expectations hypothesis holds roughly on FOMC day, longer-term Treasury yields continue drifting in the direction of the monetary policy surprise over the days following the statement. Their mechanism is slow-moving capital combined with inelastic short-run intermediary demand. Retail and institutional bond-fund investors respond sluggishly to salient Federal Reserve decisions, redeeming or buying bond funds over the days after the meeting rather than instantaneously at 14:00 ET; dealers with limited short-run risk-bearing capacity absorb those gradual flows only with further price movement. Neuhierl and Weber (2018) similarly find post-FOMC return continuation aligned with the sign of the monetary policy surprise.

COMEX gold and silver carry no yield, so their opportunity cost is driven directly by U.S. real interest rates and the dollar, while copper also responds to U.S. monetary policy and growth expectations (Elder, Miao and Ramchander 2012). Holding unconditionally long across the 14:00 ET statement conflates hawkish shocks (rising yields, falling metals) with dovish shocks (falling yields, rising metals) and crosses wider release-hour spreads. Waiting until 16:00 ET — after both the 14:00 ET statement and the 14:30–15:30 ET press conference have closed — and trading `GC`, `SI` and `HG` in the direction of `ZN`'s post-announcement move captures the continuation of yield pressure transmitted from slow-moving bond flows. The counterparty losing to the rule is the sluggish allocator rebalancing bond and macro exposure over the days after the statement, together with unconditional long holders caught on the wrong side of hawkish meetings.

Widening the post-announcement window from 3 hours to 48 clock hours (roughly 46 CME Globex hourly bars per meeting, or ~6% mean gross exposure across 19 meetings) directly resolves `metals-fomc-statement`'s 0.41% exposure failure while still closing flat at 16:00 ET on Friday after Wednesday statements, avoiding weekend gap risk.

## The sources

- Brooks, J., Katz, M. and Lustig, H. (2018, rev. 2019). Post-FOMC announcement drift in U.S. bond markets. NBER Working Paper 25127, released October 2018, revised April 2019. Their baseline FOMC target-change / Kuttner surprise sample ends 2008-10-29 (with robustness extensions noted through 2015-03-15). Published: 2018. #1139 holds its review. It studies U.S. Treasuries, not metals; this trial tests whether that post-FOMC bond drift transmits into metal futures.
- Elder, J., Miao, H. and Ramchander, S. (2012). Impact of macroeconomic news on metal futures. *Journal of Banking & Finance* 36(1), 51–65. Sample: 2002–2008 (sample end: December 2008). Published: 2012. #1112 holds its review.
- Neuhierl, A. and Weber, M. (2018). Monetary momentum. NBER Working Paper 24748, June 2018. Baseline sample: 1994–2009. Not yet covered in `docs/literature/` or an open issue; a literature issue will be opened with the write-up.

## The exact rule

- **Trade (`tickers`):** `GC`, `SI` and `HG` (COMEX gold, silver and copper continuous futures on Yahoo Finance hourly bars).
- **Read (`reads`):** `ZN` (CBOT 10-year U.S. Treasury note continuous futures on Yahoo Finance hourly bars, read-only, never traded).
- **Calendar dataset:** `macro-calendar`, symbol `fomc.statement`, field `scheduled` (14:00 ET, known from 1 January of each year — no look-ahead).
- **When:** `after(exit_hours) and not after(entry_hours)` on `fomc.statement` (`scheduled`), with `entry_hours: 2` and `exit_hours: 50`. Because Yahoo hourly bars are stamped at bar start and become visible one hour later at bar close (`HOURLY_BACKFILL`), at `16:00 ET` — the first decision where `after(2)` is false and `after(50)` is true — both the 14:00–15:00 ET statement bar and the 15:00–16:00 ET press-conference bar are closed and visible. The strategy holds for 48 clock hours through the 15:00 ET decision two days later and exits at 16:00 ET on day +2.
- **Score:** `return(ticker(ZN), lookback)` with `lookback: 48` (hourly bars). Because CME Globex trades 23 hours a day (about 46 hourly bars per 48 clock hours), a 48-bar lookback includes the 14:00 ET FOMC statement and press conference at every decision across the entire 48-hour holding window — even at the final held bar (45 bars after entry), 48 bars back sits at 12:00–13:00 ET on FOMC day, before the statement. That keeps the sign anchored to the FOMC Treasury move rather than flipping on hourly noise unless the bond market reverses the entire announcement move.
- **Sizing:** `weights: equal`, `side: sign` — `+1/3` each in `GC`, `SI` and `HG` when `ZN`'s 48-bar return is positive, `−1/3` each when negative, and three-month Treasury bills (`DTB3`) outside the window or when `ZN`'s return is exactly zero.
- **Parameters:** `entry_hours: 2`, `exit_hours: 50`, `lookback: 48`.
- **Benchmark:** `cash` (`DTB3`).
- **Family:** `metals-macro-announcement` (trial 7).
- **Tax note:** Because `side: sign` takes short positions, the harness evaluates net returns before UK tax.

## The result expected, and what refutes it

Expected: about 19 scheduled FOMC windows across Yahoo's ~2.4 years of hourly futures bars; mean gross exposure near 6% (clearing the 1% position check that `metals-fomc-statement` failed); low turnover (~1 round trip per meeting, so costs stay well under Carver's 33% trading-speed ceiling); positive mean return before costs across the held post-FOMC windows; and a positive mean excess return over cash (`DTB3`) after costs.

Refuted if the mean excess return over cash after costs is at or below zero, if the return before costs is at or below zero (indicating metals reverse or ignore the FOMC Treasury reaction rather than drifting with it), or if costs consume more than a third of the Sharpe ratio before costs. With about 19 meetings and seven trials in the family, achieving a deflated Sharpe ratio of 0.95 is unlikely even if a real effect exists, so a positive excess with a low DSR would be weak evidence rather than proof.
