---
ticker: ROBT
written: 2026-12-28T07:40:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  ROBT is the First Trust Nasdaq Artificial Intelligence and Robotics ETF, a modified equal-weighted global equity fund with a 0.65% expense ratio and a wide 19 bps median bid-ask spread. Over its 8.8-year Yahoo Finance history (2018-03-05 to 2026-12-24), it delivered 7.23% a year at 25.76% volatility (Sharpe 0.29) with a 44.47% drawdown and a 1.18 beta to SPY. Its thin liquidity and equal-weighted dilution across 110 holdings make turnover costly and favor slow regime gating or relative-strength duels against mega-cap peers.
sources:
  - https://www.ftportfolios.com/Retail/Etf/EtfSummary.aspx?Ticker=ROBT
  - https://indexes.nasdaqomx.com/Index/Overview/NQROBO
  - https://www.gov.uk/government/publications/approved-offshore-reporting-funds
  - https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a.htm
---

## 1. What it is

`ROBT` is the First Trust Nasdaq Artificial Intelligence and Robotics ETF, a U.S.-listed equity fund launched on `2018-02-21` (CUSIP `33738R720`, ISIN `US33738R7200`). It tracks the Nasdaq CTA Artificial Intelligence & Robotics Index (`NQROBO`) before fees and expenses. The Consumer Technology Association classifies eligible global stocks into three tiers: Engagers (`60%` target weight), Enablers (`25%`), and Enhancers (`15%`). Constituents are equal-weighted inside each tier, reconstituted semi-annually, and rebalanced quarterly after the third Friday of March, June, September, and December.

As of `2026-12-24`, First Trust reports `$698.54M` in net assets across `110` equity holdings and a `0.65%` total expense ratio. Sector weights concentrate in technology (`~54%`) and industrials (`~23%`), with smaller weights in healthcare and consumer cyclicals. `ROBT` trades on Nasdaq during regular U.S. hours (`09:30–16:00` ET) and pays distributions semi-annually in June and December. Liquidity is thin relative to core index funds: 252-day median daily volume is `49,550` shares (`$2.64M` a day), and First Trust reports a `0.19%` (`19 bps`) 30-day median bid-ask spread (`registry/tickers/ROBT.yaml`).

For tax treatment (`open_familyoffice/tax.py` and `open_familyoffice/offshore_funds/__init__.py`), `ROBT` is a U.S.-domiciled RIC ETF. U.S. taxable investors pay ordinary income or qualified dividend rates on semi-annual distributions and short- or long-term capital gains on disposals. For UK residents, HMRC's approved offshore reporting-fund list includes `US33738R7200` with effect from `2020-10-01` (fiscal year ending `09/30`). Gains on units acquired before `2020-10-01` are offshore income gains unless a deemed disposal election applies under SI 2009/3001 reg 48. Later holdings qualify for capital gains tax.

## 2. Who runs it

First Trust Advisors L.P. serves as the fund's investment adviser, and Bank of New York Mellon Corp acts as investor servicing agent (`ftportfolios.com`). First Trust manages `ROBT` passively to replicate `NQROBO` rather than exercising discretionary stock selection. Nasdaq, Inc. calculates and maintains the index using company tier classifications supplied by the Consumer Technology Association (`indexes.nasdaqomx.com`).

## 3. The data

The store tracks `ROBT` through `yahoo-finance` daily adjusted and unadjusted OHLCV bars (`registry/tickers/ROBT.yaml`). Our copy spans `2018-03-05` to `2026-12-24` (`2,216` bars, `2,215` returns, `0` gaps longer than 7 days, longest gap 4 calendar days). The series opens eight trading days after the `2018-02-21` inception date. Yahoo Finance adjusts historical prices backward for semi-annual distributions and splits, and daily bars close at `16:00` ET.

**Survivorship:** `ROBT` is an active ETF with an 8.8-year live tape, so it has no post-launch survivorship gap inside its own price series. It cannot show pre-2018 cycle behavior, intraday bid-ask spreads, creation-redemption flows, daily portfolio holdings, or index reconstitution turnover. A strategy needing constituent-level signals would require point-in-time `NQROBO` membership tables, ETF flow data, and intraday NBBO quotes.

## 4. How it behaves

From `2018-03-05` to `2026-12-24`, `ROBT` returned `7.23%` a year at `25.76%` annual volatility, giving a Sharpe ratio of `0.29 ± 0.34` over `DTB3`. Its largest drawdown was `44.47%` from `2021-02-12` to `2022-10-14` during the post-pandemic valuation reset and Federal Reserve tightening cycle. Recovery took `1,326` calendar days, leaving buy-and-hold investors underwater for more than three and a half years. Daily returns show negative skew (`-0.31`), heavy kurtosis (`9.28`), and fat tails (Hill tail exponent `3.01 ± 0.29` lower, `3.29 ± 0.31` upper).

