---
ticker: VIG
written: 2026-12-27T05:00:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  Vanguard Dividend Appreciation ETF (VIG) holds U.S. equities with at least ten consecutive
  years of rising regular dividends while excluding the highest-yielding quartile and REITs.
  Across twenty years of daily history it delivered lower volatility and a smaller drawdown
  than the broad market with a 0.84 SPY beta, though its benchmark changed in September 2021.
sources:
  - https://investor.vanguard.com/investment-products/etfs/profile/vig
  - https://www.spglobal.com/spdji/en/indices/strategy/sp-us-dividend-growers-index/
  - https://www.gov.uk/government/publications/approved-offshore-reporting-funds
  - https://www.federalreserve.gov/newsevents/pressreleases.htm
---

## 1. What it is

Vanguard Dividend Appreciation ETF (`VIG`) is a U.S.-domiciled exchange-traded fund listed on NYSE Arca. It launched on April 21, 2006, carries CUSIP `921908844` and ISIN `US9219088443`, and charges a `0.04%` annual expense ratio.

Since September 20, 2021, `VIG` tracks the S&P U.S. Dividend Growers Index. Before that date, it tracked the Nasdaq US Dividend Achievers Select Index. The S&P index selects U.S. common stocks with at least ten consecutive years of increasing regular annual dividend payments. It excludes Real Estate Investment Trusts and removes the top 25% highest-yielding eligible companies at initial selection to avoid yield traps. Existing holdings exit if their yield rises into the top 15%. S&P weights constituents by modified market capitalization with a 4% single-stock cap at the annual March reconstitution.

The fund holds roughly 335 to 340 stocks and manages roughly \$115 billion to \$127 billion in net assets. Its largest sector weights sit in information technology, financials, industrials, and consumer staples. Over the last 252 trading days through `2026-12-24`, median daily volume was `1.16M` shares or `\$267.04M`. Vanguard reports a 30-day median bid-ask spread of `0.01%` (`1` bp, recorded in `registry/tickers/VIG.yaml`). Regular distributions paid `\$3.831` per share across four 2026 ex-dividend dates (`2026-03-27`, `2026-06-26`, `2026-09-28`, and `2026-12-21`), a `1.56%` trailing yield at the `\$245.15` close.

Under `open_familyoffice/costs/tax.py`, `VIG` is a U.S.-listed equity ETF. For U.S. taxable investors, realized gains follow short-term or long-term capital-gains brackets, and most ordinary dividends qualify for qualified-dividend rates. For UK investors under `open_familyoffice/offshore_funds/__init__.py`, `VIG` (`US9219088443`) holds HMRC approved offshore reporting-fund status since `2011-02-01` (HMRC reference `V0018-0002`). UK tax rules therefore treat gains on holdings opened on or after `2011-02-01` as capital gains rather than offshore income gains. Annual excess reportable income still remains taxable.

## 2. Who runs it

The Vanguard Group, Inc. sponsors and advises `VIG` through its Equity Index Group. Prospectus disclosures name Aaron Choi, Kenny Narzikul, Chris Nieves, Jena Stenger, and William Coleman as portfolio managers on the passive indexing team.

S&P Dow Jones Indices LLC owns, calculates, and governs the S&P U.S. Dividend Growers Index, including its annual March reconstitution and yield-exclusion thresholds. Vanguard's team replicates the index rather than making active security picks.

SEC Form 4 insider trading filings (`sec-insiders`) do not apply to an index ETF.

## 3. The data

`registry/tickers/VIG.yaml` registers one price source: `yahoo-finance` daily bars (`VIG`). The store holds `5,196` daily bars from `2006-05-02` through `2026-12-24` (`5,195` daily returns), with a `1.0d` median spacing and zero gaps longer than seven days. The longest gap is `5d` (`2006-12-29` to `2007-01-03`).

**Index-switch discontinuity:** `VIG` changed its target benchmark from the Nasdaq US Dividend Achievers Select Index to the S&P U.S. Dividend Growers Index on `2021-09-20`. Full-sample backtests from 2006 combine two distinct index rules under one ticker.

Several data gaps limit what our store can test:

- **No intraday bars.** `VIG` has no registered hourly series (`alpha-vantage-intraday`), so intraday or opening-range rules cannot run on it.
- **No constituent history.** The store holds ETF-level OHLCV and dividends only, not historical constituent weights, dividend-growth streaks, or index additions and deletions.
- **No `gdelt` news series.** `gdelt` tracks no mention series for `VIG`.
- **Adjusted-close convention.** Yahoo Finance retroactively scales historical `Adj Close` for distributions. That convention differs slightly from unadjusted total-return reinvestment when investors pay tax or face dividend delays.

