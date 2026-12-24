---
ticker: STX
written: 2026-12-23T11:20:00Z
quarter: 2026Q4
data_through: 2026-12-21
driver: ""
summary: >-
  The ordinary shares of Seagate Technology Holdings plc, an Irish-domiciled data storage
  manufacturer that forms a nearline hard-disk duopoly with Western Digital. Across 24.0 years
  of daily history (2002 to 2026), annual return is 21.88% at 47.24% volatility, marked by an
  88.73% financial-crisis collapse and a 16.7-fold surge from April 2025 to June 2026. Record
  Q1 FY2027 revenue ($4.23 billion) and 57.3% GAAP gross margin reflect HAMR Mozaic adoption,
  before shares pulled back 44.0% from their June 2026 peak.
sources:
  - "Registry dataset yahoo-finance, series STX (daily bars, 2002-12-11 to 2026-12-21), and series WDC, MU, SNDK, NTAP, SMH, QQQ, SPY, NVDA, AMD, MSFT, AMZN, GOOGL and META"
  - "Registry dataset sec-xbrl, series 1137789.* (revenue, cogs, net_income, assets, equity, long_term_debt, cash, operating_cash_flow, capex, eps_diluted, dividends_per_share, current_assets, current_liabilities, depreciation)"
  - "Registry dataset sec-edgar, series 1137789 (8-K Item 2.02 earnings releases through 2026-10-27)"
  - "Registry dataset sec-insiders, series 1137789 (Form 4 daily sums, 2006-01-04 to 2026-12-22)"
  - https://www.sec.gov/edgar/browse/?CIK=0001137789
  - https://investors.seagate.com/
  - https://www.bis.gov/
  - "Hou, K., & Robinson, D. T. (2006). Industry concentration and average stock returns. Journal of Finance, 61(4), 1927-1956."
  - "Boudoukh, J., Michaely, R., Richardson, M., & Roberts, M. R. (2007). On the importance of measuring payout yield: Implications for empirical asset pricing. Journal of Finance, 62(2), 877-915."
  - "Novy-Marx, R. (2011). Operating leverage. Review of Finance, 15(1), 103-134."
  - "Belo, F., & Lin, X. (2012). The inventory growth spread. Review of Financial Studies, 25(1), 278-313."
  - "Moskowitz, T. J., & Grinblatt, M. (1999). Do industries explain momentum? Journal of Finance, 54(4), 1249-1290."
  - "Gatev, E., Goetzmann, W. N., & Rouwenhorst, K. G. (2006). Pairs trading: Performance of a relative-value arbitrage rule. Review of Financial Studies, 19(3), 797-827."
  - "Cohen, L., & Frazzini, A. (2008). Economic links and predictable returns. Journal of Finance, 63(4), 1977-2011."
  - "Moreira, A., & Muir, T. (2017). Volatility-managed portfolios. Journal of Finance, 72(4), 1611-1644."
---

## 1. What it is

`STX` is the ordinary share class of Seagate Technology Holdings plc, an Irish-domiciled public limited company with operational headquarters in Fremont, California. Seagate designs and manufactures hard disk drives (HDDs), nearline mass-capacity storage systems, and Heat-Assisted Magnetic Recording (HAMR) media under its Mozaic platform. Shares trade on the Nasdaq Global Select Market under `STX` (`registry/tickers/STX.yaml`).

**Business and industry structure.** Seagate and `WDC` operate as an effective global duopoly in high-capacity nearline cloud HDDs, with Toshiba as a smaller third supplier. Unlike fabless designers such as `AMD`, Seagate manufactures its own recording heads and magnetic media in vertically integrated Asian and U.S. factories. That structure creates high fixed-cost operating leverage during cloud storage booms and sharp margin compression during hyperscaler inventory digestion. Seagate reports on a 52-week or 53-week fiscal year ending near June 30 (SEC EDGAR CIK `1137789`, Form 10-K for FY2026).

**Results** (`sec-xbrl`, series `1137789.*`):

