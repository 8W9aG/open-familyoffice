---
ticker: META
written: 2026-12-30T01:40:00Z
quarter: 2026Q4
data_through: 2026-12-29
driver: ""
summary: >-
  Meta Platforms (`META`) is a founder-controlled digital-advertising and AI-infrastructure
  mega-cap listed on NASDAQ. Our daily store covers 2012-05-18 through 2026-12-29 and shows
  22.36% annual return at 39.94% volatility, a 76.74% peak-to-trough loss in 2021-2022, and
  low daily correlation with bonds and gold. Existing cross-sectional S&P 100 strategies
  include META with mixed verdicts, while standalone META strategies remain untested before
  this cycle.
sources:
  - https://investor.atmeta.com/
  - https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001326801
  - https://www.sec.gov/data-research/sec-markets-data/spreads-depth-individual-security
  - https://doi.org/10.1093/rfs/hhp024
  - https://doi.org/10.1017/S0022109009090139
  - https://doi.org/10.1287/mnsc.1100.1246
---

# Meta Platforms (`META`)

## 1. What it is

Meta Platforms, Inc. (`META`, SEC CIK `0001326801`) operates social-networking and messaging applications (Facebook, Instagram, WhatsApp, Messenger, and Threads) plus Reality Labs hardware and AI infrastructure. Advertising across its Family of Apps supplies almost all revenue. In October 2026, shareholders approved a non-voting Class C stock alongside Class A (one vote) and Class B (ten votes) stock. A one-for-one Class C stock dividend takes effect on 2027-01-19.

`META` Class A common stock trades on NASDAQ in USD during regular U.S. equity hours (09:30 to 16:00 Eastern Time). Liquidity is deep: over the 252 trading sessions ending 2026-12-29, median daily volume reached 15,289,950 shares, or \$9.57 billion in daily dollar volume. `registry/tickers/META.yaml` models the bid-ask half-spread at 3.33 bps from SEC market-structure data (checked 2026-12-08).

Tax treatment follows standard U.S. operating-company rules in `open_familyoffice/costs/tax.py`. Meta pays a regular quarterly cash dividend (\$0.525 per share declared 2026-12-03). For UK residents, U.S. dividends face 15% U.S. withholding under the UK-U.S. treaty (after W-8BEN), while realized capital gains face UK capital gains tax rather than offshore-fund income rates. For U.S. taxable investors, qualified dividends and long-term gains receive preferential federal rates, and short-term gains face ordinary income rates.

## 2. Who runs it

Meta Platforms operates under founder control. Three officers shape capital allocation and public reporting in the 2026 DEF 14A proxy statement (filed 2026-04-16) and Form 8-K filings:

- **Mark Zuckerberg (Founder, Chairman, and Chief Executive Officer).** Zuckerberg founded Facebook in February 2004 and holds roughly 60% of voting power through super-voting Class B shares. He led the 2012 IPO, the Instagram and WhatsApp acquisitions, the 2022 Reality Labs investment surge, and the 2023 efficiency reset. He now directs the 2025-2026 AI infrastructure expansion. His FY2025 reported pay in the 2026 DEF 14A was \$25,125,904 (\$1 salary plus \$25.13 million in security and aircraft costs). Meta excluded him from the 2026 executive performance-option grant. On 2026-10-20, he signed a Founder Alignment Agreement restricting 80% of his Class C shares. Those shares release at 2.5% per quarter while he remains full-time CEO.
- **Susan Li (Chief Financial Officer).** Meta promoted Li from Vice President of Finance to CFO in November 2022, succeeding David Wehner. She joined Facebook in 2008 as a finance analyst after working at Morgan Stanley (2005-2008). She helped lead the 2012 IPO. As CFO, she oversees expense discipline, shareholder distributions, and Meta's \$135 billion to \$145 billion FY2026 AI capital expenditure plan.
- **Javier Olivan (Chief Operating Officer).** Meta promoted Olivan from Chief Growth Officer to COO in August 2022, succeeding Sheryl Sandberg. He joined Facebook in October 2007 as Head of International Growth after engineering and product-management roles at Siemens, NTT Data, and Siemens Mobile. He manages global operations, business messaging, advertising infrastructure, and core product execution.

Our `sec-insiders` dataset (`1326801`, 2012-05-17 through 2026-12-23) records aggregated daily Form 4 totals without individual officer names. Across 1,338 filing days since the IPO, insiders bought 47,846 shares (\$1.01 million) and sold 490,939,201 shares (\$42.15 billion). Across 66 filing days in 2026, insiders recorded zero open-market purchases and sold 417,115 shares (\$271.40 million). Of 149 filings in 2026, 71 carry Rule 10b5-1 planned-sale flags.