## 4. How it behaves

From `2006-05-02` through `2026-12-24`, `VIG` returned `10.16%` a year with `16.90%` annual volatility, producing a `0.55 ± 0.22` Sharpe ratio over `DTB3`. Its largest drawdown was `46.80%` from `2007-10-09` to `2009-03-09` during the global financial crisis, recovering in `709` days. Daily returns exhibit slight negative skew (`-0.13`), heavy tails (`15.31` kurtosis against `3` for a normal distribution), and nearly symmetric Hill tail exponents (`2.31 ± 0.14` lower, `2.41 ± 0.15` upper).

Daily returns show strong short-horizon mean reversion and persistent volatility clustering. With a Bartlett IID standard error of `0.014`, lag-1 raw autocorrelation is `-0.116` (more than eight standard errors below zero). Lag-5 (`-0.002`) and lag-21 (`-0.022`) raw autocorrelations sit near zero. Absolute-return autocorrelations remain large at lag 1 (`0.332`), lag 5 (`0.362`), and lag 21 (`0.205`).

Calendar effects are mild across weekdays, ranging from `0.032% ± 0.032%` on Wednesday to `0.072% ± 0.032%` on Tuesday. Across months, July (`0.106% ± 0.035%`), November (`0.132% ± 0.057%`), and April (`0.094% ± 0.054%`) had the highest daily means, whereas September (`-0.013% ± 0.046%`) was the only negative month.

Conditioned on `VIXCLS` and `T10Y2Y`, `VIG` separates sharply between calm and stressed regimes. In Condition 1 (43.3% of days, `n = 2,247`), the daily mean is `+0.084% ± 0.015%` with `0.723%` daily standard deviation. In Condition 2 (46.7%, `n = 2,425`), the mean is `+0.045% ± 0.021%` with `1.026%` standard deviation. In high-volatility Conditions 3 (1.8%, `n = 93`) and 4 (8.3%, `n = 430`), daily means turn negative (`-0.394% ± 0.214%` and `-0.077% ± 0.097%`) while daily volatility doubles above `2.0%`.

Against benchmarks, `VIG` correlates tightly with `SPY` (`0.959`, Newey-West beta `0.84 ± 0.01`), confirming its defensive large-cap tilt. Correlations with `AGG` (`-0.012`, beta `-0.04 ± 0.12`), `GLD` (`0.066`, beta `0.06 ± 0.02`), and `BTC-USD` (`0.216`, beta `0.06 ± 0.01`) are low. Across registered equity peers, daily return correlations are `+0.930` with `SCHD`, `+0.873` with `IWM`, `+0.847` with `QQQ`, `+0.846` with `VHT`, `+0.835` with `VGT`, `+0.820` with `SPYD`, `+0.631` with `KO`, `+0.626` with `JNJ`, `+0.540` with `VZ`, `-0.279` with `IEF`, and `-0.297` with `TLT`. The latest dependency-graph build contains no usable edge for `VIG`.

## 5. What drives it

Three economic mechanisms govern `VIG`'s risk and return profile relative to both broad equities (`SPY`) and high-yield dividend funds (`SCHD`, `SPYD`).

- **Dividend smoothing as a durable-earnings filter.** In [dividend-partial-adjustment-lintner.md](../literature/dividend-partial-adjustment-lintner.md), Lintner (1956) shows that boards raise dividends gradually and only when they expect higher earnings to persist. Requiring ten consecutive annual increases filters out volatile earners.
- **Dividend increases and future profitability.** In [dividend-changes-future-profitability.md](../literature/dividend-changes-future-profitability.md), Nissim and Ziv (2001) show that regular dividend increases predict higher future earnings over the next two years. That link aligns `VIG` with quality and profitability factors ([gross-profitability-premium.md](../literature/gross-profitability-premium.md), [quality-minus-junk.md](../literature/quality-minus-junk.md)).
- **Agency discipline and yield-trap exclusion.** In [determinants-of-dividend-smoothing.md](../literature/determinants-of-dividend-smoothing.md), Leary and Michaely (2011) show that mature, cash-rich, financially unconstrained firms smooth dividends most. Excluding the top-yielding quartile keeps `VIG` out of distressed payers. It also reduces the rate-driven yield-chasing duration documented in [reaching-for-dividends.md](../literature/reaching-for-dividends.md), [dividend-disconnect.md](../literature/dividend-disconnect.md), and [catering-theory-dividends.md](../literature/catering-theory-dividends.md).

