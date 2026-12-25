---
ticker: AAPL
written: 2026-12-25T10:40:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  The common stock of Apple Inc., a US hardware and services company listed on NASDAQ.
  Our store holds 11,602 daily bars from 1980-12-12 through 2026-12-24, with no gap
  longer than 7 days, and SEC filings show falling share counts from steady buybacks.
  The registry includes Apple because it is large today, so its long climb carries
  hindsight and describes the past rather than proving a future edge.
sources:
  - https://www.sec.gov/data-research/sec-markets-data/spreads-depth-individual-security
  - https://www.interactivebrokers.com/en/pricing/commissions-stocks.php
  - https://ir.nasdaq.com/news-releases/news-release-details/anthropic-pbc-join-nasdaq-100-indexr-inclusion-coincide-annual
  - https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000320193&type=DEF+14A
  - https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000320193&type=8-K
  - https://www.apple.com/newsroom/
  - https://investor.apple.com/sec-filings/default.aspx
---

## 1. What it is

`AAPL` is the common stock of Apple Inc., a US consumer technology company that sells hardware and digital services. It trades on NASDAQ (`registry/tickers/AAPL.yaml`). Company totals below come from `sec-xbrl`, and fiscal 2026 segment totals come from Apple's Q4 FY2026 release on 2026-11-02 (`https://www.apple.com/newsroom/`).

**Size.** Apple had 14.53 billion shares outstanding on 2026-10-23 (`sec-xbrl`). At the close of $345.67 on 2026-12-24, that share count values the company at about $5.02 trillion.

**Business.** The fiscal year ends on the last Saturday of September. Full-year fiscal 2026 revenue reached $478.8 billion, up 15.1% from fiscal 2025, with Services reaching $123.3 billion.

| Fiscal year to | Revenue | Operating income | Net income | Diluted EPS |
| --- | ---: | ---: | ---: | ---: |
| 2024-09-28 | $391.0 billion | $123.2 billion | $93.7 billion | $6.08 |
| 2025-09-27 | $416.2 billion | $133.1 billion | $112.0 billion | $7.46 |
| 2026-09-26 | $478.8 billion | $158.1 billion | $132.2 billion | $8.98 |

In fiscal 2026, operating cash flow was $145.1 billion, while capital spending was $9.0 billion, or about 6% of operating cash flow. On 2026-09-26, the balance sheet held $36.3 billion in cash, $20.4 billion in short-term investments, and $68.2 billion in long-term debt. Shareholders' equity was $112.1 billion against total assets of $404.5 billion.

**Venue, hours and costs.** Regular NASDAQ trading runs from 09:30 to 16:00 Eastern Time. The median day of the last 252 bars traded 41.9 million shares, or roughly $12.8 billion. Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), orders pay $0.005 per share with a $1.00 minimum. At $345.67 per share, $0.005 is about 0.14 basis points. The registry records a quoted spread of 2.37 basis points from SEC market-structure data (`registry/tickers/AAPL.yaml`, checked 2026-12-08). The default borrow fee is 0.20% per year.

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow each regime's standard equity rules:

- **US (2026):** first in, first out, with the wash-sale rule. Holdings above 12 months pay long-term capital gains rates.
- **UK (2026/27):** same-day, 30-day, then Section 104 pooling, with a GBP 3,000 annual exemption.
- **Australia (2026-27):** first in, first out, with a 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are taxable income.
- **UAE (2026):** no personal tax on capital gains.
- **Dividends:** the model withholds US tax at 0% (US), 15% (UK, Australia, New Zealand), or 30% (UAE). The annual dividend was $1.06 per share in fiscal 2026, or roughly 0.3% of the share price.

## 2. Who runs it

Apple completed a planned chief executive transition on 2026-09-01, announced in April 2026 via Apple Newsroom and Form 8-K (`https://www.apple.com/newsroom/`, `https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000320193&type=8-K`). Governance details below also draw on Apple's January 8, 2026 Definitive Proxy Statement (DEF 14A).

