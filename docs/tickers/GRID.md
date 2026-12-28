---
ticker: GRID
written: 2026-12-28T10:35:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  GRID is the First Trust NASDAQ Clean Edge Smart Grid Infrastructure Index Fund, a global equity ETF holding 121 industrial, utility, and technology stocks at a 0.56% expense ratio and a 13 bps median bid-ask spread. Over its 17.1-year Yahoo Finance history (2009-11-17 to 2026-12-24), it delivered 11.50% a year at 23.49% volatility (Sharpe 0.52) with a 40.56% drawdown and a 0.774 correlation to SPY. Its industrial cyclicality, rapid post-shock rebounds, and thin early-era liquidity make single-ticker timing hard to beat buy-and-hold, whereas multi-asset dual-momentum pairings with gold or peer growth assets clear deflated Sharpe hurdles.
sources:
  - https://www.ftportfolios.com/Retail/Etf/EtfSummary.aspx?Ticker=GRID
  - https://indexes.nasdaqomx.com/Index/Overview/QGRD
  - https://www.gov.uk/government/publications/approved-offshore-reporting-funds
  - https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a.htm
---

## 1. What it is

`GRID` is the First Trust NASDAQ Clean Edge Smart Grid Infrastructure Index Fund, a U.S.-listed equity ETF launched on `2009-11-16` (CUSIP `33737A108`, ISIN `US33737A1088`). It tracks the Nasdaq Clean Edge Smart Grid Infrastructure Index (`QGRD`) before fees and expenses (`ftportfolios.com`). The index divides eligible global stocks into Pure Play constituents (`80%` aggregate target weight) and Diversified constituents (`20%` aggregate target weight) using modified market-capitalization weighting (`indexes.nasdaqomx.com`). Nasdaq reconstitutes the index semi-annually and rebalances weights quarterly.

As of `2026-12-24`, First Trust reports `$9.75B` (`$9,749,103,450`) in net assets across `121` equity holdings (`60,600,002` shares outstanding) and a `0.56%` total expense ratio (capped contractually at `0.70%` through `2027-01-31`). Unlike traditional utility funds, `GRID` tilts heavily toward Industrials (`~60%–65%`), with Utilities (`~17%–23%`) and Information Technology (`~12.5%–14%`) making up the remainder. Top holdings include Quanta Services (`PWR`, `~8.7%`), Schneider Electric (`~7.9%`), Johnson Controls (`~7.9%`), Eaton (`~7.9%`), and ABB (`~7.8%`), giving the top ten roughly `55%–57%` of fund weight (`ftportfolios.com`).

`GRID` trades on Nasdaq during regular U.S. hours (`09:30–16:00` ET) and pays quarterly distributions. Secondary-market liquidity is deep today: 252-day median daily volume is `525,250` shares (`$90.93M` a day), and First Trust reports a `0.13%` (`13 bps`) 30-day median bid-ask spread (`registry/tickers/GRID.yaml`). Earlier in its life (`2010–2019`), trading volume was far thinner, which triggers volume-cap fill limits in historical backtests.

For tax treatment (`open_familyoffice/tax.py` and `open_familyoffice/offshore_funds/__init__.py`), `GRID` is a U.S.-domiciled RIC ETF. U.S. taxable investors pay ordinary income or qualified dividend rates on quarterly distributions and short- or long-term capital gains on disposals. For UK residents, HMRC's approved offshore reporting-fund list includes `US33737A1088` (reference `F0113-0006`) with effect from `2016-10-01`. Gains on units acquired before `2016-10-01` are offshore income gains unless a deemed disposal election applies under SI 2009/3001 reg 48. Later holdings qualify for capital gains tax.

## 2. Who runs it

First Trust Advisors L.P. serves as the fund's investment adviser, and Bank of New York Mellon Corp acts as investor servicing agent (`ftportfolios.com`). First Trust manages `GRID` passively to replicate `QGRD` rather than exercising discretionary stock selection. Nasdaq, Inc. calculates and maintains the index in partnership with Clean Edge, Inc. (`indexes.nasdaqomx.com`).

## 3. The data

The store tracks `GRID` through `yahoo-finance` daily adjusted and unadjusted OHLCV bars (`registry/tickers/GRID.yaml`). Our copy spans `2009-11-17` to `2026-12-24` (`4,302` bars, `4,301` returns, `0` gaps longer than 7 days, longest gap 5 calendar days from `2012-10-26` to `2012-10-31` during Hurricane Sandy). Yahoo Finance adjusts historical prices backward for quarterly distributions and splits, and daily bars close at `16:00` ET.

**Survivorship:** `GRID` is an active ETF with a 17.1-year live tape, so it has no post-launch survivorship gap inside its own price series. It cannot show pre-2009 financial-crisis behavior, intraday bid-ask spreads, creation-redemption flows, currency-hedged returns on its European holdings, or daily constituent weights. A strategy needing constituent-level signals would require point-in-time `QGRD` membership tables, ETF flow data, and intraday NBBO quotes.