Because `VIG`'s trailing yield is only `1.56%` and mega-cap technology and financials dominate its top weights, it behaves like a low-beta quality core fund. It does not behave like a bond proxy.

## 6. What the project knows

`VIG` was newly registered in `2026Q4` with no prior draws in `registry/draws/`. Ten systematic strategies now use `VIG`:

- **Candidates:** `vig-gld-quality-gold-barbell` (StepM pass, shared-pool qualifier), `vig-qqq-defensive-growth-switch` (StepM pass), `vig-spy-quality-core-duel`, `vig-yield-curve-regime-trend`, `vig-vix-calm-quality-trend`, and `vig-rate-regime-duration-filter`.
- **Rejected:** `vig-schd-dividend-factor-duel`, `vig-spyd-growth-vs-yield-duel`, `vig-tlt-quality-treasury-barbell`, and `vig-short-term-pullback-trend`.

## 7. This quarter

### The quarter's news

Not applicable for `gdelt` sentiment because `gdelt` tracks no mention series for `VIG`.

Through `2026-12-24`, `VIG` closed at `\$245.15` (`-2.99%` below its all-time total-return high), up `12.90%` year to date (`11.54%` price return) and `5.07%` in `2026Q4`. Three sessions stood out during the quarter, evaluated with `scripts/ticker_news.py VIG`:

- **2026-11-05 (session): AI and post-midterm equity selloff.** Broad U.S. equities sold off sharply during the session on AI infrastructure spending concerns and post-midterm uncertainty. `VIG` fell `-3.34%` but beat `SPY` by `+1.07%`, illustrating its defensive beta during tech-led drawdowns.
- **2026-12-10 (session): post-FOMC hawkish hike selloff.** Following the Federal Reserve's December 9 rate hike of 25 basis points (to `4.00%–4.25%`) and hawkish tightening guidance, equities dropped sharply in the next full session. `VIG` fell `-2.52%` while outperforming `SPY` by `+0.42%`.
- **2026-12-21 (session): Q4 regular ex-dividend.** `VIG` traded ex-dividend for `\$1.069` per share, its largest distribution of 2026. Total return on the session was `+0.23%` (`-0.33%` less `SPY`).

### Ahead

- **March 2027 annual index reconstitution.** S&P Dow Jones Indices rebalances the S&P U.S. Dividend Growers Index every March. The rebalance applies the ten-year growth rule, the top-25% yield exclusion, the top-15% exit rule, and the 4% single-stock cap.
- **March 2027 quarterly distribution.** `VIG` pays quarterly dividends near the end of March, June, September, and December.
- **Q1 2027 FOMC meetings.** Further monetary tightening or rate-path revisions will test whether `VIG`'s `0.84` beta continues to cushion equity drawdowns relative to `SPY` and `QQQ`.

## 8. Ideas

- **VIX-gated defensive quality rotation (`VIG` vs `QQQ` or `SPY`).** Motivated by `VIG`'s `0.84` beta, Condition 3/4 stress profile, and Leary and Michaely (2011). Hold higher-beta equities when `VIXCLS` is low and switch to `VIG` or cash when volatility rises. Refute if net Sharpe or drawdown trails static `VIG` or `1/N` out of sample (`data_through: 2026-12-24`).
- **Dividend-growth vs high-yield relative-strength duel (`VIG` vs `SCHD` and `SPYD`).** Motivated by Nissim and Ziv (2001) and Jiang and Sun (2020). Rotate into whichever dividend factor leads over 63 to 126 trading days. Refute if momentum switching trails `1/N` after spreads and taxes (`data_through: 2026-12-24`).
- **Rate-regime barbell (`VIG` vs `TLT` or `IEF`).** Motivated by `VIG`'s `-0.297` correlation with `TLT` and low `1.56%` yield. Switch or risk-parity balance between `VIG` and Treasuries conditioned on `DGS10` trend. Refute if net Sharpe trails `1/N` (`data_through: 2026-12-24`).
- **Short-horizon pullback filter on `VIG`.** Motivated by `VIG`'s `-0.116` lag-1 autocorrelation (`>8` SE) while staying inside a positive long-term trend. Test whether buying short pullbacks or scaling exposure by realized volatility beats buy-and-hold net of `1` bp spread (`data_through: 2026-12-24`).
- **Defensive quality plus gold barbell (`VIG` + `GLD`).** Motivated by `VIG`'s `0.066` correlation with `GLD` and inflation-tightening risk seen in Q4 2026. Test inverse-volatility or trend-gated blending of `VIG` and `GLD`. Refute if net Sharpe and max drawdown trail `1/N` (`data_through: 2026-12-24`).
