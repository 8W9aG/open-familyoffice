# Aggregate bonds out for twenty days after a hawkish FOMC day

Draw `draw-1226201318`: an explore draw for `strategies` in `bonds` at the `daily` horizon. We wrote this thesis before any test.

## Claim

Stepping out of `AGG` (iShares Core U.S. Aggregate Bond ETF) into three-month Treasury bills for 20 trading days after a hawkish FOMC statement day improves risk-adjusted performance. It raises the net Sharpe ratio and cuts the largest drawdown against `AGG` bought and held.

## Mechanism

Brooks, Katz and Lustig (2018) document a post-FOMC announcement drift in U.S. bond markets. On the day of a scheduled Federal Open Market Committee decision, bond prices move only part of the way toward their eventual level. Over the next 20 to 50 trading days, yields keep drifting in the direction of the FOMC-day shock.

Their mechanism combines slow-moving retail capital with limited dealer balance-sheet capacity. When the Fed surprises bond investors hawkishly, aggregate bond prices fall on statement day. Retail and institutional bond-fund holders react with a lag and redeem shares over the following weeks. Fund managers sell bonds to meet those redemptions, and primary dealers absorb that extra supply only at lower prices. `AGG` tracks the Bloomberg U.S. Aggregate Bond Index, the main benchmark for U.S. investment-grade bond mutual funds, so it sits directly in the path of those redemptions.

Who loses to the rule: buy-and-hold aggregate bond investors who stay exposed during post-hawkish redemption waves. Late-moving mutual fund investors also lose by selling into falling prices over the weeks after the meeting. Stepping into three-month Treasury bills for 20 trading days after a negative FOMC-day return avoids that drift. It keeps `AGG` and its coupon income on all other days. The Fed holds about eight scheduled meetings a year, and roughly half are hawkish. Thus the rule trades about four round trips a year and incurs minimal costs.

## Sources

- **Brooks, J., Katz, M. and Lustig, H. (2018, rev. 2019).** "Post-FOMC announcement drift in U.S. bond markets." NBER Working Paper 25127, released October 2018. Their baseline FOMC sample ends on 2008-10-29, and the working paper appeared in 2018. Open issue #1139 tracks its full review.
- **Lucca, D. O. and Moench, E. (2015).** "The pre-FOMC announcement drift." *Journal of Finance* 70(1), 329–371. Reviewed in `docs/literature/pre-fomc-drift.md`. They find a pre-FOMC drift in equities but not in Treasuries, which motivates testing the post-FOMC drift in bonds instead.

## What the dependency graph says

`AGG` is not a member of the latest dependency graph (`registry/graphs/all.json`, built on 2026-12-15), and it has no ticker research report (`docs/tickers/AGG.md`) yet. The graph therefore lists no usable edges into `AGG`, and this thesis uses no graph edge.

## Exact rule and parameters

- **Instrument:** `AGG` (iShares Core U.S. Aggregate Bond ETF), daily bars from Yahoo Finance with dividends reinvested.
- **Benchmark:** `AGG` bought and held.
- **Event series:** `macro-calendar` `fomc.ahead` (`days` field). It equals `0` strictly on a scheduled FOMC statement day, and the Fed publishes each year's schedule before 1 January.
- **Signal:** On each trading day `t`, mark a hawkish FOMC day when `fomc.ahead.days <= 0` and `AGG`'s one-day total return (`return(price(dividends: reinvested), 1)`) is below `0`.
- **Position:** Hold `AGG` at weight `1` whenever the 20-day rolling sum of that hawkish FOMC-day flag is `0`. Otherwise, hold three-month Treasury bills (`DTB3`) for the 20 trading days following the hawkish FOMC close.
- **Parameters:** `one: 1`, `hold: 20`, `zero: 0`. The 20-trading-day window sits inside the paper's 20-to-50-day drift horizon and stays shorter than the gap between scheduled FOMC meetings, so windows never overlap.

## Expected result and refutation

**Expected:** Net Sharpe ratio above `AGG` bought and held over 2003–2026, and a smaller maximum drawdown than `AGG`. Turnover should stay near four round trips a year, well below Carver's 33% cost ceiling. Excess performance should remain positive after 2008-10-29.

**Refuted if:** Net Sharpe ratio after costs and UK tax does not beat `AGG` bought and held. Refuted also if excess return over `AGG` is at or below zero after costs, or if post-2008 Sharpe falls below `AGG`.
