# Turn-of-the-month equity effect on SPY

Draw `draw-1202104924`: an explore draw for a daily strategy in the equities market. This thesis is committed before any test.

## In brief

- **Claim:** Cash flows at the turn of the month lift SPY, so holding it then beats bills after costs and tax.
- **Rule:** Hold SPY on the last trading day of each month and the first three of the next, else bills.
- **Result:** Sharpe +0.27 and +4.4% a year, against bills' +2.6%, from 1993 to 2026, with a drawdown of 17%, and a DSR of 0.944 with price impact (#3492); rejected.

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
- Calendar operators `month_end(weekdays)` and `month_start(weekdays)` (#1203, `open_familyoffice/rules/bartime.py`): already used on bonds in `treasury-month-end`, and used here for the first time with `month_start` to express the equity turn-of-the-month window.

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

## The result

The test: `scripts/backtest.py equity-turn-of-month`, on Yahoo Finance daily bars for `SPY` from 1993-02-01 to 2026-11-30 (8,516 periods, 33.8 years). Idle cash earns FRED's three-month Treasury bill rate (`DTB3`), fills pay IBKR US-stock commissions plus half the spread (1 bp quoted spread since 2001-04-09, range-estimated earlier), and the benchmark is `cash` (`DTB3`). The returns are before UK tax.

**Note, 2026-12-03 (#1562): the verdict is now rejected, not paper trade.** Decision rule version 6 takes the PSR, the DSR and the trials' Sharpe variance over the excess over the bills, not over the raw returns. The bill rate alone no longer counts as skill. The rerun (`backtests/equity-turn-of-month.json`) has a DSR of 0.949, against 1.000 before. The failed gating checks are: deflated Sharpe ratio. The text below is from the run before the change.

**Verdict label: paper trade.** Every gating check passed: look-ahead oracle, deflated Sharpe ratio (**DSR 1.000** against 0.95, over 1 trial), **StepM** (rejects zero alpha at a 10% family-wise error rate), **excess after costs and tax** (**+0.000072 a period** over `DTB3`), position (18.11% mean gross exposure / 18.12% time in market), risk-free rate (`DTB3`), **UK tax**, regulated venues (`NYSE Arca`), and **trading speed** (costs consumed **28%** of gross Sharpe, inside Carver's one-third limit). Non-gating warnings: market competitor (`SPY`, −0.000231/period), survivorship (#231), tail exponent (1.06 ± 0.05), and data quality (310 missing weekdays for US exchange holidays and 35 bad-tick moves >4σ across 33.8 years).

| Metric | Strategy, net of costs, before UK tax | Cash benchmark (`DTB3`) | `SPY` total return (gross) |
| --- | --- | --- | --- |
| Total | +343.7% | +135.8% | +2,947.0% |
| A year | +4.5% | +2.6% | +10.6% |
| Volatility | 7.7% | 0.2% | 18.6% |
| Sharpe ratio | +0.61 | +13.94 | +0.64 |
| Excess Sharpe over `DTB3` | +0.28 | 0.00 | +0.51 |
| Max drawdown | −17.2% | −0.0% | −55.2% |

- **Costs and capital efficiency:** Cumulative costs were 61.2% of starting capital (concentrated heavily in the pre-2001-04-09 range-spread period before `SPY`'s 1 bp quoted spread took effect), turnover was 9.5% per rebalance (~12 round trips/year), and capital efficiency was **+12.0%/yr**.

### In-sample vs. out-of-sample and day-by-day decomposition

Splitting the 33.8-year record at McConnell and Xu's (2008) 2005 sample cutoff reveals both genuine consistency over cash and substantial post-publication decay of the calendar premium (McLean & Pontiff 2016):

| Period | Strategy net (excess Sharpe, max DD) | Cash (`DTB3`) | Gross held excess (`n`, `t`) | Gross rest-of-month excess (`n`, `t`) | Share of `SPY` excess in 18.1% of days |
| --- | --- | --- | --- | --- | --- |
| Full `1993–2026` (33.8y) | +4.50%/yr (+0.28, −17.2%) | +2.57%/yr | +7.44 bps/d (1,542, +2.57) | +2.89 bps/d (6,973, +2.06) | 36.2% |
| In-sample `1993–2005` (12.9y) | +6.03%/yr (+0.31, −17.2%) | +3.87%/yr | +11.44 bps/d (589, +2.47) | +1.15 bps/d (2,666, +0.55) | 68.7% |
| Out-of-sample `2006–2026` (20.9y) | +3.58%/yr (+0.27, −14.8%) | +1.78%/yr | +4.96 bps/d (953, +1.34) | +3.97 bps/d (4,307, +2.13) | 21.7% |
| OOS decade 1 `2006–2015` (10.0y) | +2.52%/yr (+0.21, −14.8%) | +1.13%/yr | +4.24 bps/d (455, +0.74) | +2.96 bps/d (2,062, +1.02) | 24.0% |
| OOS decade 2 `2016–2026` (10.9y) | +4.56%/yr (+0.33, −9.0%) | +2.37%/yr | +5.62 bps/d (498, +1.17) | +4.90 bps/d (2,245, +2.05) | 20.3% |

- **Post-publication decay matched McLean and Pontiff (2016) almost to the percentage point.** In `1993–2005`, the 18.1% of days held captured **68.7%** of `SPY`'s entire excess return (+11.44 vs +1.15 bps/day). Over the 20.9-year out-of-sample period (`2006–2026`), held-day excess fell 57% to +4.96 bps/day (`t = +1.34`), only +0.99 bps/day above rest-of-month days (+3.97 bps/day, `t = +2.13`), capturing 21.7% of `SPY`'s excess return in 18.1% of the days (~1.2× random days rather than 3.8×).
- **Yet net performance over cash stayed positive in every decade.** Over the quoted-spread era (`2001-04-09` to `2026-11-30`, 25.6 years), the strategy compounded +181.2% (+4.11%/yr, excess Sharpe **+0.33**, max DD −17.2%) against cash (+1.82%/yr) while cutting `SPY`'s −55.2% drawdown by two-thirds. In `2006–2026`, most of the +1.80%/yr net excess over cash came from simply bearing ~18.1% equity beta plus a modest residual turn-of-the-month tilt.
- **Day-by-day anatomy across `[−2, +4]` (gross excess over `DTB3`):**

| Trading day of month | Full `1993–2026` (`t`) | OOS `2006–2026` (`t`) | Rule held (%) |
| --- | --- | --- | --- |
| `t = −2` (2nd-to-last) | +9.37 bps/d (+1.62) | +11.09 bps/d (+1.46) | 0.0% |
| `t = −1` (last TD) | −5.31 bps/d (−1.02) | −4.88 bps/d (−0.76) | 90.9% |
| `t = +1` (1st TD) | +20.77 bps/d (+3.37) | +11.91 bps/d (+1.46) | 99.5% |
| `t = +2` (2nd TD) | +6.68 bps/d (+1.20) | +8.86 bps/d (+1.30) | 100.0% |
| `t = +3` (3rd TD) | +5.99 bps/d (+1.09) | +4.90 bps/d (+0.67) | 89.4% |
| `t = +4` (4th TD) | +0.98 bps/d (+0.16) | −3.63 bps/d (−0.42) | 0.0% |
| All other trading days | +2.65 bps/d (+1.76) | +3.93 bps/d (+1.97) | 0.0% |

The weekday operators (`month_end(weekdays) <= 3 or month_start(weekdays) <= 1`) hit the intended `[−1, +3]` window cleanly with 0.0% leakage into `t = −2` or `t = +4` (missing ~9%–10% of `t = −1` and `t = +3` when US exchange holidays fall near month-end or month-start). The anomaly itself was driven overwhelmingly by the **first trading day of the month** (`t = +1`: +20.77 bps/day full sample, `t = +3.37`; +11.91 bps/day OOS), whereas the last trading day (`t = −1`) was negative in both samples (−5.31 / −4.88 bps/day).

### What it did without, and what follows

- **Pre-1993 daily US index history and exact NYSE holiday calendar (`wanted: crsp-us-daily-index`):** Yahoo Finance starts `SPY` in 1993 and `month_end`/`month_start` count weekdays without a holiday calendar (#1203). Recorded `crsp-us-daily-index` under `wanted` in `registry/strategies/equity-turn-of-month.yaml` (#1039).
- **Honest caution on promotion:** Although the harness awards `paper trade` against `cash`, the 2006–2026 out-of-sample decomposition shows the calendar-timing edge over non-TOM days narrowed from +10.29 bps/day (1993–2005) to +0.99 bps/day (2006–2026). Against full-exposure `SPY`, a passive 20% `SPY` / 80% `DTB3` allocation would earn comparable volatility (~3.7%–7.7%) with lower turnover and deferred UK capital gains tax; the genuine edge rests on the `t = +1` to `+3` start-of-month inflow cluster rather than `t = −1`.
- **Literature issues opened:** #1313 (Lakonishok & Smidt 1988) and #1314 (McConnell & Xu 2008).
- **Next hypothesis (not tested here):** A future revision in `family: equity-turn-of-month` could test dropping the negative `t = −1` month-end day to hold strictly `[+1, +3]` (`month_end(weekdays) <= 2 or month_start(weekdays) <= 1`), or combining with `treasury-month-end` (which holds bonds at month-end before switching into equities at month-start).

## Note, 2026-12-12: protocol version 9

From 2026-12-12 (#2745), the PSR and the DSR allow for the lag-1 autocorrelation of the excess over bills (the 2026 form of López de Prado, Lipton and Zoonekynd). This strategy's $\hat\rho_1$ is −0.022. A negative $\hat\rho_1$ makes the Sharpe ratio more certain. The rerun's DSR is 0.955, against 0.949 before, and the level is 0.95. The old formula on the same returns stays below 0.95, so the formula moves the verdict. The other gating checks don't all pass, so the verdict is candidate, not paper trade.

**Note, 2026-12-23 (#3492): the verdict is now "rejected", not "candidate".** Protocol version 15 charges square-root price impact on each price fill, with `Y = 0.5`. The Sharpe ratio over the bills goes from +0.29 to +0.27, and the deflated Sharpe ratio goes from 0.955 to 0.944, under the level of 0.95. The text above gives the record before price impact.