**Hindsight.** A leadership biography written at `data_through` knows which past bets paid off and which drew down the stock. Executive tenure describes governance structure and never proves a future return edge.

## 3. The data

`registry/tickers/META.yaml` registers eight datasets: `yahoo-finance` (`META`), `sec-edgar` (`1326801`), `sec-xbrl` (`1326801`), `index-history` (`META`), `sec-insiders` (`1326801`), `alpha-vantage-earnings` (`META`), `sec-13f-filers` (`30303M102`), and `sec-13f-filer-sizes` (`30303M102`), plus `wikipedia` (`Meta_Platforms`) and `gdelt` aliases (`facebook`, `meta`).

- **Price series quality.** The `yahoo-finance` daily series spans 2012-05-18 through 2026-12-29 (3,674 bars, 3,673 returns) with zero gaps longer than seven days. The longest gap is five calendar days (2012-10-26 to 2012-10-31, Hurricane Sandy closure). Adjusted closes incorporate cash dividends starting in 2024.
- **Name-collision noise in `gdelt`.** The alias `"meta"` matches generic English words and non-company articles in global news feeds, inflating raw article counts relative to company-specific news.
- **Missing fields.** Our copy lacks segment-level Family of Apps versus Reality Labs revenue splits, ad-impression versus price-per-ad breakdowns, options-implied earnings volatility, and per-officer Form 4 names. Adding point-in-time segment XBRL tags and implied-volatility term structure would improve event-risk modeling.

**Survivorship:** `META` is a surviving mega-cap winner from the 2012 IPO cohort. Single-name backtests on `META` condition on a firm that reached multi-trillion-dollar scale rather than failing or delisting.

## 4. How it behaves

From 2012-05-18 to 2026-12-29 (3,674 daily bars, closing at \$722.07), `META` compounded at 22.36% per year with 39.94% annualized volatility. That produced a Sharpe ratio of 0.66 ± 0.26 over `DTB3`.

The largest drawdown reached 76.74% from 2021-09-07 to 2022-11-03, and the stock needed 442 trading days to recover its prior peak. That collapse combined Apple's App Tracking Transparency shock, Federal Reserve rate hikes, and surging Reality Labs losses. The 2023-2024 recovery followed sharp headcount cuts and accelerating ad revenue.

Daily returns show positive skew (0.42) and extreme kurtosis (21.69, versus 3 for a normal distribution). Hill tail exponents show a fatter upper tail (2.52 ± 0.19) than lower tail (2.90 ± 0.21), reflecting huge post-earnings gaps in both directions. The five largest single-day gains occurred on 2013-07-25 (+29.61%), 2023-02-02 (+23.28%), 2024-02-02 (+20.32%), 2012-10-24 (+19.13%), and 2022-04-28 (+17.59%). The five largest drops occurred on 2022-02-03 (-26.39%), 2022-10-27 (-24.56%), 2018-07-26 (-18.96%), 2020-03-16 (-14.25%), and 2012-07-27 (-11.69%).

Raw daily return autocorrelation is weak across lags 1 (-0.025), 5 (0.015), and 21 (0.008) against a Bartlett standard error of 0.017. Absolute-return autocorrelation is strong at lags 1 (0.106), 5 (0.108), and 21 (0.078), showing persistent volatility clustering. Across calendar periods, Wednesday (+0.303% ± 0.087%) and January (+0.442% ± 0.150%) show the highest raw means, while October (-0.140% ± 0.153%) is the weakest month.

Under the four `VIXCLS` and `T10Y2Y` market conditions, `META` earned positive means in calm conditions 1 (+0.139% ± 0.059%, 45.6% of days) and 2 (+0.122% ± 0.056%, 51.8% of days). Daily standard deviation stayed near 2.42% to 2.46% in both calm regimes. In stress conditions 3 (-0.521% ± 0.829%, 0.9% of days) and 4 (-0.575% ± 0.573%, 1.7% of days), daily volatility jumped to 4.834% and 4.511%.

Daily correlation with `SPY` is 0.532 (Newey-West beta 1.27 ± 0.05), leaving substantial idiosyncratic variance. Correlations with `AGG` (0.051, beta 0.42 ± 0.18), `GLD` (0.043, beta 0.10 ± 0.05), and `BTC-USD` (0.160, beta 0.10 ± 0.02) are near zero. The latest dependency-graph build records no usable edge for `META`.

## 5. What drives it

Four economic mechanisms govern `META` returns:

- **Two-sided advertising network effects.** [Platform Competition in Two-Sided Markets](../literature/platform-competition-two-sided-markets.md) (Rochet & Tirole, 2003) explains Meta's model. Meta subsidizes free consumer social feeds to aggregate billions of users and extracts high-margin surplus from advertisers in real-time auctions.
- **Privacy and regulatory shocks.** [Privacy Regulation and Online Advertising](../literature/privacy-regulation-online-advertising.md) (Goldfarb & Tucker, 2011) shows that tracking restrictions cut online banner ad effectiveness by roughly 65% on general-interest sites. This channel explains Meta's 2021-2022 Apple ATT revenue shock, European privacy fines, and U.S. teen-safety litigation. It also motivates Meta's shift toward rich video formats (Reels) and first-party AI ad targeting.
- **Dual-class founder governance.** [Extreme Governance](../literature/extreme-governance-dual-class.md) (Gompers, Ishii & Metrick, 2010) documents an entrenchment discount when insider voting control exceeds cash-flow rights. [Founder-CEOs, Investment Decisions, and Stock Market Performance](../literature/founder-ceos-investment-performance.md) (Fahlenbrach, 2009) shows that founder-CEOs spend more on R&D and capex and execute more focused acquisitions.
- **Capital-expenditure cycles and earnings surprises.** [Capital Investments and Stock Returns](../literature/capital-investments-stock-returns.md) (Titman, Wei & Xie, 2004) documents lower returns after capex surges. [Asset Growth and the Cross-Section of Stock Returns](../literature/asset-growth-cross-section-returns.md) (Cooper, Gulen & Schill, 2008) extends that result to total assets. [Post-Earnings-Announcement Drift](../literature/post-earnings-drift.md) explains persistent drift after earnings shocks.

## 6. What the project knows

Five existing strategies reference `META` inside broader universes, and no standalone `META` strategy existed prior to this research cycle:

| Strategy | Role of `META` | Verdict |
| --- | --- | --- |
| `accruals-sp100` | S&P 100 cross-sectional universe | `candidate` |
| `financial-comps-sp100` | S&P 100 cross-sectional universe | `candidate` |
| `quality-profit-safety-sp100` | S&P 100 cross-sectional universe | `candidate` |
| `amd-hyperscaler-capex-diffusion` | Hyperscaler capex signal basket | `rejected` |
| `narrative-dcf-sp100` | S&P 100 cross-sectional universe | `rejected` |

No previous draw in `registry/draws/` specifically targeted `META` as a standalone ticker.

## 7. This quarter

### The quarter's news

Three material corporate developments shaped `META` between 2026-10-01 and `data_through` (2026-12-29):

- **Q3 2026 earnings, teen-safety legal charge, and Class C stock dividend (2026-10-21, after close, session 2026-10-22).** Meta reported Q3 2026 revenue of \$64.60 billion (+26% year-over-year, ad impressions +10%, price per ad +14%). GAAP operating income was \$12.98 billion after a \$9.89 billion pre-tax teen-safety settlement charge (\$22.88 billion excluding the charge). Free cash flow turned negative (-\$2.1 billion) as FY2026 capital expenditure guidance reached \$135 billion to \$145 billion. Meta also announced shareholder approval (2026-10-20) of non-voting Class C stock, a one-for-one Class C dividend, and Mark Zuckerberg's Founder Alignment Agreement. On 2026-10-22, `META` fell 6.98% (-5.80% less `SPY`).
- **Quarterly cash dividend declaration (2026-12-03, session 2026-12-03 and 2026-12-04).** Meta's board declared a \$0.525 per share cash dividend on 2026-12-03 (record date 2026-12-14, paid 2026-12-22). `META` fell 2.91% (-2.95% less `SPY`) on 2026-12-03 and fell 0.29% (+1.21% less `SPY`) on 2026-12-04.

In `gdelt` (74 days covered in 2026Q4 through 2026-12-13), `META` logged 122,802 mentions, or 178.2 mentions per 10,000 articles of `_all`. That share fell below 2026Q3 (211.9) and well below 2023Q1-2023Q3 (283.5 to 313.3). Emotion intensity was calmer than in 2026Q3. Anger fell to 6.64 words per 1,000 (from 7.57), and sadness fell to 9.19 (from 9.42). Fear rose to 3.48 (from 3.29), and joy rose to 0.96 (from 0.89). The five busiest days of 2026Q4 were 2026-11-03 (2,576, U.S. election day), 2026-10-22 (2,534, post-earnings), 2026-12-08 (2,438), 2026-10-15 (2,427), and 2026-10-21 (2,356, Q3 earnings). Because the alias `"meta"` matches generic English usage, raw volume reflects background noise alongside company news.

