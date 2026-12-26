# Post-FOMC directional drift in metal futures

Draw `draw-1207145119`: a revise draw for `metals-fomc-statement` (hourly, futures). It is the seventh trial in the family `metals-macro-announcement`, and the six earlier units stay published unchanged. This thesis was written before any test.

## In brief

- **Claim:** Metal futures drift directionally after scheduled FOMC statements in line with 10-year Treasury futures' reaction.
- **Rule:** Hold GC, SI and HG for 48 hours from 16:00 ET after each FOMC statement in the sign of ZN's 48-bar return, else bills.
- **Result:** Return -5.5% a year against bills' +4.2% from 2024 to 2026, Sharpe -0.94, with a drawdown of 14%; rejected.

## What failed in `metals-fomc-statement`

Trial 6 (`metals-fomc-statement`) held COMEX gold (`GC`), silver (`SI`) and copper (`HG`) unconditionally long from 13:00 to 16:00 ET across each scheduled FOMC statement and press conference (`before(2) or after(1)`). It was rejected: after costs and before UK tax it returned −3.5% a year against bills' +4.2% (Sharpe −1.31, DSR 0.000), losing an average of −0.94% a meeting (`t = −2.07`, only 5 of 19 meetings positive). Returns were negative before costs too, so spreads were not the primary cause. It also failed the harness's position check: holding only three hours a meeting gave 0.41% mean gross exposure, below the 1% floor.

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

## The result

The test: `scripts/backtest.py metals-post-fomc-drift --family`, on Yahoo Finance's hourly continuous futures from 2024-07-17 to 2026-12-07 (13,738 periods), with idle cash at the three-month bill rate (`DTB3`) and IBKR futures costs on the range estimate of the spread (#1175). Because `side: sign` takes short positions, the UK tax check marks the run as before tax. All six earlier members of `metals-macro-announcement` were rerun with it so each record counts 7 trials; all six stayed `rejected`.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.002 against 0.95 over 7 trials. StepM does not reject a zero alpha. The mean excess return over cash after costs is −0.000016 a period, failing the excess check. The **position check passes** — mean gross exposure rose from 0.41% (`metals-fomc-statement`) to 5.95%, clearing the 1% floor — and the look-ahead oracle passes. Trading speed fails because the return before costs is already negative, so costs consume all of the gross Sharpe ratio.

| Metric | This unit, net (trial 7, before tax) | `metals-fomc-statement`, net (trial 6) | Cash (`DTB3`) |
| --- | --- | --- | --- |
| Total | −12.6% | −8.1% | +10.4% |
| A year | −5.5% | −3.4% | +4.2% |
| Volatility | 11.1% | 5.7% | 0.2% |
| Sharpe ratio | −0.82 | −1.31 | |
| Sortino ratio | −1.03 | −1.40 | |
| Max drawdown | −15.1% | −11.2% | 0.0% |
| Mean gross exposure | 5.95% | 0.41% | |
| Costs, a share of capital | 10.2% | 3.1% | |

**The thesis did not hold.** Its refutation was a mean excess over cash at or below zero after costs, or a pre-cost return at or below zero. Both failed. Even before costs, the strategy lost an average of −0.61% per FOMC window (standard deviation 2.59%, `t = −1.03`), winning only 6 of the 19 post-FOMC windows. Every metal lost before costs when aligned with `ZN`'s 48-bar sign: `GC` averaged −0.28% per meeting, `SI` −0.93% and `HG` −0.69%.

**Per-meeting and signal decomposition.** Across the 19 scheduled FOMC windows (2024-07-31 through 2026-10-28):

- **Weak bond drift in `ZN` itself:** `ZN`'s own 48-hour post-FOMC move continued in the direction of its 48-bar entry return in 10 of 19 meetings, averaging only +0.14% (`t = +1.06`) — statistically indistinguishable from zero over 19 events.
- **Long-side failure and macro-regime conflation:** Splitting the held bars by position sign shows that short bars (482 hours) earned +5.38% cumulatively before costs, whereas long bars (337 hours) lost −16.08%. Several dovish/flight-to-safety bond rallies (2024-07-31, 2025-03-19, 2025-05-07 and 2025-07-30) coincided with metals falling — a rolling 48-bar `ZN` rally conflates pure dovish rate shocks (which help non-yielding metals) with growth-scare bond rallies (which hurt industrial-linked copper and silver).
- **Whipsaw turnover near zero:** On 8 of the 19 meetings, `ZN`'s trailing 48-bar return hovered near zero and flipped sign inside the 48-hour window (40 intra-window sign flips in total, including 11 on 2026-01-28 during a −17.1% metals sell-off that cost −5.31% gross and 6 on 2026-10-28 that cost −3.93% gross). Those flips inflated costs to 10.2% of capital (`0.75%` mean hourly turnover) on top of negative gross returns.
- **Unconditional post-FOMC comparison:** Holding `GC`, `SI` and `HG` unconditionally long over the same 48-hour post-FOMC window also lost before costs (−1.21% per meeting, `t = −1.13`, 10 of 19 positive).

**After the source.** Brooks, Katz and Lustig's (2018) baseline sample ends on 2008-10-29, so all 13,738 periods fall after the source. Over this out-of-sample span the harness records a Sharpe ratio of −0.45 against bills' +23.43 and a mean excess of −0.002% a period (`after the source` warning). As noted in the thesis, Brooks, Katz and Lustig tested U.S. Treasury yields over multi-week horizons, not COMEX metals over 48 hours; in this 2024–2026 sample, that bond-drift mechanism did not transmit profitably into metal futures.

**What the family shows after seven trials.** Seven trials have now tested COMEX metals before, across and after CPI, payrolls and FOMC announcements — both unconditionally long and directionally conditioned on 10-year Treasury futures. All seven are rejected. In Yahoo's 2.4-year hourly record, neither an announcement risk premium nor a bond-driven post-FOMC drift is present in the metals; further work in this family requires a multi-decade hourly futures dataset and cleaner high-frequency monetary policy surprises.

## What it did without

- **A long hourly futures record.** Yahoo caps hourly bars at roughly 730 days (19 FOMC meetings), leaving low power and zero overlap with historical crisis windows (`crisis windows` warning).
- **Quoted spreads and roll-adjusted series.** `GC`, `SI`, `HG` and `ZN` use Yahoo's unadjusted front-month continuous series (including roll jumps, #464) and high-low range spread estimates (#1175).
- **Clean high-frequency monetary policy surprises.** A rolling 48-bar `ZN` return mixes pre-meeting bond moves and growth scares with the 14:00 ET FOMC shock and whipsaws whenever the 48-bar change is near zero.
- **UK short-position tax modelling.** Shorts are evaluated before tax and charged a flat 0.20%/year default borrow fee warning (#554).

Both `databento-cme-globex` (multi-year hourly COMEX/CBOT bars and top-of-book quotes) and `us-monetary-policy-event-study-database` (FRBSF Bauer–Swanson 30-minute policy surprises) are recorded under `wanted` in the YAML.

## Literature issues opened

- #2141: Review Neuhierl & Weber (2018), *Monetary Momentum* (NBER WP 24748).

Existing literature issues cover the other cited works: #1139 holds Brooks, Katz and Lustig (2018), and #1112 holds Elder, Miao and Ramchander (2012).