- **John Ternus, Chief Executive Officer.** Ternus became CEO and joined the board on 2026-09-01 after an internal promotion from Senior Vice President of Hardware Engineering. He joined Apple in 2001 and led hardware engineering across Mac, iPad, AirPods, and iPhone, including the transition to Apple Silicon. Public filings record no prior enforcement actions, restatements, or outside CEO tenures.
- **Tim Cook, Executive Chairman.** Cook moved from CEO to Executive Chairman on 2026-09-01 after 15 years as CEO (since August 2011). He joined Apple in 1998 from Compaq and IBM and previously served as Chief Operating Officer. Under his tenure as CEO, Apple expanded Services and scaled capital returns past $100 billion per year. His fiscal 2025 total compensation was $74.3 million (DEF 14A, 2026-01-08).
- **Kevan Parekh, Senior Vice President and Chief Financial Officer.** Parekh took office on 2025-01-01, promoted internally from Vice President of Financial Planning and Analysis to succeed Luca Maestri (Form 8-K, 2024). He joined Apple in June 2013 after finance leadership roles at Thomson Reuters and General Motors. Public filings record no restatements or enforcement actions tied to his tenure.
- **Arthur D. Levinson, Lead Independent Director.** Levinson shifted from non-executive Board Chair (a role he held since 2011) to Lead Independent Director on 2026-09-01. He previously served as CEO of Genentech until its 2009 acquisition by Roche and serves as CEO of Calico.
- **Form 4 insider trades (`sec-insiders`).** Our local `sec-insiders` series aggregates daily company-wide Form 4 totals and drops per-officer histories. Across all Apple insiders since 2006, open-market purchases occurred on only six days (last on 2015-07-28, totaling $3.9 million), while sales totaled $4.49 billion. SEC Form 4 filings through December 2026 show ongoing executive sales under pre-arranged Rule 10b5-1 trading plans.

**Hindsight.** A leadership record written in December 2026 knows how Cook's 15-year tenure and Apple Silicon ended. Management history is descriptive context, never a standalone trading edge.

## 3. The data

The primary price source is `yahoo-finance`, symbol `AAPL`, holding 11,602 daily bars from 1980-12-12 through 2026-12-24. Eight additional datasets cover the company in `registry/tickers/AAPL.yaml`.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars, adjusted for splits and dividends | No bid-ask quotes, no delisted peers |
| `alpha-vantage` | Dividends as paid, with pay-date lag | Starts on 2012-08-09, has one $0.00 false row |
| `sec-edgar` | Filing events such as 8-K Item 2.02 | Recent filings only (2026-11-02 Item 2.02) |
| `sec-xbrl` | As-filed fundamentals with restatements | Starts in fiscal 2007, company totals only |
| `index-history` | S&P 100 membership dates | Starts on 2008-12-02 |
| `sec-insiders` | Daily sums of Form 4 insider trades | Aggregates away individual officer histories |
| `alpha-vantage-earnings` | Quarterly reported and estimated EPS | Starts well after 1980 |
| `sec-13f-filers` / `sec-13f-filer-sizes` | Quarterly 13F institutional ownership counts and sizes | 45-day reporting lag, long-only equity positions |

- **Gaps:** No gap exceeds 7 days. The longest gap runs from 2001-09-10 to 2001-09-17 during the US exchange closure after 11 September.
- **Splits:** Yahoo closes adjust backward for every split, putting the first close at $0.128. `actions.suspect_splits` flags no missed split. `alpha-vantage` reflects the 7-for-1 split in 2014 and the 4-for-1 split in 2020.
- **Dividends:** Adjusted close changes on 93 dividend days (35 from 1987-05-11 to 1995-11-21, and 58 from 2012-08-09 onward). Apple paid no dividend from 1996 through mid-2012. `open_familyoffice/data/markets/actions.py` adds dividends back.
- **A false dividend:** `alpha-vantage` contains a $0.00 dividend row on 2022-12-23 that adds nothing to returns and must be skipped by dividend-counting rules.
- **Timing:** The Q4 FY2026 Item 2.02 filing arrived at 21:30 UTC on 2026-11-02, after the close, so the 2026-11-03 session absorbed the reaction. Quarterly `sec-xbrl` EPS typically lands about one month after quarter end.
- **Survivorship:** `AAPL` sits in the registry because it became a $5 trillion leader. Selecting Apple in 2026 creates severe survivorship hindsight over its 1980–2026 record.

**What our copy cannot show, and better sources:**

- **Segment and geographic revenue** (10-K and 10-Q tables, free, high): `sec-xbrl` stores company totals only, hiding iPhone versus Services mix shifts.
- **Historical 8-K release timestamps before 2026** (SEC EDGAR index, free, medium): needed for multi-decade earnings-announcement event studies.
- **Historical bid-ask quotes and options implied volatility** (paid, medium): the registry uses one 2.37 bps spread across the whole sample. It also lacks options surface data.