## 4. How it behaves

From `2009-11-17` to `2026-12-24`, `GRID` returned `11.50%` a year at `23.49%` annual volatility, giving a Sharpe ratio of `0.52 ± 0.24` over `DTB3`. Its largest drawdown was `40.56%` from `2020-02-20` to `2020-03-18` during the pandemic crash. Recovery took only `140` calendar days as green-stimulus spending and electrification orders surged. Daily returns show slight negative skew (`-0.24`), heavy kurtosis (`10.00`), and symmetric fat tails (Hill tail exponent `2.91 ± 0.20` on both lower and upper tails).

Daily returns show statistically significant lag-1 mean reversion (`-0.039` vs. Bartlett SE `0.015`), paired with strong volatility clustering (absolute autocorrelation `0.161` at lag 1 and `0.182` at lag 5). Calendar means are noisy across weekdays and months, with weakest averages in September (`-0.035% ± 0.075%`) and August (`-0.016% ± 0.080%`) and strongest in July (`+0.124% ± 0.067%`) and February (`+0.119% ± 0.072%`). Across `VIXCLS` and `T10Y2Y` regimes, `GRID` earns positive average returns in calm regimes (Conditions 1 and 2, `93.9%` of days: `+0.088%/d` and `+0.075%/d`). In stressed volatility regimes (Conditions 3 and 4, `6.1%` of days), returns drop to `-1.118%/d` and `-0.262%/d` at `3.27%` and `3.15%` daily standard deviation.

`GRID` carries moderate global diversification relative to U.S.-only ETFs: daily correlation is `0.774` and beta is `1.06 ± 0.02` to `SPY`, `0.062` to `AGG`, `0.145` to `GLD`, and `0.242` to `BTC-USD`. Calendar returns swung from `-20.84%` in 2011 (Eurozone debt crisis) and `-22.69%` in 2018 (trade-war slump) to `+42.78%` in 2019 and `+48.84%` in 2020. `GRID` held `-13.89%` in 2022 and surged `+29.65%` in 2025. The latest dependency-graph build has no usable edge for `GRID`.

## 5. What drives it

Five strands of empirical finance literature frame `GRID`'s risk and return profile:

- **Cyclical infrastructure risk:** Andonov, Kräussl, and Rauh (2021) show infrastructure cash flows mirror cyclical private equity rather than safe bonds ([institutional-infrastructure-investing.md](../literature/institutional-infrastructure-investing.md)). That cyclicality matches `GRID`'s heavy industrial weight and `1.06` equity beta.
- **Clean-energy co-movement with technology:** Sadorsky (2012) finds clean-energy equities correlate far more with technology stocks than with crude oil ([clean-energy-tech-oil-spillovers.md](../literature/clean-energy-tech-oil-spillovers.md)). That linkage explains why `GRID` responds to AI data-center capex and discount-rate shifts.
- **Green returns vs. policy risk:** Pástor, Stambaugh, and Taylor (2022) show green stocks win on climate surprises rather than high expected returns ([dissecting-green-returns.md](../literature/dissecting-green-returns.md)). Hsu, Li, and Tsou (2023) find a `+4.42%/yr` pollution premium on high-emission firms for policy risk ([pollution-premium.md](../literature/pollution-premium.md)).
- **Thematic ETF flows:** Ben-David et al. (2023) show specialized ETFs attract return-chasing flows and often lag broad benchmarks after peaks ([etf-competition-for-attention.md](../literature/etf-competition-for-attention.md)).
- **Public infrastructure productivity:** Aschauer (1989) documents how core physical infrastructure investment lifts aggregate industrial productivity ([public-infrastructure-productivity.md](../literature/public-infrastructure-productivity.md)).

## 6. What the project knows

`GRID` is newly registered in this PR (`registry/tickers/GRID.yaml`). No earlier draw in `registry/draws/` targeted `GRID`. The harness evaluates ten systematic `GRID` strategies in `backtests/grid-*.json`:

- **Candidates (4):** `grid-gld-infrastructure-gold-barbell` (Sharpe `+0.573`), `grid-pwr-etf-vs-leader-duel` (Sharpe `+0.465`), `grid-smh-power-vs-silicon-duel` (Sharpe `+0.431`), and `grid-qqq-grid-vs-nasdaq-duel` (Sharpe `+0.327`).
- **Rejected (6):** `grid-yield-curve-steep-trend` (Sharpe `+0.373`), `grid-vol-managed-long-trend` (Sharpe `+0.350`), `grid-vgt-electrification-vs-tech-duel` (Sharpe `+0.330`), `grid-vix-calm-regime-trend` (Sharpe `+0.292`), `grid-tlt-capex-duration-barbell` (Sharpe `+0.265`), and `grid-short-term-momentum-weekly` (Sharpe `+0.202`).

