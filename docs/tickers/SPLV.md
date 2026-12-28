---
ticker: SPLV
written: 2026-12-28T02:05:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  SPLV is the Invesco S&P 500 Low Volatility ETF, holding the 100 least volatile S&P 500
  stocks weighted by inverse trailing volatility without sector caps. Over 2011 to 2026, it
  delivered a 9.97% annual return with 14.42% volatility, a 0.62 Sharpe ratio, and a 0.67
  market beta, but fell 36.25% in the March 2020 crash. Its unconstrained sector tilts
  create interest-rate sensitivity and crowding risk that motivate tactical trend, regime,
  duel, and cross-asset tests.
sources:
  - https://www.invesco.com/us/financial-products/etfs/product-detail?audienceType=Investor&ticker=SPLV
  - https://www.spglobal.com/spdji/en/indices/strategy/sp-500-low-volatility-index/
  - https://www.gov.uk/government/publications/approved-offshore-reporting-funds
---

# SPLV — Invesco S&P 500 Low Volatility ETF

## 1. What it is

`SPLV` is the Invesco S&P 500 Low Volatility ETF, an open-end exchange-traded fund launched on May 5, 2011. Invesco Capital Management LLC manages the fund, which tracks the S&P 500 Low Volatility Index published by S&P Dow Jones Indices. The index selects the 100 stocks in the S&P 500 with the lowest realized daily return volatility over the trailing 12 months (252 trading sessions). Constituents receive weights proportional to the inverse of their trailing volatility. The index imposes no sector constraints and rebalances quarterly after the close on the third Friday of February, May, August, and November.

Because the index has no sector caps, `SPLV` concentrates heavily in defensive and rate-sensitive sectors. Recent allocations cluster around utilities (roughly 27%), financials (roughly 26%), and real estate (roughly 18%). Industrials account for roughly 12% and consumer staples for roughly 7%, with under 1% in technology and communication services combined. The fund carries a 0.25% annual expense ratio, manages roughly \$7.5 billion in assets, and pays monthly distributions yielding roughly 2.3% to 2.5%.

`SPLV` trades on NYSE Arca during regular U.S. market hours (09:30 to 16:00 Eastern) in USD. Liquidity is deep: its 252-day median daily dollar volume through 2026-12-24 is \$190.36 million, and `registry/tickers/SPLV.yaml` records a 2 bps round-trip spread assumption.

Under `open_familyoffice/tax.py`, a U.S. taxable account faces ordinary income tax on monthly distributions, mostly qualified dividends plus non-qualified REIT income. Sales trigger short-term or long-term capital gains tax. Under `open_familyoffice/offshore_funds/__init__.py`, `SPLV` (ISIN `US46138E3541`) is an approved UK HMRC offshore reporting fund with effect from 2022-09-01. UK holdings opened on or after 2022-09-01 qualify for capital gains tax treatment rather than offshore income gain rates. Holdings opened before 2022-09-01 require a Regulation 48 deemed-disposal election to avoid offshore income gain treatment on later disposals.

## 2. Who runs it

Invesco Capital Management LLC, a subsidiary of Invesco Ltd., sponsors and manages `SPLV` as a passive index-tracking ETF. S&P Dow Jones Indices LLC owns, maintains, and calculates the underlying S&P 500 Low Volatility Index under its published rules. Because `SPLV` is a passive index fund rather than an operating company, corporate officer biographies and Form 4 insider filings do not apply.

## 3. The data

`registry/tickers/SPLV.yaml` pulls daily OHLCV and split- and dividend-adjusted close series from `yahoo-finance` under symbol `SPLV`. Our store holds 3,934 daily bars from 2011-05-05 through 2026-12-24, with 3,933 daily returns and zero gaps exceeding seven calendar days. The longest gap is five calendar days (2012-10-26 to 2012-10-31) during the Hurricane Sandy market closure.

- **Adjustment conventions.** Adjusted closes fold monthly cash distributions into total return without modelling dividend withholding tax or reinvestment delay.
- **No constituent or sector history.** Our store does not hold historical index constituents, quarterly rebalance weights, or historical sector exposures. Backtests cannot directly measure `SPLV`'s historical valuation spread or ex-ante duration from local files.
- **Post-2011 sample only.** Because `SPLV` launched in May 2011, its live history misses the 2000–2002 dot-com bust and the 2008–2009 global financial crisis.
- **Wanted data.** Point-in-time historical constituent weights, quarterly turnover logs, and index-level P/E and dividend-yield spreads versus `SPY` would enable direct valuation-cycle tests.