## 4. How it behaves

These figures come from `scripts/ticker_profile.py AAPL` through 2026-12-24. They describe the past and test no hypothesis.

- **Return and risk:** `AAPL` compounded at 19.42% per year with 43.57% annualized volatility. Its Sharpe ratio over three-month Treasury bills (`DTB3`) was 0.54 ± 0.15.
- **Largest loss:** The stock fell 81.80% from 2000-03-22 to 2003-04-17 and needed 650 trading days to recover from that trough.
- **Shape:** Daily returns show negative skew (−0.36) and heavy kurtosis (21.79 against 3 for a normal distribution). Hill tail exponents are 2.86 ± 0.12 for losses and 2.88 ± 0.12 for gains, indicating heavy symmetric tails.
- **Autocorrelation:** Raw daily returns show near-zero autocorrelation at lags 1, 5, and 21 (0.017, 0.001, and −0.019, Bartlett standard error 0.009). Absolute returns cluster strongly at the same lags (0.213, 0.162, and 0.106).
- **Calendar:** Wednesday has the highest daily mean (+0.226% ± 0.057%) and Friday the lowest (−0.053% ± 0.059%). October (+0.280% ± 0.103%) and August (+0.246% ± 0.081%) post the highest monthly means, while September (−0.191% ± 0.105%) and June (−0.100% ± 0.075%) post the lowest. Across 17 calendar bins, extremes of this size can arise by chance.
- **Market conditions:** `open_familyoffice/evaluation/conditions.py` classifies regimes using the VIX and the 10-year minus 2-year Treasury spread. Daily means were +0.183% in condition 1 (std 2.34%) and +0.179% in condition 2 (std 2.24%). Condition 3 averaged +0.074% (std 3.31%), and condition 4 averaged −0.066% ± 0.069% (std 3.09%).
- **Benchmarks:** Correlation with `SPY` is 0.486 with a Newey-West beta of 1.10 ± 0.03. Correlations are −0.011 with `AGG`, 0.015 with `GLD`, and 0.186 with `BTC-USD`. Because `AAPL` is a top component of `SPY`, part of the `SPY` correlation reflects self-overlap.
- **Dependency graph:** The latest build contains no usable edge for `AAPL`.

**The largest moves.** The table lists major historical shocks alongside recent 2025–2026 moves. Historical dates are descriptive markers rather than causal tests.

| Date | AAPL | SPY | Context at the time |
| --- | ---: | ---: | --- |
| 2000-09-29 | −51.87% | −0.95% | Q4 FY2000 profit warning during the 81.80% dot-com drawdown |
| 1983-09-23 | −25.38% | no data | Early PC-era earnings shock |
| 1987-10-19 | −24.35% | no data | Black Monday market crash |
| 1993-07-16 | −23.08% | −0.28% | Company-specific earnings drop |
| 1987-10-26 | −21.13% | no data | One week after the 1987 crash |
| 2008-09-29 | −17.92% | −7.84% | Global financial crisis sell-off |
| 1997-01-06 | −17.82% | −0.87% | Pre-turnaround earnings warning |
| 1997-08-06 | +33.23% | +0.82% | Turnaround-era rally |
| 2025-04-03 | −9.25% | −4.93% | Sell-off after US tariff announcement of 2 April (`HPQ.md`) |
| 2025-04-04 | −7.29% | −5.85% | Second session of tariff sell-off |
| 2025-04-09 | +15.33% | +10.50% | Broad market rebound |
| 2026-11-04 | +5.31% | +1.65% | Second session after Q4 FY2026 results |

Through 2026-12-24, `AAPL` returned +27.59% year to date (+3.88% in 2026Q4), following +9.1% in 2025 and +30.7% in 2024. The 2026 closing low was $246.63 on 2026-03-30, and the closing high was $358.54 on 2026-11-27. The 2026-12-24 close of $345.67 sits 3.6% below that high.

## 5. What drives it