Every single-ticker `GRID` timing rule failed over `2010–2026` as rapid post-shock rebounds and early-era volume caps eroded returns. Four monthly dual-momentum pairings (`GLD`, `PWR`, `SMH`, `QQQ`) cleared DSR, though none passed StepM or qualified for the shared pool.

## 7. This quarter

### The quarter's news

`GRID` closed `2026-12-24` at `$161.47`, down `8.65%` in Q4 2026 and `18.54%` below its `2026-05-11` all-time high (`$199.80` close), leaving 2026 YTD total return at `+6.43%`. `gdelt` has no series for `GRID`, so news-sentiment counts are not applicable. Macro policy, election repricing, and AI power-demand swings drove the quarter's largest sessions (`scripts/ticker_news.py GRID`):

- **`2026-10-22` (session `-4.29%`, `-3.11%` vs. `SPY`):** Broad industrial and European electrical-equipment selling weighed on grid-hardware names ahead of late-October earnings.
- **`2026-10-28` (session `+1.41%`, `+1.07%` vs. `SPY`):** During the session (`14:00` ET), the FOMC held the federal funds target range at `3.75%–4.00%`, lifting rate-sensitive utilities and grid builders.
- **`2026-11-05` (session `-6.31%`, `-1.90%` vs. `SPY`):** Following the U.S. midterm elections, a sharp sell-off hit clean-energy and AI power-infrastructure stocks on policy and data-center capex concerns.
- **`2026-11-09` (session `+4.36%`, `+1.99%` vs. `SPY`):** Grid contractors and electrical-equipment makers rebounded strongly from the post-election trough.
- **`2026-11-20` and `2026-11-23` (sessions `-4.58%` and `+6.12%`, `-0.94%` and `+1.41%` vs. `SPY`):** Severe AI-infrastructure whipsaw produced the quarter's sharpest two-session reversal across power and semiconductor names.
- **`2026-12-09` (session `+0.95%`, `+0.90%` vs. `SPY`):** During the session (`14:00` ET), the FOMC voted `12–0` to raise the federal funds target range by `25 bps` to `4.00%–4.25%` (`federalreserve.gov`).
- **`2026-12-21` (session `+0.66%`, `+0.10%` vs. `SPY`):** The quarterly `QGRD` index rebalance took effect at the market open after the third Friday of December (`2026-12-18`).

### Ahead

Three scheduled calendar items fall between `2026-12-24` and the end of Q1 2027 (`2027-03-31`):

- **`2027-01-31`:** Scheduled expiration of First Trust's contractual `0.70%` expense-ratio cap (`ftportfolios.com`).
- **Q1 2027 FOMC meetings:** Rate-path guidance after December's `4.00%–4.25%` hike remains a key discount-rate driver for capital-intensive utilities and grid contractors.
- **`2027-03-22` (open after third Friday of March):** Scheduled quarterly `QGRD` index rebalance and semi-annual reconstitution review (`indexes.nasdaqomx.com`).

## 8. Ideas

**Hindsight.** Every statistic in sections 4 and 7 is in-sample relative to `data_through: 2026-12-24` and describes past behavior rather than a verified edge.

- **Infrastructure-and-gold barbell (`GRID` + `GLD`):** Motivated by Andonov et al. (2021) (`../literature/institutional-infrastructure-investing.md`) and `0.145` `GLD` correlation, rotate monthly into the stronger above a 200-day trend at `12%` target vol. Refutation test: net Sharpe trails `1/N` `GRID`/`GLD` or fails `DSR >= 0.95` (`data_through: 2026-12-24`).
- **Power-vs-silicon capex duel (`GRID` vs. `SMH` / `QQQ`):** Motivated by Sadorsky (2012) (`../literature/clean-energy-tech-oil-spillovers.md`), switch monthly between `GRID` and `SMH` (or `QQQ`) by 126-day momentum with a 200-day cash gate. Refutation test: net Sharpe lags `1/N` or fails `DSR >= 0.95` (`data_through: 2026-12-24`).
- **ETF-vs-leader duel (`GRID` vs. `PWR`):** Switch monthly between `GRID` and top holding `PWR` to test whether leader concentration improves Sharpe without crash exposure. Refutation test: net Sharpe lags `1/N` `GRID`/`PWR` or fails `DSR >= 0.95` (`data_through: 2026-12-24`).
- **Volatility-managed trend (`GRID` / `SHY`):** Scale `GRID` inversely with 63-day realized volatility above its 200-day trend to test whether volatility clustering cuts the `40.56%` drawdown without sacrificing compound return. Refutation test: net Sharpe falls below buy-and-hold `GRID` or fails `DSR >= 0.95` (`data_through: 2026-12-24`).
- **Macro regime gating (`VIXCLS` / `T10Y2Y`):** Gate `GRID` trend exposure on calm volatility (`VIXCLS < 25`) or a positive yield curve (`T10Y2Y > 0`). Refutation test: net Sharpe falls below buy-and-hold `GRID` or fails `DSR >= 0.95` (`data_through: 2026-12-24`).
