# US property shares at the turn of the month

Draw `draw-1230060732`: an explore draw for a daily strategy in the real estate market. This thesis is committed before any test.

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