1. **Services mix and margin expansion.** Fiscal 2026 revenue grew 15.1% to $478.8 billion while operating income grew 18.8% to $158.1 billion, led by $123.3 billion in high-margin Services revenue.
2. **Sustained share repurchases.** Diluted shares fell 6.9% from 15.81 billion in fiscal 2023 to 14.72 billion in fiscal 2026 (`sec-xbrl`). That contraction lifted fiscal 2026 diluted EPS growth (+20.4%) above net income growth (+18.0%).
3. **Capital-light balance sheet.** Capital spending of $9.0 billion absorbed only 6% of operating cash flow ($145.1 billion), avoiding the heavy depreciation burden facing hyperscalers such as Microsoft (`MSFT.md`).
4. **Supply-chain and tariff sensitivity.** Apple depends on concentrated Asian hardware assembly and memory supply. Management cited rising memory costs on the 2026-11-02 earnings call, while April 2025 tariff shocks triggered −9.25% and −7.29% daily drops.
5. **Market beta and volatility regimes.** With a `SPY` beta of 1.10 and near-zero correlation to `GLD` (0.015) and `AGG` (−0.011), Apple's drawdowns concentrate in broad equity stress (condition 4).
6. **Insider selling dominance.** Open-market insider buys have not occurred since 2015-07-28, while planned Rule 10b5-1 sales continue steadily.

**Literature.** Reviews in `docs/literature/` relevant to `AAPL`:

- [Do Stock Prices Fully Reflect Information in Accruals and Cash Flows About Future Earnings?](../literature/accruals-cash-flows-earnings.md): Sloan (1996) on cash-flow earnings persistence, backing `accruals-sp100` (`#2390`).
- [The Earnings Announcement Premium and Trading Volume](../literature/earnings-announcement-premium.md): Frazzini and Lamont (2007) on return premia in announcement months (`#1365`).
- [The Information Content of Share Repurchase Programs](../literature/share-repurchase-information-content.md): Grullon and Michaely (2004) on how buybacks cut systematic risk and free-cash-flow agency costs.
- [Market Underreaction to Open Market Share Repurchases](../literature/share-repurchase-underreaction.md): Ikenberry, Lakonishok and Vermaelen (1995) on multi-year drift after buybacks.
- [Capital Investments and Stock Returns](../literature/capital-investments-stock-returns.md): Titman, Wei and Xie (2004) on capex discipline and future returns.
- [Economic Links and Predictable Returns](../literature/economic-links-predictable-returns.md): Cohen and Frazzini (2008) on customer-supplier momentum across supply chains.
- [Brand Equity and Shareholder Value](../literature/brand-equity-shareholder-value.md): how durable consumer brands support pricing power and lower downside risk.
- [Quality Minus Junk](../literature/quality-minus-junk.md): profitability, growth, and safety factors.
- [Do Stocks Outperform Treasury Bills?](../literature/do-stocks-outperform-treasury-bills.md): Bessembinder's skew in long-horizon equity winners.
- [Post-earnings drift](../literature/post-earnings-drift.md): drift after earnings surprises.
- [Betting against beta](../literature/betting-against-beta.md): low-beta effects and leverage constraints.
- [A Machine Learning Approach to Regime Modeling](../literature/regime-modeling-gmm.md): source of the four market conditions in section 4.

## 6. What the project knows

Apple appears inside S&P 100 cross-sectional strategies and dedicated single-name and barbell strategies built during the December 2026 deep dive.

**S&P 100 cross-sectional rules containing `AAPL`.** The table lists key recorded results from `backtests/` against equal weights (`1/N`).

| Strategy | Start | Net return a year | Net Sharpe | 1/N Sharpe | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| `accruals-sp100` | 2009 | 22.1% | 0.99 | 0.74 | paper trade |
| `sp100-buyback-capex-discipline` | 2010 | 14.0% | 0.88 | 0.77 | candidate |
| `share-count-shrink-sp100` | 2010 | 14.8% | 0.81 | 0.77 | candidate |
| `gross-profitability-sp100` | 2010 | 14.0% | 0.76 | 0.71 | candidate |
| `sp100-attention` | 2016 | 16.0% | 0.72 | 0.68 | candidate |
| `pead-sp100-sue` | 2011 | 13.6% | 0.68 | 0.79 | candidate |
| `asset-growth-sp100` | 2010 | 13.5% | 0.66 | 0.71 | candidate |
| `insider-open-market-buyers` | 2008 | 12.9% | 0.63 | 0.76 | candidate |
| `sp100-momentum-12-1` | 2009 | 13.7% | 0.60 | 0.74 | candidate |
| `greenwald-epv-sp100` | 2011 | 8.7% | 0.46 | 0.68 | candidate |
| `sp100-calm-conditions` | 2008 | 6.8% | 0.38 | 0.82 | **rejected** |
| `graham-defensive-eight` | 2016 | 17.7% | 0.75 | 0.67 | **rejected** |
| `graham-defensive-count` | 2016 | 16.1% | 0.72 | 0.67 | **rejected** |
| `insider-net-buyers` | 2008 | 8.9% | 0.41 | 0.76 | **rejected** |
| `narrative-dcf-sp100` | 2020 | 8.0% | 0.31 | 0.78 | **rejected** |
| `piotroski-f-score-sp100` | 2010 | 2.7% | 0.21 | 0.76 | **rejected** |
| `pead-sp100-next-announcement` | 2011 | 1.1% | 0.09 | 0.78 | **rejected** |
| `lazy-prices-sp100` | 2009 | −0.3% | −0.34 | 0.75 | **rejected** |
| `sp100-weekly-reversal` | 2008 | −45.0% | −3.59 | none | **rejected** |