| Fiscal year | Revenue | COGS | Gross margin | Net income | Diluted EPS | Capex | Operating cash flow |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| FY2023 | $7.38 billion | $6.03 billion | 18.3% | -$0.53 billion | -$2.56 | $0.32 billion | $0.94 billion |
| FY2024 | $6.55 billion | $5.02 billion | 23.4% | $0.34 billion | $1.58 | $0.25 billion | $0.92 billion |
| FY2025 | $9.10 billion | $5.90 billion | 35.2% | $1.47 billion | $6.77 | $0.27 billion | $1.08 billion |
| FY2026 | $12.20 billion | $6.64 billion | 45.6% | $3.18 billion | $13.90 | $0.57 billion | $3.67 billion |

Between FY2023 and FY2026, revenue rose 65.2% while cost of goods sold rose only 10.0%. Gross margin expanded by 27.3 percentage points to 45.6%, and FY2026 free cash flow reached $3.11 billion (25.5% of revenue). On the balance sheet (`sec-xbrl`, through 2026-10-02), long-term debt fell from $3.50 billion on 2026-01-02 to $2.35 billion on 2026-10-02. Shareholders' equity recovered from $0.46 billion on 2026-01-02 to $3.45 billion on 2026-10-02, alongside $1.26 billion in cash.

**Trading, costs, and tax.** `STX` trades during standard U.S. Nasdaq hours (09:30 to 16:00 Eastern) with high institutional liquidity. `registry/tickers/STX.yaml` does not yet carry a custom SEC spread override, so the backtester applies its default equity transaction-cost model. Under `open_familyoffice/costs/tax.py`, U.S., U.K., and Australian regimes tax realized gains as short-term or long-term capital gains. Because Seagate is Irish-domiciled, investors should check Irish dividend withholding exemptions. The cash dividend was $2.94 per share in FY2026 and rose to $0.76 quarterly in Q1 FY2027.

## 2. Who runs it

**Chief Executive Officer and Chair: Dr. William D. ("Dave") Mosley.** Mosley holds a Ph.D. in solid-state physics from UC Davis and joined Seagate in 1995–1996 as an engineer. He rose through R&D, operations, and sales to become President and COO in June 2016. He succeeded Steve Luczo as CEO on October 1, 2017 (Seagate proxy and press releases, 2017–2026). On July 28, 2025, Seagate filed a Form 8-K naming Mosley as Board Chair after the 2025 Annual General Meeting (SEC EDGAR CIK `1137789`, 2025-07-28).

**Chief Financial Officer: Gianluca Romano.** Romano became Executive Vice President and CFO in January 2019, hired from outside. He previously served as Corporate Vice President of Business Finance and Accounting at `MU` (Micron Technology). Earlier he held senior finance roles at Numonyx and STMicroelectronics (Seagate Investor Relations and DEF 14A, September 2026).

**Lead Independent Director: Michael R. Cannon.** Cannon previously served as Seagate's Board Chair before transitioning to Lead Independent Director when Mosley assumed the Chair role (SEC EDGAR DEF 14A, September 2026).

**Regulatory history.** On April 19, 2023, the U.S. Bureau of Industry and Security (BIS) fined Seagate $300 million. Seagate shipped over 7.4 million HDDs worth over $1.1 billion to Huawei in violation of U.S. Foreign Direct Product rules. The order added a five-year suspended Denial Order and mandatory audits (BIS press release, 2023-04-19).

**Insider trades** (`sec-insiders`, series `1137789`, 716 rows from 2006-01-04 to 2026-12-22). Our copy aggregates Form 4 activity by filing day rather than by individual executive name. Across Q4 2026 (2026-10-01 to 2026-12-22), officers and directors reported zero open-market purchases and steady sales, mostly under Rule 10b5-1 plans. Largest Q4 selling days included $27.67 million on 2026-10-02, $19.95 million on 2026-11-03, $17.60 million on 2026-12-03, and $2.25 million on 2026-12-22. **Hindsight.** Executive tenure and past operational turnarounds describe history and never establish a trading edge.

## 3. The data

`registry/tickers/STX.yaml` registers `STX` with four datasets:

- `yahoo-finance` (`STX`): 6,045 daily OHLCV and dividend-adjusted bars from 2002-12-11 to 2026-12-21, with zero gaps above 7 days (longest 5 days, 2006-12-29 to 2007-01-03). Price history begins with Seagate's December 2002 re-IPO following its 2000 leveraged buyout, so the 1980s–1990s PC disk era is absent.
- `sec-edgar` (`1137789`): point-in-time Form 8-K Item 2.02 earnings release timestamps through 2026-10-27.
- `sec-xbrl` (`1137789.*`): 15 populated fundamental series (`revenue`, `cogs`, `net_income`, `assets`, `equity`, `long_term_debt`, `cash`, `operating_cash_flow`, `capex`, `eps_diluted`, `dividends_per_share`, `current_assets`, `current_liabilities`, `depreciation`, `taxes_payable`). Income and cash-flow lines are annual (18–21 rows from FY2009 to FY2026), while balance-sheet lines are quarterly (50–74 rows through 2026-10-02). `short_term_debt` and `short_term_investments` returned no bars.
- `sec-insiders` (`1137789`): 716 daily Form 4 aggregate rows from 2006-01-04 to 2026-12-22.

**Data faults and gaps.**

- **XBRL scale glitch:** `sec-xbrl/1137789.dividends_per_share` contains one corrupted duplicate row on 2024-06-28 (`2800000.0` beside `2.8`) caused by a unit-scale error in the SEC filing. Any rule reading `dividends_per_share` must filter or avoid raw scale outliers.
- **Annual vs. quarterly XBRL:** Because `revenue`, `cogs`, `operating_cash_flow`, and `capex` update annually in `sec-xbrl`, quarterly strategies react to margin inflections with up to a three-quarter lag.
- **Survivorship:** Seagate survived both the 2008 financial crisis and the 2011 Thailand floods. Rivals bought Maxtor, HGST, and Samsung's HDD unit. Single-name backtests carry survivorship bias.
- **Missing data (`wanted`):** Quarterly `sec-xbrl` income and cash-flow lines, direct `inventories`, and share-repurchase XBRL tags are absent. Nearline exabyte shipment telemetry is also missing, and `gdelt` news coverage begins only after `STX` registration.

## 4. How it behaves

From `scripts/ticker_profile.py STX` (`2002-12-11` to `2026-12-21`, 6,045 bars, 6,044 returns):

- **Return and risk:** Annualized return is 21.88% at 47.24% annualized volatility, yielding a Sharpe ratio over DTB3 of 0.62 ± 0.20.
- **Drawdown and surge:** The largest loss was 88.73% from 2007-11-02 to 2009-01-23 during the global financial crisis. Recovery took 1,110 trading days (about 4.4 years). More recently, adjusted shares surged 16.7-fold from $65.59 on 2025-04-08 to $1,092.38 on 2026-06-22 on AI nearline demand and HAMR Mozaic execution. Shares then pulled back 44.0% to $611.68 by 2026-12-21.
- **Distribution and tails:** Daily returns have near-zero skew (-0.05) and heavy fat tails, with kurtosis of 11.63 (normal = 3). Symmetric Hill tail exponents sit at 2.60 ± 0.15 (lower) and 2.56 ± 0.15 (upper).
- **Autocorrelation:** Raw daily return autocorrelation is close to zero (lag 1: 0.016, lag 5: -0.016, lag 21: 0.009, Bartlett SE 0.013). Absolute return autocorrelation is strong (lag 1: 0.173, lag 5: 0.126, lag 21: 0.127), showing persistent volatility clustering.
- **Calendar patterns:** Mondays (+0.232%, SE 0.082%) and Wednesdays (+0.246%, SE 0.090%) averaged the strongest daily returns, while Thursdays (-0.007%) were flat. By month, December (+0.218%), February (+0.216%), and January (+0.210%) led, while October (-0.088%) was weakest.
- **Macro regimes (`VIXCLS`, `T10Y2Y`):** `STX` posted positive mean daily returns in calm Condition 1 (+0.135%, 43.3% of days) and Condition 2 (+0.109%, 45.3%). Steep-curve high-VIX Condition 4 averaged +0.280% (9.8%). In inverted-curve high-VIX Condition 3 (1.5% of days, n=93), mean daily return dropped sharply to -0.796% (SE 0.364%).
- **Benchmarks and peers:** Against `SPY`, `STX` has daily correlation 0.477 and Newey-West beta 1.21 ± 0.06 (`AGG` -0.038, `GLD` 0.085, `BTC-USD` 0.115). Across registered hardware peers (`yahoo-finance`), `STX` shares a tight duopoly link with `WDC` (0.700 full-sample correlation across 6,044 days, 0.896 in 2025–2026). Recent 2025–2026 correlations are also high with `SNDK` (0.703), `MU` (0.691), `SMH` (0.677), and `QQQ` (0.602). Correlations are low with hyperscaler customers `MSFT` (0.137), `META` (0.257), `AMZN` (0.272), and `GOOGL` (0.300).
- **Dependency graph:** `scripts/ticker_profile.py STX` reports no usable edge in the latest build.