## 4. How it behaves

From 2011-05-05 through 2026-12-24 (3,934 bars), `SPLV` delivered a 9.97% annualized total return with 14.42% annualized volatility. Its Sharpe ratio over 3-month Treasury bills (`DTB3`) is 0.62 ± 0.25. `SPLV` closed at \$76.32 on 2026-12-24, 2.8% below its 2026-11-04 nominal peak of \$78.51.

**Drawdown and tail behavior.** `SPLV`'s largest drawdown was 36.25% from 2020-02-14 to 2020-03-23, recovering in 394 calendar days. During that liquidity shock, `SPLV`'s heavy exposure to REITs, utilities, and financials caused it to drop slightly deeper than `SPY`. Daily returns show negative skew (-0.59) and extreme excess kurtosis (27.45 against a normal value of 3). Hill tail exponents confirm heavy tails at 2.38 ± 0.17 lower and 2.78 ± 0.20 upper.

**Serial dependence and calendar effects.** Daily returns exhibit strong lag-1 mean reversion (-0.129 against a Bartlett standard error of 0.016) alongside strong volatility clustering. Absolute return autocorrelation reaches 0.419 at lag 1, 0.356 at lag 5, and 0.166 at lag 21. Across calendar days, Friday (+0.086% ± 0.031%) and Tuesday (+0.060% ± 0.030%) show the highest historical daily means, while Monday and Wednesday sit near zero (+0.002%). Across months, November (+0.128% ± 0.040%) and July (+0.096% ± 0.034%) are strongest, while September (-0.064% ± 0.044%) is weakest.

**Macro regimes and benchmark links.** Across the four `VIXCLS` and `T10Y2Y` market conditions, `SPLV` earned positive daily returns in calm regimes. Condition 1 averaged +0.068% ± 0.015% over 46.9% of days, and condition 2 averaged +0.050% ± 0.018% over 48.3% of days. During volatility spikes, condition 3 averaged -0.864% ± 0.464% (2.707% daily std), and condition 4 averaged -0.182% ± 0.214% (2.639% daily std). Against benchmarks, `SPLV` correlates 0.793 with `SPY` (beta 0.67 ± 0.04) and 0.108 with `AGG` (beta 0.32 ± 0.13). It correlates 0.078 with `GLD` (beta 0.07 ± 0.02) and 0.141 with `BTC-USD` (beta 0.04 ± 0.01). The latest dependency graph records no usable edge for `SPLV`.

## 5. What drives it

Academic and practitioner research highlights four competing mechanisms behind `SPLV`'s returns and risks.

