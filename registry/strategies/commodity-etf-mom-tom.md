# Turn-of-the-month time-series momentum in commodity ETFs

Draw `draw-1207082311`: an explore draw for a daily strategy in the commodities market. The draw suggested `DBE`, `DBA`, `DBB`, `USO`, and `SLV` on `yahoo-finance`. The registry tests commodity ETF momentum, trend filters, 52-week highs, currency leads, skewness, and low volatility, as well as equity and bond turn-of-the-month effects, but no unit tests the interaction of time-series momentum and the turn-of-the-month window (the MOM-TOM effect) in commodities. This thesis was written and committed before any test.

## In brief

- **Claim:** Commodity time-series momentum concentrates in the three-day turn-of-the-month window (`t = −2, −1, +1`) due to CTA month-end flows, earning positive net excess return over bills.
- **Rule:** Hold DBA, DBB, DBE, USO, and SLV long or short by 252-day return sign, inverse-volatility weighted, during `t = −2, −1, +1`, else bills.
- **Result:** Return −7.4% a year against bills' +1.6% from 2007 to 2026 (Sharpe −1.32, drawdown 79%); rejected.

## The claim

Commodity time-series momentum returns concentrate disproportionately in the three-day turn-of-the-month (TOM) window spanning the last two trading days of each month and the first trading day of the next month ($t = -2, -1, +1$; Van Hemert 2014). Holding each of the five suggested commodity ETFs (`DBA`, `DBB`, `DBE`, `USO`, `SLV`) long when its trailing 252-day return is positive and short when negative, weighted inversely by 252-day volatility, exclusively during that three-day window (and three-month US Treasury bills `DTB3` on all other trading days) captures positive excess return over cash (`DTB3`) after costs and tax, with far lower exposure (~14% of trading days) and smaller drawdowns than continuous trend following.

## The mechanism

Systematic trend-following Commodity Trading Advisors (CTAs) hold long positions in markets with positive trailing 12-month returns and short positions in markets with negative trailing 12-month returns, sized inversely by volatility (Moskowitz, Ooi and Pedersen 2012). Because most CTA funds accept investor subscriptions and redemptions at month-end and rebalance portfolio risk around calendar month boundaries, net capital inflows and month-end rebalancing force CTAs to scale up their existing directional positions right around the turn of the month (Van Hemert 2014). That synchronized order flow temporarily pushes uptrending commodities higher and downtrending commodities lower over $t = -2, -1, +1$, particularly in less liquid commodity markets where price impact per dollar of institutional flow is larger than in equity index futures or major FX pairs.

Who loses to it: passive liquidity providers and counterparties who absorb institutional CTA month-end order flow without conditioning on trailing trend direction, and late-rebalancing trend funds whose own execution creates the temporary price pressure.

There are three clear reasons why this test could fail:

- **Transaction-cost hurdle on commodity ETFs (#1175).** Unlike institutional CTAs trading CME/NYMEX futures at 1–2 bps spreads, a daily ETF strategy entering and exiting 12 times a year across five funds (`DBA`, `DBB`, `DBE`, `USO`, `SLV`) pays 24 half-spreads per fund per year. Four of the five ETFs (`DBA`, `DBB`, `DBE`, `USO`) and pre-2024 `SLV` carry Yahoo Finance range-estimated spreads rather than quoted spreads, which are heavily inflated by intraday volatility and may easily exceed a 3-day monthly flow edge.
- **Post-publication arbitrage and crowding decay (McLean and Pontiff 2016).** Van Hemert's working paper circulated in October 2014 on data ending March 2014. Once the MOM-TOM pattern became public, CTAs had strong incentives to stagger execution away from month-end and fast traders had incentives to front-run month-end trend flows, potentially eroding or inverting the effect during the 12-year out-of-sample span (2014–2026).
- **Small cross-section and holiday shifts.** Five sector ETFs give much weaker cross-sectional diversification than a 50-market CTA futures book, and `month_end(weekdays)` counts Monday–Friday weekdays without an exchange-holiday calendar (#1203), shifting the window by one trading day in months with month-end US market holidays.

## The sources

- **Main source:** Otto Van Hemert (2014), *The MOM-TOM Effect: Detecting the Market Impact of CTA Trading*, SSRN Working Paper #2515900, circulated October 2014 (sample: January 2000 through March 2014). Summary findings (that ~90% of cumulative Newedge Trend Index returns over 2000–2014 accrued in the 3-day window covering the last two trading days of the month and the first trading day of the next month, with strongest impact in commodities) were read via secondary summaries; the full working paper was not read, so a literature issue will be opened. The spec records `sample_end: 2014-03-31` and `published: 2014`.
- **Trend-following benchmark:** Tobias J. Moskowitz, Yao Hua Ooi and Lasse Heje Pedersen (2012), *Time series momentum*, *Journal of Financial Economics* 104(2), 228–250 (reviewed in `docs/literature/time-series-momentum.md`), which defines the 12-month (252-day) sign signal and inverse-volatility weighting.
- **Post-publication decay and cost limits:** R. David McLean and Jeffrey Pontiff (2016), *Does academic research destroy stock return predictability?* (`docs/literature/post-publication-decay.md`); Robert Carver (2023), *Advanced Futures Trading Strategies* (`docs/literature/advanced-futures-trading-strategies.md`) for the one-third trading-speed limit.
- **Calendar operators:** `month_end(weekdays)` (#1203, `open_familyoffice/rules/bartime.py`), as used in `treasury-month-end` and `equity-turn-of-month`.

## The exact rule

- **Tickers:** `DBA`, `DBB`, `DBE`, `USO`, and `SLV` (all five suggested NYSE Arca regulated commodity ETFs, Yahoo Finance daily closes).
- **Horizon:** `daily`.
- **Benchmark:** `cash` (three-month US Treasury bills, `DTB3`), matching the strategy's directional long/short (`side: sign`) exposure and ~86% time in bills; `GLD` is checked automatically as the market competitor.
- **Parameters (none tuned):**
  - `lookback: 252` (canonical 12-month trading-day window of Moskowitz, Ooi and Pedersen 2012)
  - `entry_day: 4` and `exit_day: 2` (exact calendar bounds for Van Hemert's 3-day TOM window $t = -2, -1, +1$)
- **Score (`score`):** `return(price, lookback)` (trailing 252-day return).
- **Condition (`when`):** `month_end(weekdays) >= $exit_day and month_end(weekdays) <= $entry_day`.
  - Under the harness's daily bar timing (`registry/README.md`, *When a rule acts*), acting on day $d$ reads the bars closed through day $d - 1$, fills at day $d$'s close, and earns day $d + 1$'s return.
  - Thus `month_end(weekdays) == 4` (closed bar $t = -4$) enters at the close of $t = -3$ to hold return $t = -2$; `month_end == 3` holds return $t = -1$; `month_end == 2` holds return $t = +1$; and `month_end == 1` (closed bar $t = -1$) turns false on day $t = +1$, exiting at the close of $t = +1$.
- **Sizing:** `weights: inverse_volatility`, `side: sign`, `window: lookback`. Inside the 3-day TOM window, each ETF with a positive 252-day return is held long and each ETF with a negative 252-day return is held short (gross exposure 1.0, each side's budget proportional to its share of held ETFs, weighted by $1/\sigma_{252}$ within each side). Outside the window, the book sits 100% in `DTB3` bills.

## The result expected, and what refutes it

- **Expected:**
  - Before costs, trailing 252-day directional returns inside the 3-day TOM window ($t = -2, -1, +1$) exceed non-TOM trading days (positive MOM-TOM spread), especially during Van Hemert's pre-March-2014 in-sample span (2008–2014), with attenuation after 2014.
  - Net of IBKR commissions, short borrow fees, UK tax, and Yahoo range-estimated spreads, the strategy earns positive excess return over `cash` (`DTB3`) with time in market near `14%`, low annualized volatility, and DSR $\ge 0.95$.
- **Refuted if:**
  - Mean excess return over `cash` (`DTB3`) after costs and UK tax is at or below zero, or DSR falls below `0.95`, or
  - Costs exceed Carver's one-third trading-speed limit and wipe out any gross TOM advantage, or
  - Even before costs, 252-day time-series momentum earns no more (or less) per day inside $t = -2, -1, +1$ than on the rest of the month, especially out of sample after `2014-03-31`.

## The test

`uv run python scripts/backtest.py commodity-etf-mom-tom`, on Yahoo Finance daily closes for `DBA`, `DBB`, `DBE`, `USO`, and `SLV` from 2007-04-16 to 2026-12-04 (4,943 trading days, 19.6 years; starting once `USO` and `SLV` had 252 bars, with `DBA`, `DBB`, and `DBE` entering once their 252-bar windows filled in 2008). Idle cash earns FRED's three-month Treasury bill rate (`DTB3`), which is also the `cash` benchmark; `GLD` is checked as the market competitor. Fills pay IBKR US stock commissions, default `0.20%/yr` short borrow fees (#554), and half the spread (2 bps quoted on `SLV` from 2024-01-01, range-estimated earlier and on `DBA`, `DBB`, `DBE`, `USO`; #1175). Because the rule holds short positions, the harness reports returns before tax. The record was verified on other hardware with `scripts/verify_backtests.py`.

## The result

**Rejected**, and the thesis is decisively refuted both after costs and before costs. The record is `backtests/commodity-etf-mom-tom.json`.

| Metric | Strategy, net (before tax) | Cash benchmark (`DTB3`) |
| --- | --- | --- |
| Total return | −74.8% | +35.8% |
| Return a year | −6.8% | +1.6% |
| Volatility | 6.4% | 0.1% |
| Sharpe ratio | −1.31 | — |
| Sortino ratio | −1.65 | — |
| Max drawdown | −76.2% | −0.0% |
| Turnover a day | 10.1% | — |
| Mean gross exposure | 13.9% | — |
| Time in market | 13.9% | — |
| DSR (1 trial) | 0.000 | — |

- **Checks:** Look-ahead oracle, position (`13.87%` mean gross exposure), risk-free rate (`DTB3`), survivorship (not applicable for fixed tickers), regulated venues, and crisis windows passed. Every performance gating check failed: **DSR `0.000`** (against `0.95` over 1 trial), **StepM** failed to reject zero alpha at 10% FWER, and **excess after costs** was `−0.000332` a day against `DTB3` (and `−0.000667` a day against `GLD`). **Trading speed** failed dramatically: costs (`81.8%` of starting capital) consumed `1,165%` of gross Sharpe. FF5 + momentum annualised alpha was `−8.3% ± 1.6%` (`R² = 0.014`).
- **After the source (Van Hemert 2014, `sample_end: 2014-03-31`):** The strategy failed on both sides of the cutoff. Before `2014-03-31` (1,753 days), net Sharpe was `−0.90` (mean excess `−0.032%`/day); after `2014-03-31` (3,190 days), net Sharpe deteriorated further to `−1.27` (mean excess `−0.034%`/day).

### Pre-cost MOM-TOM vs. rest-of-month decomposition

Evaluating each ETF's gross daily 252-day directional return ($\operatorname{sign}(r_{252, d-1}) \cdot r_{d+1}$) inside the 3-day TOM window ($2 \le \text{month\_end} \le 4$) versus all other trading days separates spread drag from the underlying signal:

| ETF | Full TOM-MOM (`n`, `t`) | Full non-TOM MOM (`n`, `t`) | Pre-2014-03-31 TOM-MOM (`t`) | Post-2014-03-31 TOM-MOM (`t`) | Post-2014-03-31 non-TOM MOM (`t`) |
| --- | --- | --- | --- | --- | --- |
| `DBA` | `−11.69 bps/d` (`660`, `−2.81`) | `+2.27 bps/d` (`4,098`, `+1.42`) | `−15.10 bps/d` (`−1.60`) | `−10.04 bps/d` (`−2.40`) | `+2.58 bps/d` (`+1.68`) |
| `DBB` | `+1.46 bps/d` (`660`, `+0.26`) | `+1.94 bps/d` (`4,098`, `+0.89`) | `+11.95 bps/d` (`+0.90`) | `−3.64 bps/d` (`−0.67`) | `+1.81 bps/d` (`+0.82`) |
| `DBE` | `−2.34 bps/d` (`660`, `−0.31`) | `+2.18 bps/d` (`4,098`, `+0.78`) | `+7.77 bps/d` (`+0.56`) | `−7.26 bps/d` (`−0.80`) | `+4.16 bps/d` (`+1.20`) |
| `USO` | `−13.27 bps/d` (`686`, `−1.45`) | `+3.36 bps/d` (`4,258`, `+0.92`) | `−7.02 bps/d` (`−0.44`) | `−16.68 bps/d` (`−1.49`) | `+6.19 bps/d` (`+1.30`) |
| `SLV` | `+13.51 bps/d` (`683`, `+1.51`) | `+0.73 bps/d` (`4,248`, `+0.23`) | `+15.68 bps/d` (`+1.05`) | `+12.34 bps/d` (`+1.11`) | `−0.14 bps/d` (`−0.04`) |

Two findings explain the failure completely:

1. **The MOM-TOM effect did not hold even before costs — and inverted after 2014.** While `SLV`, `DBB`, and `DBE` showed positive gross MOM-TOM spreads during Van Hemert's pre-2014 sample, `DBA` and `USO` were already negative. After `2014-03-31`, **four of the five commodity ETFs (`DBA`, `DBB`, `DBE`, `USO`) delivered negative gross momentum returns during the 3-day TOM window while all four delivered positive momentum returns on non-TOM trading days** (`DBA` TOM `−10.04 bps/d`, `t = −2.40` vs non-TOM `+2.58 bps/d`, `t = +1.68`; `USO` TOM `−16.68 bps/d` vs non-TOM `+6.19 bps/d`). Only `SLV` kept a positive TOM-MOM return (`+12.34 bps/d`). Rather than concentrating momentum gains at month-end, commodity ETFs systematically mean-reverted trailing 12-month trends at the turn of the month after 2014 — consistent with month-end institutional rebalancing (selling winners, buying losers) and post-publication crowding decay (McLean and Pontiff 2016).
2. **Monthly round-trip turnover overwhelmed gross returns under range-estimated ETF spreads.** Entering and exiting 12 times a year across five ETFs generated `10.1%` daily turnover (~25.5x a year) and `81.8%` cumulative transaction costs (`1,165%` of gross Sharpe). Even if quoted ETF spreads were a fraction of Yahoo's range-based estimate, a negative post-2014 gross spread on four of five funds cannot overcome positive trading friction.

## What it had to do without

- **Quoted ETF bid-ask spreads (`wanted: commodity-etf-quoted-spreads`).** Yahoo Finance range-estimated spreads (#1175) overstate execution costs on `DBA`, `DBB`, `DBE`, `USO`, and pre-2024 `SLV`, though the pre-cost table proves the rejection is not merely a spread artifact.
- **A broad 50-market back-adjusted commodity futures universe (`wanted: norgate-commodity-futures-backadjusted`, #464).** Five sector ETFs aggregate multiple underlying contracts and carry expense ratios and ETF roll drags that institutional CTA futures books avoid.
- **US exchange-holiday calendar (#1203).** `month_end(weekdays)` counts Monday–Friday weekdays without market holidays, shifting the effective TOM window by one trading day in holiday months.
- **Tax on short positions.** The harness does not model UK tax on short ETF legs, so net results are reported before tax.

## Literature

- Opened #2137: Otto Van Hemert (2014), *The MOM-TOM Effect: Detecting the Market Impact of CTA Trading* (SSRN #2515900, October 2014).
- Already covered: Moskowitz, Ooi and Pedersen (2012) in `docs/literature/time-series-momentum.md`; McLean and Pontiff (2016) in `docs/literature/post-publication-decay.md`; Carver (2023) in `docs/literature/advanced-futures-trading-strategies.md`.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB`, `DBE` and `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`), 9.13 bp (`USO`). The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -7.36% | -6.75% |
| Sharpe ratio, net | -1.321 | -1.232 |
| Maximum drawdown | -79.0% | -77.0% |
| Costs, of capital | 84.6% | 81.5% |
| Deflated Sharpe ratio | 0.000 | 0.000 |

The verdict does not change.