Daily returns show statistically significant lag-1 mean reversion (`-0.050` vs. Bartlett SE `0.021`), paired with strong volatility clustering (absolute autocorrelation `0.214` at lag 1 and `0.212` at lag 5). Calendar means are noisy across weekdays and months, with weakest averages in March (`-0.149% ± 0.184%`) and September (`-0.116% ± 0.094%`) and strongest in November (`+0.209% ± 0.133%`). Across `VIXCLS` and `T10Y2Y` regimes, `ROBT` earns positive average returns in calm regimes (Conditions 1 and 2, `96.4%` of days: `+0.119%/d` and `+0.062%/d`). In stressed volatility regimes (Conditions 3 and 4, `3.5%` of days), returns drop to `-0.896%/d` and `-0.735%/d` at `3.58%` and `4.58%` daily standard deviation.

`ROBT` moves tightly with broad U.S. equities and growth benchmarks: correlation `0.874` and beta `1.18 ± 0.03` to `SPY`, `0.188` to `AGG`, `0.195` to `GLD`, and `0.327` to `BTC-USD`. Against equity peers in the local store over `2018–2026`, daily correlation is `0.877` with `QQQ`, `0.856` with `IWM`, and `0.817` with `SMH`. Calendar returns swung from `+46.18%` in 2020 and `+27.77%` in 2023 to `-34.94%` in 2022 and `-0.41%` in 2024. The latest dependency-graph build has no usable edge for `ROBT`.

## 5. What drives it

Four strands of empirical finance literature frame `ROBT`'s risk and return profile:

- **Thematic launch timing and attention:** Ben-David, Franzoni, Kim, and Moussawi (2023) show that specialized ETFs launch after strong past returns. They underperform broad benchmarks by roughly `30%` risk-adjusted over five years ([etf-competition-for-attention.md](../literature/etf-competition-for-attention.md)).
- **AI scale concentration:** Babina, Fedyk, He, and Hodson (2024) find that firm-level AI investment lifts sales (`+19.5%`), employment (`+18.1%`), and valuation (`+22.3%`) per standard deviation. Those gains concentrate in ex-ante large superstar firms ([ai-investment-firm-growth.md](../literature/ai-investment-firm-growth.md)). That scale bias creates a structural headwind for `ROBT`'s tiered equal-weighting.
- **Automation substitution and cyclicality:** Zhang (2019) shows that high routine-task labor firms hold an automation replacement option. That option hedges downturns and lowers expected stock returns by `3.1%/yr` ([labor-technology-substitution.md](../literature/labor-technology-substitution.md)).
- **Displacement risk in innovation baskets:** Gârleanu, Kogan, and Panageas (2012) show that innovation-heavy growth equities hedge technological displacement. They therefore carry lower equilibrium expected returns than value incumbents ([displacement-risk-asset-returns.md](../literature/displacement-risk-asset-returns.md)). Pástor and Veronesi (2009) add that beta and volatility peak as technological revolutions move from idiosyncratic novelty to systematic adoption ([technological-revolutions-stock-prices.md](../literature/technological-revolutions-stock-prices.md)).

## 6. What the project knows

`ROBT` is newly registered in this PR (`registry/tickers/ROBT.yaml`). No earlier draw in `registry/draws/` targeted `ROBT`. The harness evaluates ten systematic `ROBT` strategies in `backtests/robt-*.json`:

- **Candidates (4):** `robt-smh-silicon-vs-robotics-duel` (Sharpe `+0.514`, StepM pass), `robt-vgt-broad-tech-duel` (Sharpe `+0.512`), `robt-qqq-superstar-vs-thematic-duel` (Sharpe `+0.479`, StepM pass), and `robt-gld-displacement-hedge-barbell` (Sharpe `+0.410`).
- **Rejected (6):** `robt-iwm-small-cap-automation-duel` (Sharpe `+0.248`), `robt-yield-curve-steep-trend` (Sharpe `+0.168`), `robt-vol-managed-long-trend` (Sharpe `+0.045`), `robt-tlt-duration-barbell` (Sharpe `-0.041`), `robt-short-term-momentum-weekly` (Sharpe `-0.303`), and `robt-vix-calm-regime-trend` (Sharpe `-0.965`).

Every single-ticker `ROBT` timing strategy failed over the `2018–2026` live tape, while the four monthly dual-momentum switches with mega-cap tech (`SMH`, `VGT`, `QQQ`) or gold (`GLD`) cleared DSR and drawdown caps. None of the ten strategies qualified for the shared pool.

## 7. This quarter

### The quarter's news

`ROBT` closed `2026-12-24` at `$54.47`, down `8.00%` in Q4 2026 and `10.75%` below its `2026-10-05` all-time high (`$61.06` close), leaving 2026 YTD total return at `+5.08%`. `gdelt` has no series for `ROBT`, so news-sentiment counts are not applicable. Macro policy and AI-sector repricing drove the quarter's largest sessions (`scripts/ticker_news.py ROBT`):