- **Behavioral demand and benchmark limits.** `../literature/benchmarks-limits-to-arbitrage-low-vol.md` (Baker, Bradley & Wurgler, 2011) and `../literature/the-volatility-effect.md` (Blitz & van Vliet, 2007) argue that retail lottery preference and unlevered institutional tracking-error mandates misprice low-volatility stocks. `../literature/betting-against-beta.md` (Frazzini & Pedersen, 2014) links the anomaly to leverage constraints.
- **Factor spanning and defensive skepticism.** `../literature/understanding-defensive-equity.md` (Novy-Marx, 2014) and `../literature/betting-against-betting-against-beta.md` (Novy-Marx & Velikov, 2022) argue that size, value, and profitability explain defensive equity alpha once a screen removes small unprofitable growth firms. Because `SPLV` selects only from S&P 500 large caps, it excludes micro-caps by design.
- **Construction, turnover, and equity duration.** `../literature/low-volatility-construction-methods.md` (Chow, Hsu, Kuo & Li, 2014) compares heuristic inverse-volatility ranking (`SPLV`'s exact rule) with minimum-variance optimization (`../literature/minimum-variance-us-equity.md`). They find that value, betting-against-beta, and interest-rate duration drive low-volatility returns, while unconstrained screens suffer from sector concentration and turnover.
- **Cyclicality, valuation, and crowding.** `../literature/low-volatility-cycles.md` (Garcia-Feijóo, Kochard, Sullivan & Wang, 2015) shows that low-volatility performance moves in multi-year cycles governed by initial valuations and momentum. `../literature/volatility-effect-revisited.md` (Blitz, van Vliet & Baltussen, 2020) confirms long-horizon persistence back to 1929 while warning that rigid, generic low-volatility indexes face crowding and valuation bloat.

## 6. What the project knows

Before this report, `SPLV` had no registered strategies, portfolios, or earlier draws in `registry/`. Across our defensive-equity research, `docs/tickers/SPHD.md`, `docs/tickers/SCHD.md`, `docs/tickers/VIG.md`, and `docs/tickers/DIV.md` showed that defensive ETFs rarely beat simple benchmarks on raw Sharpe ratio. Cross-asset barbells with `GLD` and selective relative-strength duels often improve drawdown control.

## 7. This quarter

### The quarter's news

`SPLV` gained +8.90% on a total-return basis in Q4 2026 through 2026-12-24, accounting for nearly all of its +9.34% full-year 2026 total return. The main operational event of the quarter was the S&P 500 Low Volatility Index quarterly reconstitution, effective after the close on Friday 2026-11-20. On the first trading session under the new weights (Monday 2026-11-23), `SPLV` rose +1.00%, lagging `SPY` by -3.71% as broad equities rallied sharply.

`gdelt` has no series or mentions for `SPLV`, so news sentiment is not applicable.

### Ahead

The next S&P 500 Low Volatility Index quarterly reconstitution takes effect after the close on Friday 2027-02-19. It uses trailing 252-day volatility through late January 2027. Monthly distributions continue on Invesco's regular ex-dividend calendar. Key macro catalysts for Q1 2027 include Federal Reserve rate decisions and long-end Treasury yield moves. `SPLV`'s positive `AGG` beta (0.32 ± 0.13) and heavy utilities and REIT weights amplify those moves.

## 8. Ideas

- **Volatility-managed `SPLV` trend:** Test inverse-volatility position sizing with a long-term trend filter (`../literature/volatility-managed-portfolios.md`). Refuted if net Sharpe fails to beat `SPLV` buy-and-hold. `data_through: 2026-12-24`.
- **VIX calm-regime gate on `SPLV`:** Hold `SPLV` only when `VIXCLS` stays below a stress threshold and price trends upward. Refuted if post-cost Sharpe and drawdown fail to beat buy-and-hold. `data_through: 2026-12-24`.
- **Interest-rate cap trend on `SPLV`:** Exit `SPLV` when 10-year Treasury yields (`DGS10`) rise above a cap (`../literature/low-volatility-construction-methods.md`). Refuted if net Sharpe and drawdown do not beat buy-and-hold. `data_through: 2026-12-24`.
- **`SPLV` vs. `SPY` relative-strength duel:** Rotate between `SPLV` and `SPY` on trailing momentum (`../literature/low-volatility-cycles.md`). Refuted if net Sharpe trails `1/N` or fails OOS. `data_through: 2026-12-24`.
- **`SPLV` vs. `QQQ` barbell duel:** Rotate between defensive low-volatility equities (`SPLV`) and high-beta growth (`QQQ`) using trend and relative strength. Refuted if net Sharpe trails `1/N` or produces negative `FF5+Mom` alpha. `data_through: 2026-12-24`.
- **`SPLV` vs. `SCHD` and `VIG` defensive duels:** Rotate between pure low-volatility (`SPLV`) and dividend quality (`SCHD`, `VIG`) using momentum (`../literature/understanding-defensive-equity.md`). Refuted if rotation adds turnover drag without beating `1/N`. `data_through: 2026-12-24`.
- **`SPLV` + `GLD` real-asset barbell:** Combine `SPLV` with `GLD` (0.078 correlation) using trend or inverse-volatility weighting. Refuted if net Sharpe trails `1/N` or fails post-2020 OOS. `data_through: 2026-12-24`.
- **`SPLV` + `TLT` defensive duration barbell:** Pair `SPLV` with long Treasuries (`TLT`) under trend filtering (`../literature/low-volatility-construction-methods.md`). Refuted if simultaneous rate-hike drawdowns defeat diversification. `data_through: 2026-12-24`.
- **Short-term mean-reversion pullback inside uptrend:** Enter `SPLV` on short pullbacks when long-term trend stays positive, testing its -0.129 lag-1 autocorrelation. Refuted if transaction costs remove raw pullback gains. `data_through: 2026-12-24`.