- **Follow-up from earlier `AAPL.md` ideas:** We tested two ideas from the original December 10 report in December 2026. `share-count-shrink-sp100` achieved candidate status (net Sharpe 0.81), and `sp100-buyback-capex-discipline` reached net Sharpe 0.88 against 0.77 for 1/N. By contrast, `sp100-calm-conditions` failed badly (net Sharpe 0.38 against 0.82 for 1/N, rejected).
- **Volatility-managed and emotion rules:** `har-vol-managed-open`, `har-news-vol-managed-open`, `har-news-hold-vol-managed-open-wide`, and all 14 `emotion-*-jump-{5d,21d}` strategies remain **rejected**, even after `#3811` added page-title matching for Apple in `gdelt`.
- **Dedicated `AAPL` strategies (December 2026 deep dive):** Ten single-name and paired strategies (`aapl-*`) ran through 2026-12-24, yielding nine candidates and one rejection. All eight monthly switches passed `StepM`, beat their `1/N` Sharpe ratio, and cut max drawdown by 44 to 55 percentage points. `aapl-megacap-tech-winner-take-all` (Sharpe 0.81, DD −33.0%) and `aapl-msft-platform-duopoly-switch` (Sharpe 0.73, DD −28.5%) led full-sample results. Out of sample, only `aapl-gld-brand-gold-barbell` (+1.11 vs +1.00) and `aapl-schd-buyback-dividend-barbell` (+1.05 vs +1.00) beat their benchmarks. `aapl-vix-vol-managed-trend` (Sharpe 0.55) reached candidate status, while `aapl-post-drop-reversion` (Sharpe −0.28) ended **rejected**.
- **Portfolios:** `equities-quarterly-invvol` (candidate) and `equities-daily-four-rules-hrp` (rejected) hold S&P 100 sleeves containing `AAPL`.

## 7. This quarter

### The quarter's news

From 2026-10-01 through 2026-12-24, four dated sessions carried the main corporate and index events. Session returns come from `scripts/ticker_news.py AAPL`.

- **2026-11-02 (after close, 21:30 UTC) — Q4 FY2026 results (`sec-edgar` 8-K Item 2.02, Apple Newsroom):** Apple reported record September-quarter revenue of $114.5 billion (+12% YoY). Diluted EPS rose 14% to $2.10, gross margin hit 47.9% (aided by roughly 1 percentage point from tariff refunds), and Services reached $31.6 billion. This was John Ternus's first earnings call as CEO, and management flagged rising memory component costs for the holiday quarter. On the **2026-11-03** session, `AAPL` fell −1.90% (−2.20% versus `SPY`).
- **2026-11-12 (before open) — Ex-dividend date (Form 8-K, 2026-11-02):** Apple traded ex-dividend for its $0.27 quarterly cash dividend (paid 2026-11-16). On the **2026-11-12** session, `AAPL` slipped −0.13% (+0.22% versus `SPY`).
- **2026-12-11 (after close) — Nasdaq-100 annual reconstitution announced (`ir.nasdaq.com`):** Nasdaq announced its annual index changes, including the addition of Anthropic PBC, reducing weights of incumbent mega-caps. On the **2026-12-14** session, `AAPL` fell −1.77% (−0.65% versus `SPY`).
- **2026-12-21 (before open) — Nasdaq-100 annual reconstitution effective (`ir.nasdaq.com`):** On the **2026-12-21** effective session, `AAPL` rose +1.26% (+0.70% versus `SPY`).