- **`2026-10-05` (session `+1.45%`, `+0.77%` vs. `SPY`):** `ROBT` reached its all-time closing high of `$61.06` during early-quarter AI momentum.
- **`2026-10-28` (session `+0.90%`, `+0.56%` vs. `SPY`):** During the session (`14:00` ET), the FOMC held the federal funds target range at `3.75%–4.00%` in a split vote.
- **`2026-10-30` (session `-4.17%`, `-2.40%` vs. `SPY`):** Broad technology and AI-hardware selling hit mid-cap Engagers hard ahead of the U.S. midterm elections.
- **`2026-11-05` (session `-5.93%`, `-1.52%` vs. `SPY`):** Following the U.S. midterm elections, a broad AI and semiconductor liquidation hit data-center and robotics names on regulatory and power-grid concerns.
- **`2026-11-20` and `2026-11-23` (sessions `-5.64%` and `+6.14%`, `-2.00%` and `+1.43%` vs. `SPY`):** Severe AI-sector whipsaw followed Nvidia's Q3 FY27 earnings (`2026-11-17`) and leadership turmoil. Those sessions produced the quarter's second-worst drop and its strongest rebound.
- **`2026-12-09` (session `+0.60%`, `+0.54%` vs. `SPY`):** During the session (`14:00` ET), the FOMC voted `12–0` to raise the federal funds target range by `25 bps` to `4.00%–4.25%` (`federalreserve.gov`).
- **`2026-12-11` (session `+0.79%`, `+0.54%` vs. `SPY`):** `ROBT` traded ex-dividend for its semi-annual year-end distribution (payable `2026-12-31`).
- **`2026-12-21` (session `+1.65%`, `+1.09%` vs. `SPY`):** The quarterly `NQROBO` index rebalance took effect at the market open following the third Friday of December (`2026-12-18`).

### Ahead

Three scheduled calendar items fall between `2026-12-24` and the end of Q1 2027 (`2027-03-31`):

- **`2026-12-31`:** Payment date for `ROBT`'s semi-annual year-end distribution.
- **Q1 2027 FOMC meetings:** Rate-path updates following December's `4.00%–4.25%` hike remain a primary discount-rate driver for long-duration AI and robotics equities.
- **`2027-03-22` (open after third Friday of March):** Scheduled quarterly `NQROBO` index rebalance and semi-annual reconstitution review (`indexes.nasdaqomx.com`).

## 8. Ideas

**Hindsight.** Every statistic in sections 4 and 7 is in-sample relative to `data_through: 2026-12-24` and describes past behavior rather than a verified edge.

- **Volatility-managed trend gating (`ROBT` / `SHY`):** Motivated by `ROBT`'s `VIXCLS` regime cliff and Pástor and Veronesi (2009) (`../literature/technological-revolutions-stock-prices.md`), scale `ROBT` exposure inversely with realized volatility above trend. Refutation test: net Sharpe fails to beat buy-and-hold `ROBT` or fails `DSR >= 0.95` after `19 bps` spreads (`data_through: 2026-12-24`).
- **Mega-cap AI vs. equal-weighted thematic duel (`ROBT` vs. `QQQ` / `SMH`):** Motivated by Babina et al. (2024) (`../literature/ai-investment-firm-growth.md`) and Ben-David et al. (2023) (`../literature/etf-competition-for-attention.md`), rotate monthly into whichever of `ROBT` or `QQQ` (or `SMH`) leads on trailing momentum, with cash fallback in downtrends. Refutation test: net Sharpe lags `1/N` equal-weight `ROBT`/`QQQ` (or `ROBT`/`SMH`) or fails `DSR >= 0.95` (`data_through: 2026-12-24`).
- **Automation vendors vs. broad small-caps (`ROBT` vs. `IWM`):** Motivated by Zhang (2019) (`../literature/labor-technology-substitution.md`) and `ROBT`'s `0.856` daily correlation to `IWM`, hold `ROBT` when trailing relative strength beats `IWM` and rotate into `IWM` otherwise. Refutation test: net Sharpe trails `1/N` `ROBT`/`IWM` after `19 bps` spreads (`data_through: 2026-12-24`).
- **Innovation-vs-real-asset barbell (`ROBT` + `GLD`):** Motivated by Gârleanu et al. (2012) (`../literature/displacement-risk-asset-returns.md`) and `ROBT`'s low `0.195` correlation to `GLD`, pair trend-gated `ROBT` with `GLD` in an inverse-volatility or equal-risk barbell. Refutation test: net Sharpe fails to beat `1/N` `ROBT`/`GLD` or fails `DSR >= 0.95` (`data_through: 2026-12-24`).
- **Low-turnover VIX-calm trend filter (`ROBT` / `SHY`):** Test whether a calm-VIX trend filter cuts the `-44.47%` drawdown without losing its edge to `19 bps` spreads. Refutation test: net Sharpe falls below buy-and-hold `ROBT` or fails `DSR >= 0.95` (`data_through: 2026-12-24`).
