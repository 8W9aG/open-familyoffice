# Turn-of-the-month time-series momentum in commodity ETFs

Draw `draw-1207082311`: an explore draw for a daily strategy in the commodities market. The draw suggested `DBE`, `DBA`, `DBB`, `USO`, and `SLV` on `yahoo-finance`. The registry tests commodity ETF momentum, trend filters, 52-week highs, currency leads, skewness, and low volatility, as well as equity and bond turn-of-the-month effects, but no unit tests the interaction of time-series momentum and the turn-of-the-month window (the MOM-TOM effect) in commodities. This thesis was written and committed before any test.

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
- **Calendar operators:** `month_end(weekdays)` (#1203, `open_familyoffice/bartime.py`), as used in `treasury-month-end` and `equity-turn-of-month`.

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