| Session | Event | Return | Less SPY |
| --- | --- | ---: | ---: |
| 2026-11-03 | Q4 FY2026 earnings (after close 2026-11-02) | −1.90% | −2.20% |
| 2026-11-12 | Quarterly ex-dividend ($0.27/share) | −0.13% | +0.22% |
| 2026-12-14 | Nasdaq-100 rebalance announcement (after close 2026-12-11) | −1.77% | −0.65% |
| 2026-12-21 | Nasdaq-100 rebalance effective | +1.26% | +0.70% |

**News volume and emotions (`gdelt`).** Over 73 days of 2026Q4 through 2026-12-13, `gdelt` recorded 973 mentions of `AAPL`, or 1.4 per 10,000 articles of `_all`. That share fell from 1.8 in 2026Q3 and 2.8 in 2025Q4, and sits well below the 2023Q2 peak of 5.4. Sadness averaged 7.70 words per 1,000 (the highest since 2023Q3's 8.29), while surprise fell to 0.18 (the lowest in the 16-quarter record). Anger (3.76), fear (2.90), anticipation (0.64), disgust (0.24), and joy (0.72) stayed near mid-range. The busiest days were 2026-12-02 (90 mentions amid broad Magnificent Seven and software-beta coverage) and 2026-11-03 (73 mentions on the Q4 earnings session). Next came 2026-11-17 (39), 2026-10-15 (32), and 2026-10-20 (31). Because `title_names: ["apple"]` matches generic uses of the word "apple" in page titles, daily counts still carry minor name-collision noise.

### Ahead

Known and expected events from 2026-12-25 through 2027Q1 (2027-03-31):

- **Late January or early February 2027 — Q1 FY2027 holiday-quarter results:** Apple has not filed a release date yet. Prior fiscal-year Q1 results entered `sec-xbrl` on 2026-01-31. Markets will watch holiday iPhone 18 demand and whether memory costs compress gross margins toward management's 45% to 46% range.
- **Around 2027-02-08 — Quarterly ex-dividend date:** Prior February ex-dates fell on 2025-02-10 and 2026-02-09 (`alpha-vantage`). The exact date and amount await board declaration.
- **Late February 2027 — Annual Shareholder Meeting:** The 2026 meeting took place on 2026-02-24 following the 2026-01-08 DEF 14A. The 2027 proxy will disclose John Ternus's first full CEO compensation package and any shareholder governance proposals.
- **Company risk:** No stock split, merger, spin-off, or delisting risk appears in the filings.

## 8. Ideas

None of these ideas is evidence of an edge. Each follows a review of history through `2026-12-24`, so any test counts as a trial and splits at `data_through`.

- **Pair `AAPL` with orthogonal defensive or macro hedges in low-turnover monthly switches.** Because `AAPL` has 0.015 correlation to `GLD`, −0.011 to `AGG`, and an 81.80% historical max drawdown, monthly dual-momentum rotation between `AAPL` and `GLD`, `TLT`, `SPY`, or `SCHD` may cut drawdown sharply. Source: section 4 correlations and `docs/literature/time-series-momentum.md`. Refuted if net Sharpe and drawdown do not improve over equal-weighted buy-and-hold after costs and tax. `data_through: 2026-12-24`.
- **Combine `AAPL` with semiconductor supply-chain leaders in a monthly relative-strength switch.** Apple's hardware margins depend on silicon and memory suppliers (`NVDA`, `AVGO`, `TSM`, `MU`), creating cyclical leadership shifts between the brand integrator and its upstream suppliers. Source: `docs/literature/economic-links-predictable-returns.md` (Cohen and Frazzini, 2008) and section 5 supply-chain drivers. Refuted if monthly rotation does not beat 1/N after costs and tax or fails StepM. `data_through: 2026-12-24`.
- **Drop planned Rule 10b5-1 sales from the S&P 100 insider signal.** Rank S&P 100 members quarterly by unplanned insider sales over the past 90 days as a share of market cap from `sec-insiders`, holding the lowest third. Source: `insider-net-buyers` (rejected) and section 5 showing planned 10b5-1 sales dominate `AAPL` Form 4 filings. Refuted if it fails to beat both 1/N and `insider-net-buyers` after costs. `data_through: 2026-12-24`.
- **Test the Frazzini-Lamont expected earnings-announcement-month calendar once the store ingests multi-decade release dates.** Hold S&P 100 members expected to report earnings in the upcoming calendar month, weighted by historical announcement volume. Source: `docs/literature/earnings-announcement-premium.md` (Frazzini and Lamont, 2007, `#1365`). Refuted if net Sharpe after transaction costs fails to beat 1/N. `data_through: 2026-12-24`.
