# Turn-of-the-month equity effect on SPY

Draw `draw-1202104924`: an explore draw for a daily strategy in the equities market. This thesis is committed before any test.

## The claim

Hold the SPDR S&P 500 ETF (`SPY`) exclusively over the canonical four-day turn-of-the-month window—the last trading day of each calendar month and the first three trading days of the following month (`t = −1, +1, +2, +3`)—and hold three-month US Treasury bills (`DTB3`) on all other trading days.

The claim is that concentrated month-end and start-of-month institutional cash flows lift US equity returns during this four-day window so strongly that holding `SPY` for ~19% of trading days earns statistically significant positive excess returns over three-month Treasury bills after IBKR costs, 1 bp spreads, and UK capital gains tax, at less than half the volatility of `SPY` buy-and-hold, and remains positive out of sample after McConnell and Xu's (2008) 1926–2005 study period (`2006–2026`).

## The mechanism

Lakonishok and Smidt (1988) documented across 90 years of Dow Jones Industrial Average data that equity returns cluster disproportionately in the four trading days spanning each calendar month-end (`t = −1` through `t = +3`). McConnell and Xu (2008) extended the evidence to 1926–2005 US equities and 35 international markets, finding that virtually all net positive US equity returns over those 80 years accrued during those four days per month while the remaining ~17 trading days earned roughly zero excess return over Treasury bills.

The economic mechanism is **standardised calendar liquidity and institutional cash-flow concentration**:

- **Payday and retirement-plan inflows:** Automated payroll contributions (401(k), pension, and mutual-fund direct debits) and corporate cash disbursements settle around the turn of each calendar month, generating predictable, price-inelastic equity buying demand.
- **Institutional rebalancing and cash deployment:** Mutual funds, target-date funds, and pension mandates deploy month-end cash balances, reinvest dividend/coupon receipts, and execute window-dressing trades around month-end reporting dates.
- **Low trading friction:** Unlike daily technical rules, a calendar turn-of-the-month rule executes only 12 round trips per year in the most liquid ETF in the world (`SPY`, 1 bp quoted spread since 2001-04-09), keeping annualised transaction costs well below Carver's one-third speed limit.

Because McConnell and Xu (2008) published their study in 2008 on data through 2005, post-publication decay (McLean & Pontiff 2016) predicts the effect may have weakened in 2006–2026 as systematic traders front-run month-end inflows; testing 1993–2026 cleanly separates the pre-publication (1993–2005) and 21-year out-of-sample (2006–2026) periods.

## The sources

- Lakonishok, J. and Smidt, S. (1988). Are seasonal anomalies real? A ninety-year perspective. *The Review of Financial Studies* 1(4), 403–425. <https://doi.org/10.1093/rfs/1.4.403>. Only its citation and summary findings (the `[−1, +3]` turn-of-the-month window across 90 years) were read here; a literature issue will be opened for a full review.
- McConnell, J. J. and Xu, W. (2008). Equity returns at the turn of the month. *Financial Analysts Journal* 64(2), 49–64. <https://doi.org/10.2469/faj.v64.n2.11>. Only its citation and summary findings (`[−1, +3]` capturing cumulative market excess return across 1926–2005 US equities and 35 international markets) were read here; a literature issue will be opened for a full review.
- McLean, R. D. and Pontiff, J. (2016). Does academic research destroy stock return predictability? (`docs/literature/post-publication-decay.md`, already reviewed), which predicts post-publication decay in 2006–2026.
- Calendar operators `month_end(weekdays)` and `month_start(weekdays)` (#1203, `open_familyoffice/bartime.py`): already used on bonds in `treasury-month-end`, and used here for the first time with `month_start` to express the equity turn-of-the-month window.

## The exact rule

- Ticker: `SPY` (SPDR S&P 500 ETF Trust, NYSE Arca, regulated; Yahoo Finance daily bars from 1993-01-29, quoted spread 1 bp since 2001-04-09).
- Horizon: `daily`.
- Benchmark: `cash` (three-month US Treasury bills, `DTB3`), matching the rule's ~19% time in market (~81% in bills); `SPY` buy-and-hold is also checked automatically as the market competitor and reported alongside cash.
- Parameters: `end_days: 3`, `start_days: 1`.
- Signal (`score`): `price`.
- Condition (`when`): `month_end(weekdays) <= $end_days or month_start(weekdays) <= $start_days`.
  - Under the harness's daily bar timing (`registry/README.md`, *When a rule acts*), acting on day `d` reads the bars closed by `d`'s start (ending at day `d − 1`), fills at day `d`'s close, and holds the return of day `d + 1`.
  - Thus `month_end(weekdays) <= 3` triggers when the newest closed bar is weekday `−3`, `−2`, or `−1` of the month (acting on `−2`, `−1`, `+1` and holding the returns of `t = −1, +1, +2`), while `month_start(weekdays) <= 1` triggers when the newest closed bar is weekday `+1` of the new month (acting on `+2` and holding the return of `t = +3`). Acting on `+3` sees `month_start = 2` and exits at the close of `t = +3`.
  - Note: `month_end` and `month_start` count weekdays Monday–Friday without a holiday calendar (#1203), so an exchange holiday at month-end or month-start shifts the effective window by one day in that month.
- Sizing: `weights: equal`, `side: long` (100% `SPY` inside the turn-of-the-month window, 100% three-month Treasury bills otherwise).

## The result expected, and what refutes it

Expected: a statistically significant positive gross daily return inside the `[−1, +3]` turn-of-the-month window exceeding both cash (`DTB3`) and non-turn-of-the-month trading days, low transaction costs well within Carver's one-third speed limit (~12 round trips/year at 1 bp spread), and positive net excess return over `cash` (`DTB3`) with DSR ≥ 0.95 and StepM pass over the 33-year 1993–2026 sample. Because the strategy is in T-bills ~81% of trading days during a strong secular US equity bull market, it is expected to have much lower volatility and drawdown than `SPY` buy-and-hold while trailing `SPY` on total compounded return.

Refuted as a tradable strategy if mean excess return over `cash` (`DTB3`) after costs and UK tax is at or below zero, if `DSR` fails 0.95, or if costs exceed Carver's one-third limit of gross Sharpe. Refuted as an empirical anomaly out of sample if daily `SPY` returns inside `[−1, +3]` fail to exceed non-turn-of-the-month days or cash during the post-sample 2006–2026 period.
