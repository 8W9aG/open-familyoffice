# US property shares at the turn of the month

Draw `draw-1230060732`: an explore draw for a daily strategy in the real estate market. This thesis is committed before any test.

## In brief

- **Claim:** US property shares earn most of their return over bills at the turn of the month, so holding them only then beats holding them always.
- **Rule:** Hold `VNQ` on the last trading day of each month and the first three of the next, else bills.
- **Result:** Sharpe +0.15 against `VNQ`'s +0.36 from 2004 to 2026, with a drawdown of 31.3% against 73.5%; rejected.

## Pre-test thesis

### Claim

US listed property (`VNQ`) earns most of its return over bills from the last trading day of each month to the third trading day of the next. So holding `VNQ` only on those days, and three-month Treasury bills on the others, earns a higher Sharpe ratio after costs than holding `VNQ` all the time.

### Mechanism

Pension plans, payroll savings plans and funds get new money around the end of the month, and they invest it at once. That demand doesn't depend on the price, so it can lift prices for a few days. Property shares are a smaller market than large US stocks, so the same flow could move them more.

The other side is the investor who must sell in those days, and any buyer who pays the higher price at the end of the window.

The weak points are known before the test:

- The source's own abstract says that institutional investors are not the only cause, because their holdings don't explain the return on the strongest day. So the mechanism above is in doubt.
- The effect has been public for decades. The same window on `SPY` (`equity-turn-of-month`) was rejected, and most of its edge was gone after 2005.
- The rule trades about 12 round trips a year, and `VNQ` has no registered spread. The harness estimates one from daily ranges, which can be too high.

### Sources

- **Main source:** Jonathan A. Wiley and Leonard V. Zumpano (2009), "Institutional Investment and the Turn-of-the-Month Effect: Evidence from REITs", *Journal of Real Estate Finance and Economics* 39(2), 180–201. A web search returned its abstract's facts; the paper itself was not read. **Sample:** 1980 to 2004, so the **sample end** is 2004. **Published:** 2009.
- **Window:** McConnell and Xu (2008), "Equity Returns at the Turn of the Month", tracked in issue #1314. The window of four days is theirs, as `equity-turn-of-month` cites it.

`VNQ` starts on 29 September 2004. So all but its first three months come after the source's sample.

### Dependency graph

The thesis uses no graph edge. `docs/tickers/VNQ.md` says that the latest graph has no usable edge for `VNQ`. Its sections on calendar means give weekdays and months of the year, and nothing on the turn of the month. No return in the window was looked at before this commit.

### Rule and parameters

- **Ticker:** `VNQ`. The benchmark is `VNQ` bought and held.
- **Condition:** hold `VNQ` when `month_end(weekdays) <= 3` or `month_start(weekdays) <= 1`, and bills otherwise. This is the rule of `equity-turn-of-month`, unchanged.
- **Why those numbers:** the rule reads the bars to the day before, and its order fills at the day's close. So this condition holds the returns of the month's last trading day and of the next month's first three. A holiday near the month's end moves the window by one day.
- `equity-turn-of-month` found that the last day of the month lost money on `SPY`. That was found after its test, so this rule keeps that day.
- No other window is tried.

### Expected result and refutation

- **Expected:** time in the market near 18%, a much smaller drawdown than `VNQ`'s, and a positive but small return over bills.
- **Refuted if** the net Sharpe ratio over bills is at or below that of `VNQ` held, or if `VNQ`'s mean daily return over bills in the window is not above its mean on the other days.

## Test and result

`uv run python scripts/backtest.py vnq-turn-of-month` ran from 1 October 2004 to 29 December 2026 (5,596 trading days), after costs and UK tax. The verdict is **rejected**.

| Metric | `vnq-turn-of-month` (net) | `VNQ` held |
| --- | --- | --- |
| Total return | -57.9% | +336.4% |
| Return a year | -3.8% | +6.8% |
| Volatility | 11.7% | 28.1% |
| Sharpe ratio (over bills) | -0.46 | +0.36 |
| Maximum drawdown | -63.8% | -73.5% |

The rule held `VNQ` on 18.2% of days, in 267 round trips. The failed gating checks include the deflated Sharpe ratio (0.014 against 0.95, over 1 trial), `StepM`, `excess after costs and tax` and `maximum drawdown`. After the source's sample end, the Sharpe ratio is -0.32 against `VNQ`'s +0.42.

**The thesis did not hold,** for two separate reasons.

### The window is hardly better than other days

This check was made after the backtest, on daily returns over bills with dividends and before costs.

| Period | Window, a day | Other days, a day | Difference | t |
| --- | --- | --- | --- | --- |
| 2004 to 2026 | +5.14 bp | +3.39 bp | +1.75 bp | +0.29 |
| To 2015 | +5.77 bp | +5.05 bp | +0.72 bp | +0.07 |
| From 2016 | +4.50 bp | +1.69 bp | +2.81 bp | +0.47 |

- **The sign is right, and the size is noise.** The window has 18% of the days and about 25% of the return over bills. The thesis said "most of" it.
- **The rule fails at zero cost too.** Before costs, the window's Sharpe ratio over the whole calendar is about 0.20. `VNQ` held has about 0.33 on the same returns.
- **`SPY` shows the same.** On the same days its difference is +1.50 bp a day (t = 0.38). So property shares show no stronger effect than large stocks, and the smaller-market argument has no support.

By trading day, the second-to-last day of the month had the highest mean (+25 bp, t = 2.57), and the rule doesn't hold it. It is the best of six days looked at after the test, so it is not evidence for a new window. The window also lost on the first day of the month (-3 bp).

### The harness's cost is probably too high

The net return in the window is about 61 bp a round trip below the gross return. That gap holds the spread, commission, price impact and tax. `VNQ` has no registered spread, so the harness estimates one from daily ranges, and that estimate is mostly volatility (#1838). `VNQ` trades heavily, so its true cost should be far lower. This turns a small gain into a large loss, so **the -3.8% a year is not a fair estimate of what the rule would have earned**. It doesn't change the verdict, because the rule trails `VNQ` without any cost. Issue #4951 asks for the true spread, because it matters for the other strategies on `VNQ`.

## What the unit had to do without

- **`VNQ`'s quoted spread,** as above. The spec lists it under `wanted`.
- **An exchange calendar.** `month_end` and `month_start` count weekdays, so a holiday near the month's end moves the window by one day.
- **The source's own sample.** `VNQ` starts three months before it ends, so this test can't say whether the effect was there before 2005.

## Issues

- Issue #4950 asks for a review of Wiley and Zumpano (2009).
- Issue #4951 asks for `VNQ`'s quoted spread.
- Issue #1314 already tracks McConnell and Xu (2008).

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -3.82% | +2.76% |
| Sharpe ratio, net | -0.464 | +0.147 |
| Maximum drawdown | -63.8% | -31.3% |
| Costs, of capital | 110.5% | 26.0% |
| Deflated Sharpe ratio | 0.014 | 0.756 |

The verdict does not change.