## 5. What drives it

- **Nearline duopoly structure and pricing power:** Hou and Robinson (2006) (`../literature/industry-concentration-returns.md`) link industry concentration and barriers to entry to stock returns. In nearline HDDs, Seagate and `WDC` face steep areal-density barriers that restrict new entrants and support build-to-order pricing during tight supply.
- **Fixed-cost operating leverage:** Novy-Marx (2011) (`../literature/operating-leverage-returns.md`) and Novy-Marx (2013) (`../literature/gross-profitability-premium.md`) show that operating leverage and gross profitability drive cross-sectional returns. Seagate's vertically integrated head and media fabs convert HAMR areal-density gains into rapid gross-margin expansion (from 18.3% in FY2023 to 57.3% in Q1 FY2027).
- **Capital return and balance-sheet leverage:** Boudoukh, Michaely, Richardson, and Roberts (2007) (`../literature/payout-yield-asset-pricing.md`) demonstrate that total and net payout yields matter more than dividends alone. Seagate pairs a cash dividend with buybacks and active debt reduction ($1.2 billion retired in Q1 FY2027).
- **Inventory and working-capital cycles:** Belo and Lin (2012) (`../literature/inventory-growth-spread.md`) and Thomas and Zhang (2002) (`../literature/inventory-changes-future-returns.md`) document that high inventory growth predicts lower future returns in manufacturing firms.
- **Industry momentum, pairs, and volatility management:** Moskowitz and Grinblatt (1999) (`../literature/industry-momentum.md`) and Gatev, Goetzmann, and Rouwenhorst (2006) (`../literature/pairs-trading.md`) motivate sector timing and `STX`/`WDC` spreads. Cohen and Frazzini (2008) (`../literature/customer-momentum.md`) and Moreira and Muir (2017) (`../literature/volatility-managed-portfolios.md`) motivate customer diffusion and volatility targeting.

## 6. What the project knows

We registered `STX` and `WDC` alongside ten pre-registered strategies tested through `2026-12-21`. Buy-and-hold `STX` compounded at +22.56%/yr (Sharpe +0.622, max drawdown -88.9%) over 2003–2026 and +36.24%/yr (Sharpe +0.860) over 2011–2026. None of the ten rules beat buy-and-hold on StepM, but seven passed DSR as candidates with large drawdown reductions:

- `stx-gross-profitability-cycle` (`candidate`, DSR 0.989): +19.22%/yr, Sharpe +0.586, max drawdown -62.2% vs. -70.4%.
- `stx-smh-industry-momentum` (`candidate`, DSR 0.997): +11.40%/yr, Sharpe +0.565, max drawdown -40.2% vs. -88.9%.
- `stx-payout-deleveraging-yield` (`candidate`, DSR 0.981): +15.82%/yr, Sharpe +0.531, max drawdown -70.4%.
- `stx-vix-trend-vol-target` (`candidate`, DSR 0.992): +10.52%/yr, Sharpe +0.495, max drawdown -37.2% vs. -88.9%.
- `stx-storage-inventory-discipline` (`candidate`, DSR 0.963): +11.85%/yr, Sharpe +0.457, max drawdown -71.1%.
- `stx-storage-leaders-rotation` (`candidate`, DSR 0.998): +12.28%/yr, Sharpe +0.421, max drawdown -59.2% vs. -81.8% (1/N across `STX`, `WDC`, `MU`, `AMD`, `NVDA`).
- `stx-wdc-duopoly-spread` (`candidate`, DSR 0.973): +6.60%/yr, Sharpe +0.395, max drawdown -31.4% vs. -88.9%.
- `stx-operating-leverage-cashflow` (`rejected`, DSR 0.944): +10.40%/yr, Sharpe +0.408, max drawdown -59.5%.
- `stx-wdc-cointegration-reversion` (`rejected`, DSR 0.700): +2.26%/yr, Sharpe +0.108, max drawdown -49.6%.
- `stx-hyperscaler-capex-diffusion` (`rejected`, DSR 0.344): -1.27%/yr, Sharpe -0.082, max drawdown -80.1%.

