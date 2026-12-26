# Aggregate bonds out for twenty days after a hawkish FOMC day

Draw `draw-1226201318`: an explore draw for `strategies` in `bonds` at the `daily` horizon. We wrote this thesis before any test.

## In brief

- **Claim:** Stepping out of `AGG` into bills for 20 trading days after a hawkish FOMC day avoids post-FOMC bond drift and beats buy and hold.
- **Rule:** Hold `AGG` with dividends reinvested unless a scheduled FOMC day in the last 20 trading days had a negative `AGG` return, then hold bills.
- **Result:** Sharpe −0.24 against `AGG`'s +0.16 from 2003 to 2026, with a drawdown of 19.9% against 18.9%; rejected.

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

## The result

We ran `uv run python scripts/backtest.py agg-post-fomc-hawkish-exit` on Yahoo Finance daily bars from 2003-10-29 to 2026-12-24 (5,826 periods), with idle cash earning `DTB3` bills and UK tax applied. The verdict is **rejected**.

| Metric | Strategy, net | `AGG` bought and held |
| --- | --- | --- |
| Annualised return | +0.70% | +2.47% |
| Total return | +17.6% | +75.9% |
| Volatility | 4.33% | 5.16% |
| Sharpe ratio | −0.24 | +0.16 |
| Sortino ratio | −0.32 | +0.21 |
| Maximum drawdown | 19.9% | 18.9% |

**The thesis failed on every refutation criterion.** Net Sharpe ratio (−0.24) trailed `AGG` (+0.16) by 0.40, and the maximum drawdown (19.9%) exceeded `AGG`'s (18.9%). Monthly Sharpe over bills lagged `AGG` by −0.1543 (`p = 0.9996` over 279 months). Mean excess return was −0.0088% per period overall and −0.0083% per period against exposure-matched buy and hold.

- **Multiple-testing and pool checks:** Deflated Sharpe ratio failed at 0.127 against the 0.95 threshold over 1 trial. StepM failed to reject zero alpha at 10% family-wise error. The strategy did not qualify for the shared pool (0.0th percentile, `p = 1.000`, in-market PSR 0.129 across 4,252 in-market periods).
- **After the source (Brooks, Katz and Lustig 2018, sample end 2008-10-29):** Before 2008-10-29 (1,260 periods), Sharpe was +0.45 against `AGG`'s +0.50 (mean excess −0.003%). After 2008-10-29 (4,566 periods), Sharpe fell to +0.12 against `AGG`'s +0.53 (mean excess −0.008%). The edge did not hold in either half.
- **Turnover and costs:** Mean gross exposure was 72.98% across 152 trades (5.20% daily turnover). Costs took 51% of gross Sharpe, failing Carver's 33% trading-speed cap. Exposure logs show 79 exits of 19 bars after hawkish FOMC days plus 73 single-bar exits. Those extra exits raised turnover above four round trips a year. Even before costs, however, the strategy trailed `AGG` in both sample halves.

## What the unit had to do without

- **High-frequency policy surprises:** The rule uses `AGG`'s full-day total return on FOMC day to classify hawkish surprises. That mixes monetary policy shocks with other intraday news and term-premium shifts. The San Francisco Fed's Monetary Policy Event-Study Database (listed under `wanted`) would isolate 30-minute short-rate surprises.
- **Historical quoted spreads:** Yahoo Finance has no quoted bid-ask spreads for `AGG`, so the harness estimates spreads from daily price ranges. Quoted spreads from NYSE TAQ (listed under `wanted`) would sharpen cost estimates, though the strategy already lost before costs.

## Literature issues

We opened no new literature issue. Open issue #1139 already tracks Brooks, Katz and Lustig (2018), and `docs/literature/pre-fomc-drift.md` already reviews Lucca and Moench (2015).