### Ahead

- **Class C charter effective date and stock dividend (2027-01-19).** Meta's one-for-one Class C non-voting stock dividend takes effect on 2027-01-19, mechanically splitting the Class A share price roughly in half without changing voting control. Index providers and options exchanges will adjust deliverables and weights accordingly.
- **Q4 2026 earnings and FY2027 capital-expenditure guidance (late January or early February 2027).** Meta guided Q4 2026 revenue to \$73 billion to \$76 billion. The upcoming release will set FY2027 AI infrastructure capex expectations and test whether ad-revenue growth offsets rising depreciation.

## 8. Ideas

- **Volatility-managed trend on `META`.** Motivated by absolute-return autocorrelation (0.106 lag 1, 0.108 lag 5), stress regimes in section 4, and Moreira and Muir (2017). Test: inverse-volatility scaling of `META` gated by a long trend filter. Refuted if net Sharpe fails to beat buy-and-hold or fails DSR (`data_through: 2026-12-29`).
- **Low-correlation `META` plus gold (`GLD`) inverse-volatility barbell.** Motivated by near-zero `META`-`GLD` daily correlation (0.043 in section 4) and `META`'s 76.74% single-name drawdown risk. Test: monthly inverse-volatility allocation across `META` and `GLD` with trend gating. Refuted if Sharpe fails to beat 1/N or market beta stays high (`data_through: 2026-12-29`).
- **Low-correlation `META` plus intermediate Treasuries (`VGIT`) risk-parity pair.** Motivated by `META`'s 0.051 daily correlation with `AGG` in section 4 and negative returns in high-VIX conditions 3 and 4. Test: volatility-scaled allocation combining `META` with intermediate Treasuries. Refuted if net Sharpe and max drawdown fail to beat 1/N (`data_through: 2026-12-29`).
- **Cross-asset `META`, gold (`GLD`), and Bitcoin (`BTC-USD`) volatility-managed triad.** Motivated by low pairwise correlations between `META`, `GLD` (0.043), and `BTC-USD` (0.160) in section 4. Test: inverse-volatility risk parity across the three uncorrelated engines. Refuted if net Sharpe fails to beat 1/N or fails DSR (`data_through: 2026-12-29`).
- **Market-neutral `META` versus `QQQ` idiosyncratic spread.** Motivated by `META`'s modest 0.532 correlation with `SPY` and strong idiosyncratic earnings and capex cycles in section 4. Test: monthly long-short momentum spread between `META` and `QQQ`. Refuted if net Sharpe after short borrow costs fails DSR (`data_through: 2026-12-29`).
- **VIX-regime crisis gate on `META`.** Motivated by section 4 showing negative `META` returns (-0.521% and -0.575% daily) and double volatility in high-`VIXCLS` conditions 3 and 4. Test: hold volatility-targeted `META` only when `VIXCLS` stays below a stress threshold. Refuted if net Sharpe fails to improve on buy-and-hold (`data_through: 2026-12-29`).
- **Earnings-gap and post-earnings drift filter.** Motivated by [Post-Earnings-Announcement Drift](../literature/post-earnings-drift.md) and `META`'s extreme kurtosis (21.69) driven by earnings reactions in section 4. Test: medium-horizon momentum continuation after positive earnings surprises. Refuted if net return trails buy-and-hold after costs (`data_through: 2026-12-29`).
- **Digital-ad duopoly relative momentum (`META` versus `GOOGL`).** Motivated by [Platform Competition in Two-Sided Markets](../literature/platform-competition-two-sided-markets.md) and [Privacy Regulation and Online Advertising](../literature/privacy-regulation-online-advertising.md). Privacy shocks and AI ad shifts rotate leadership between Meta and Alphabet. Test: monthly top-1 momentum rotation with an absolute-trend cash filter. Refuted if net Sharpe fails to beat 1/N (`data_through: 2026-12-29`).
- **Defensive-equity triad (`META`, `VHT`, and `GLD`).** Motivated by combining `META`'s founder-led growth with defensive healthcare equity and gold for high Sharpe and lower tech beta. Test: trend-filtered inverse-volatility allocation across `META`, `VHT`, and `GLD`. Refuted if net Sharpe fails to beat 1/N (`data_through: 2026-12-29`).
- **Short-term mean-reversion falsification test.** Motivated by weak lag-1 raw autocorrelation (-0.025, SE 0.017) in section 4. Test: weekly oversold bounce rule on `META`. Refuted if negative earnings-shock continuation causes the rule to fail DSR (`data_through: 2026-12-29`).