No prior explore draws targeted `STX`, and no portfolio currently holds `STX`.

## 7. This quarter

### The quarter's news

From `2026-10-01` to `2026-12-21` (57 trading sessions), Seagate's primary corporate catalyst was its Q1 FY2027 earnings release.

- **2026-10-27 (after market close, session `2026-10-28`):** Seagate filed Form 8-K Item 2.02 for Q1 FY2027 (SEC EDGAR CIK `1137789` and Seagate press release, 2026-10-27). Revenue reached $4.23 billion (+61% YoY), GAAP gross margin hit 57.3%, non-GAAP EPS reached $7.68, and free cash flow hit $1.5 billion. Management retired $1.2 billion in debt, raised the quarterly dividend to $0.76 per share, and guided Q2 FY2027 revenue to $4.8 billion ± $100 million. Management also reported Mozaic 4+ HAMR volume qualifications at hyperscalers. From `scripts/ticker_news.py STX --event 2026-10-28`, `STX` returned **+4.51%** on `2026-10-28` (**+4.17%** relative to `SPY`).
- **GDELT news coverage:** `scripts/ticker_news.py STX` reports that `gdelt` has no mention series for `STX` yet, because `STX` was newly registered with aliases `seagate`, `seagate technology`, and `mozaic`. Sentiment tracking will begin once the hourly tick accumulates coverage.

### Ahead

From `2026-12-21` through `2027-03-31`:

- **Q2 FY2027 earnings (late January 2027):** Seagate typically reports fiscal Q2 results in late January (`2026-01-27` in the prior year per `sec-edgar/1137789`). The key test is whether revenue hits the $4.8 billion guidance and whether Mozaic 4+ HAMR yields sustain upper-50% gross margins.
- **Balance sheet and dividend:** Investors will watch further debt retirement and cash return pace following the Q1 FY2027 $1.2 billion paydown and dividend increase.
- **Export-control compliance:** Seagate remains inside the five-year suspended Denial Order and audit period from its April 2023 BIS settlement, which runs through April 2028.

## 8. Ideas

- **Quarterly XBRL gross-profitability refinement:** Replace annual `sec-xbrl` revenue and COGS with quarterly 10-Q filings to catch HDD margin inflections earlier. Source: Novy-Marx (2011, 2013) (`../literature/operating-leverage-returns.md`). Refuted if quarterly filings fail to beat `stx-gross-profitability-cycle` on net Sharpe or DSR (`data_through: 2026-12-21`).
- **Direct inventory-to-sales spread:** Extract quarterly `inventories` from `sec-xbrl` instead of using `current_assets / assets`. Source: Belo and Lin (2012) (`../literature/inventory-growth-spread.md`). Refuted if direct inventory growth fails DSR or trails `stx-storage-inventory-discipline` (`data_through: 2026-12-21`).
- **Dollar-neutral STX/WDC duopoly momentum pair:** Go long the trailing 63-day winner and short the laggard between `STX` and `WDC` (0.896 recent correlation). Source: Hou and Robinson (2006) (`../literature/industry-concentration-returns.md`). Refuted if borrow costs and spread reversals erase net excess return (`data_through: 2026-12-21`).
- **Condition-3 macro drawdown hedge:** Step out of `STX` when `VIXCLS` stays high and `T10Y2Y` stays inverted (Condition 3, -0.796% mean daily return). Source: Moreira and Muir (2017) (`../literature/volatility-managed-portfolios.md`). Refuted if out-of-sample Condition 3 episodes fail to improve Sharpe over `stx-vix-trend-vol-target` (`data_through: 2026-12-21`).
- **Net payout yield with share-repurchase XBRL data:** Combine dividends, share repurchases, and net debt paydown once `sec-xbrl` adds buyback tags. Source: Boudoukh et al. (2007) (`../literature/payout-yield-asset-pricing.md`). Refuted if total payout yield fails to beat `stx-payout-deleveraging-yield` (`data_through: 2026-12-21`).
