---
ticker: XOM
written: 2026-12-24T03:05:00Z
quarter: 2026Q4
data_through: 2026-12-23
driver: ""
summary: >-
  The common stock of ExxonMobil Holdings Corporation, a Texas-incorporated integrated oil,
  gas and chemicals company that succeeded New Jersey-incorporated Exxon Mobil Corporation
  on 2026-07-01. Our copy has daily bars from 1962, fundamentals from 2006, earnings
  releases, insiders' Form 4 sums, Form 13F positions and GDELT news, split across two CIKs
  and two CUSIPs around the redomiciliation, while long-term debt in XBRL stops in 2017 and
  cost of goods sold is missing. The stock is heavily liquid with a narrow quoted spread,
  contributes to S&P 100 cross-sectional factor rules, and resists single-name timing rules.
sources:
  - https://www.sec.gov/Archives/edgar/data/34088/000003408826000045/xom-20251231.htm
  - https://www.sec.gov/Archives/edgar/data/34088/000119312526147614/d16317ddef14a.htm
  - https://www.sec.gov/Archives/edgar/data/34088/000003408825000122/xom-20251208.htm
  - https://www.sec.gov/Archives/edgar/data/34088/000003408826000047/xom-20260218.htm
  - https://www.sec.gov/Archives/edgar/data/34088/000003408826000069/xom-20260428.htm
  - https://www.sec.gov/Archives/edgar/data/2115436/000119312526291990/d71068d8k12b.htm
  - https://www.sec.gov/Archives/edgar/data/2115436/000211543626000013/xom-20261016.htm
  - https://www.sec.gov/Archives/edgar/data/2115436/000211543626000018/xom-20261030.htm
  - https://www.sec.gov/Archives/edgar/data/2115436/000211543626000020/xom-20260930.htm
  - https://www.supremecourt.gov/docket/docketfiles/html/public/25-170.html
  - "Kilian, L., & Park, C. (2009). The Impact of Oil Price Shocks on the U.S. Stock Market. International Economic Review, 50(4), 1267-1287."
  - "Driesprong, G., Jacobsen, B., & Maat, B. (2008). Striking oil: Another puzzle? Journal of Financial Economics, 89(2), 307-327."
  - "Lakonishok, J., & Lee, I. (2001). Are insider trades informative? Review of Financial Studies, 14(1), 79-111."
  - "Cohen, L., Malloy, C., & Pomorski, L. (2012). Decoding inside information. Journal of Finance, 67(3), 1009-1043."
---

## 1. What it is

`XOM` is the common stock of ExxonMobil Holdings Corporation, a Texas corporation with principal executive offices in Spring, Texas. On 2026-07-01, ExxonMobil Holdings Corporation (CIK `2115436`) became the successor registrant to New Jersey-incorporated Exxon Mobil Corporation (CIK `34088`) under Form 8-K12B (#2531). Each old share converted into one new share, and the stock kept the `XOM` ticker on the New York Stock Exchange (`registry/tickers/XOM.yaml`). `sec-xbrl` and the Q3 2026 Form 10-Q report 4,079,222,444 shares outstanding at 2026-09-30. At the close of $155.90 on 2026-12-21, that share count equals a market value of about $636 billion.

**Business.** Operational figures below come from the FY 2025 Form 10-K (2026-02-18) or Q3 2026 Form 10-Q (2026-11-02), unless the text names another source.

- ExxonMobil is an integrated oil, natural gas, refining and chemicals company. It had 58 thousand regular employees at year-end 2025, down from 61 thousand in 2024 and 62 thousand in 2023.
- The company reports four segments: Upstream, Energy Products, Chemical Products and Specialty Products. Note 3 of the Q3 2026 Form 10-Q gives their third-quarter 2026 sales and other operating revenue and pretax segment income:

| Segment | What it does | Sales and other operating revenue, Q3 2026 | Pretax income, Q3 2026 |
| --- | --- | ---: | ---: |
| Upstream | Exploration and production of crude oil and natural gas | $11.19 billion | $10.15 billion |
| Energy Products | Refining, fuels marketing, trading and logistics | $87.16 billion | $9.82 billion |
| Chemical Products | Petrochemicals manufacturing and sales | $6.45 billion | $0.89 billion |
| Specialty Products | Lubricants, basestocks, synthetics and waxes | $5.70 billion | $1.49 billion |
| **Segment total** | | **$110.50 billion** | **$22.34 billion** |

- Upstream also recorded $18.32 billion of intersegment revenue in Q3 2026, mostly crude oil transferred to Energy Products.
- `sec-xbrl` records FY 2025 revenue of $332.24 billion and net income of $28.84 billion. In nine months of 2026, total revenues and other income reached $314.32 billion, up from $249.93 billion a year earlier (Q3 2026 Form 10-Q). Net income attributable to ExxonMobil was $34.12 billion over those nine months, including $15.41 billion ($3.72 diluted GAAP EPS) in Q3 2026.
- Operating cash flow reached $57.91 billion in the first nine months of 2026, against $20.18 billion of additions to property, plant and equipment. Share repurchases totaled $15.1 billion over those nine months, including $5.17 billion in Q3 2026.
- At 2026-09-30, total debt was $34.3 billion ($29.73 billion long-term and $4.52 billion short-term), and cash was $12.15 billion. ExxonMobil stockholders' equity stood at $265.79 billion ($272.5 billion including noncontrolling interests).

**Venue, hours and costs.** `XOM` trades on the New York Stock Exchange from 09:30 to 16:00 Eastern Time. Over the last 252 trading days to 2026-12-21, median daily volume was 15.39 million shares, or $2.31 billion a day (`yahoo-finance`). Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), commission is $0.005 a share with a $1.00 minimum, or about 0.32 basis points at $155.90. The registry records a quoted spread of 1.17 basis points since 2013-01-01 (`registry/tickers/XOM.yaml`). Registered shareholders numbered 273,961 at 2026-01-31 (FY 2025 Form 10-K).

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow each regime's standard rules for US corporate shares:

- **US (2026):** first in, first out with the wash-sale rule. Positions held more than a year qualify for the long-term rate.
- **UK (2026/27):** same-day, 30-day and Section 104 pool matching, with a GBP 3,000 annual exemption.
- **Australia (2026-27):** first in, first out, with the 50% discount for holdings over 12 months.
- **New Zealand (2026-27):** trading gains count as ordinary income.
- **UAE (2026):** no personal tax on capital gains.
- **Dividends:** `XOM` is a US domestic corporation, so `open_familyoffice/withholding/` applies US dividend withholding of 0% (US), 15% (UK, Australia, New Zealand) and 30% (UAE). The FY 2025 Form 10-K records a $1.03 quarterly dividend declared on 2026-01-29 ($4.12 annualized, or 2.6% at $155.90). That rose from $4.00 per share in FY 2025 (`sec-xbrl`).

## 2. Who runs it

ExxonMobil combines the chair and chief executive roles under Darren W. Woods, balanced by a lead independent director. Roles and biographies below come from the FY 2025 Form 10-K (2026-02-18) and the 2026 Proxy Statement DEF 14A (2026-04-08). They also draw on Form 8-K Item 5.02 filings dated 2025-12-09, 2026-02-20 and 2026-05-04.

| Role | Person | Since | How they got the job |
| --- | --- | --- | --- |
| Chairman and chief executive officer | Darren W. Woods | 2017-01-01 | Promoted internally. President and director from 2016-01-01 |
| Senior vice president and chief financial officer | Neil A. Hansen | 2026-02-01 | Promoted internally. President of Global Business Solutions from 2025-05-01 |
| Lead independent director | Joseph L. Hooley | By 2026 DEF 14A | Selected by and from the independent directors |

**Darren W. Woods** (61 in the FY 2025 Form 10-K) became chairman and chief executive officer on 2017-01-01. He was president and a director from 2016-01-01, after internal leadership roles in refining, supply and chemicals. During his tenure, `XOM` fell 36.2% in 2020 and later rose 57.6% in 2021, 87.4% in 2022 and 33.0% in 2026 to 2026-12-21 (section 4). **Hindsight.** A history written today knows how those commodity cycles ended. None of the SEC filings read for this report records a restatement, enforcement action or personal lawsuit against him.

**Neil A. Hansen** (51 in the FY 2025 Form 10-K) became senior vice president and chief financial officer on 2026-02-01, succeeding Kathryn A. Mikells. Form 8-K Item 5.02 (filed 2025-12-09) reports that Mikells retired effective 2026-02-01 to focus full-time on recovery after medical procedures. Hansen served as president of Global Business Solutions from May 2025 to January 2026. Earlier, he led Energy Products as senior vice president from April 2022 to April 2025. From March 2020 to March 2022, he served as vice president of Europe, Africa and Middle East Fuels. None of the filings read for this report records a restatement, enforcement action or lawsuit against him.

**Joseph L. Hooley** serves as lead independent director in the 2026 Proxy Statement (filed 2026-04-08). The proxy states that nearly 70% of directors joined the board since 2021, with an average independent director tenure of 4.6 years. On 2026-02-20, Form 8-K Item 5.02 reported that director Jeffrey W. Ubben would not stand for re-election at the 2026-05-27 annual meeting.

**Other key officers.** From the FY 2025 Form 10-K and the 2026-05-04 Form 8-K Item 5.02:

- **Neil A. Chapman** (63) and **Jack P. Williams, Jr.** (62), senior vice presidents since January 2018 and June 2014.
- **Daniel L. Ammann** (53), vice president and president of ExxonMobil Upstream Company since 2025-02-01. ExxonMobil hired him from outside in May 2022 after he led Cruise LLC.
- **James R. Chapman** (56), vice president, treasurer and investor relations since May 2024, hired from Dominion Energy in November 2022.
- **Susan E. Buchanan** (44), vice president and chief accounting officer since 2026-07-01, promoted after controller Len M. Fox retired (Form 8-K Item 5.02, 2026-05-04).

**Insiders' trades (`sec-insiders`).** Our store holds daily Form 4 totals rather than filer names. It splits them across `34088@..2026-06-30` (625 bars, 2006-01-04 to 2026-05-27) and `2115436@2026-07-01..` (3 bars, 2026-11-25 to 2026-12-17).

- Open-market sales occurred in almost every year, peaking at $218.12 million in 2023 and $123.61 million in 2022. Sales then fell to $0.81 million in 2024 and $1.41 million in 2025.
- Open-market buys were rare before 2020, then spiked to $88.45 million on one day in 2022 and $95.90 million across three days in 2023. Buys fell to $2.00 million in 2024 and $0 in 2025. Because the store aggregates by day without filer names, it cannot confirm who bought those shares.
- In 2026 to 2026-12-17, insiders recorded $0 in open-market buys and $1.69 million in sales across four February and March days (CIK `34088`, all officers). Under CIK `2115436`, 17 Form 4 filings on three days in November and December 2026 recorded $0 in open-market buys or sells.

## 3. The data

The price source is `yahoo-finance`, symbol `XOM`, with 16,354 daily bars from 1962-01-02 to 2026-12-23. Seven more registered datasets cover the company (`registry/tickers/XOM.yaml`).

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily OHLCV bars, adjusted for splits and dividends | No intraday quotes or bid-ask history |
| `sec-edgar` | Corporate events and 8-K Item 2.02 results | Split across `34088@..2026-06-30` (29 bars) and `2115436@2026-07-01..` (2 bars) |
| `sec-xbrl` | Point-in-time XBRL fundamentals | `long_term_debt` stops at 2017-12-31, `cogs` is missing under `34088` |
| `sec-insiders` | Daily sums of Form 4 trades | No filer names, split across two CIKs |
| `alpha-vantage-earnings` | Quarterly adjusted EPS and consensus surprise (123 bars, 1996-04-22 to 2026-10-30) | Street EPS rather than GAAP, survivorship-biased universe |
| `sec-13f-filers` | Institutional 13F position opens and closes | Split across CUSIP `30231G102` (14,404 bars) and `30233Q108` (4,022 bars) |
| `index-history` | S&P 100 membership (`sp100.XOM`) | Continuous member from 2008-12-02 in our copy |
| `gdelt` | Hourly news mentions and 16 GCAM emotions | Covers 2023Q1 onward, uses aliases `exxon mobil` and `exxon` |

- **Two CIKs and two CUSIPs.** The 2026-07-01 redomiciliation split EDGAR filings across CIK `34088` and CIK `2115436` (#2531), and Form 13F holdings across CUSIP `30231G102` and CUSIP `30233Q108`. Rules that read `registry/tickers/XOM.yaml` stitch the windowed symbols together, but any script querying a single raw CIK misses half of 2026.
- **Missing or stale XBRL fields.** Under `34088@..2026-06-30`, `long_term_debt` ends on 2017-12-31 at $23.10 billion and `cogs` is empty. Under `2115436`, only balance-sheet items (`assets`, `cash`, `equity`, `liabilities`, `short_term_debt`, `shares_outstanding`) and `eps_diluted_q` appear so far. Annual income-statement series will not appear under CIK `2115436` until ExxonMobil files its FY 2026 Form 10-K.
- **Earnings releases.** `sec-edgar` records every recent Item 2.02 8-K between 10:31 and 11:32 UTC, before the New York open, so `8-K 2.02 close` maps cleanly to the filing day. `alpha-vantage-earnings` reaches back to 1996-04-22 and agrees on the 2026 release dates, but reports non-GAAP EPS ($4.23 in Q3 2026 vs $3.72 GAAP in `sec-xbrl`).
- **Splits, dividends and gaps.** On 1962-01-02, the unadjusted close is $1.58 and the adjusted close is $0.087. There are zero gaps longer than 7 calendar days. The longest gap is 7 days from 2001-09-10 to 2001-09-17, when US exchanges closed.
- **Survivorship:** `XOM` is in the registry as a long-standing S&P 100 member.

**What our copy cannot show, and better sources:**

- **Updated XBRL tags for debt and cost of goods** (SEC EDGAR XBRL, free, high): `long_term_debt` stopped in 2017 and `cogs` is absent. Both gaps distort accounting-ratio rules.
- **Refining crack spreads and natural gas benchmarks** (EIA or CME futures, free or paid, high): Energy Products earned $9.82 billion pretax in Q3 2026. Crude oil futures (`CL=F`) alone miss refining margins.
- **Individual Form 4 filer identities** (SEC Form 4 XML, free, medium): daily sums hide who made the large 2022–2023 buys (#911).
- **Point-in-time analyst revisions** (IBES or FactSet, paid, medium): `alpha-vantage-earnings` provides one estimate near the report rather than a full pre-report revision history (#3377).

## 4. How it behaves

These figures come from `scripts/ticker_profile.py XOM` through 2026-12-23, unless noted as computed from `yahoo-finance`. They describe history and test no hypothesis.

- **Return and risk:** `XOM` returned 12.26% a year over 65 years, with annual volatility of 23.02% and a Sharpe ratio over bills (`DTB3`) of 0.42 ± 0.12.
- **Largest loss:** 62.36%, from 2014-06-23 (close $104.38, adjusted $62.55) to 2020-03-23 (close $31.45, adjusted $23.52). The adjusted series recovered in 673 trading days.
- **Shape:** daily returns have skew −0.00 and kurtosis 15.77 (against 3 for a normal distribution). Hill tail exponents are 2.93 ± 0.10 for losses and 3.04 ± 0.11 for gains, showing heavy symmetric tails.
- **Autocorrelation:** raw returns show slight lag-1 reversal (−0.032, Bartlett SE 0.008) and near-zero correlation at lags 5 (−0.005) and 21 (−0.002). Absolute returns show strong persistence (0.254, 0.210 and 0.147), reflecting volatility clustering.
- **Calendar:** Tuesday has the highest daily mean (+0.095% ± 0.025%) and Thursday the lowest (+0.020% ± 0.025%). April has the highest monthly mean (+0.122% ± 0.038%) and August the lowest (+0.020% ± 0.036%). These are the extremes of 17 averages, so chance alone produces spread.
- **Market conditions:** daily means were +0.070% ± 0.025% in condition 1 (calmest, std 1.335%) and +0.089% ± 0.032% in condition 2 (std 1.736%). They were −0.023% ± 0.043% in condition 3 (std 1.469%) and +0.018% ± 0.038% in condition 4 (most turbulent, std 1.704%).
- **Benchmarks:** correlation with `SPY` is 0.561 (Newey-West beta 0.77 ± 0.03), with `AGG` −0.071 (beta −0.36 ± 0.24), with `GLD` 0.101 (beta 0.15 ± 0.03) and with `BTC-USD` 0.105 (beta 0.05 ± 0.01).
- **Peers and oil** (computed from `yahoo-finance` daily returns): full-history correlation is 0.704 with `CVX` (16,351 days), 0.628 with `SLB` (11,333 days) and 0.279 with `CL=F` (6,603 days). In 2026 (244 days), correlation jumped to 0.877 with `CVX` and 0.618 with `CL=F`, fell to 0.387 with `SLB`, and turned negative at −0.210 with `SPY`.
- **Dependency graph:** no usable edge in the latest build.

**The largest moves.** The ten worst and ten best days cluster around the 1962 flash drop, October 1987, October 2008 and March 2020:

| Date | XOM | SPY | Oil (`CL=F`) | Regime |
| --- | ---: | ---: | ---: | --- |
| 1987-10-19 | −23.43% | no data | no data | Black Monday crash |
| 2008-10-15 | −13.95% | −9.84% | −5.20% | Global financial crisis |
| 2020-03-09 | −12.22% | −7.81% | −24.59% | Covid-19 and oil price war |
| 2008-10-09 | −11.69% | −6.98% | −2.65% | Global financial crisis |
| 2020-03-12 | −11.43% | −9.57% | −4.49% | Covid-19 sell-off |
| 2020-03-18 | −10.02% | −5.06% | −24.42% | Covid-19 oil collapse |
| 1962-05-28 | −9.80% | no data | no data | Kennedy Slide |
| 2008-10-22 | −9.69% | −5.45% | −5.84% | Global financial crisis |
| 2020-03-16 | −9.52% | −10.94% | −9.55% | Covid-19 sell-off |
| 2020-06-11 | −8.83% | −5.76% | −8.23% | Pandemic reopening setback |
| 1987-10-20 | +17.91% | no data | no data | Post-crash rebound |
| 2008-10-13 | +17.19% | +14.52% | +4.49% | Financial crisis rally |
| 2008-10-28 | +13.27% | +11.69% | −0.78% | Financial crisis rally |
| 2020-03-24 | +12.69% | +9.06% | +2.78% | Post-trough rebound |
| 2020-11-09 | +12.66% | +1.26% | +8.48% | Covid vaccine news and oil rally |
| 2008-10-16 | +11.39% | +4.17% | −6.29% | Financial crisis volatility |
| 1987-10-21 | +10.76% | no data | no data | Post-crash rebound |
| 2008-11-21 | +10.66% | +5.39% | +0.62% | Financial crisis rally |
| 1962-05-29 | +10.60% | no data | no data | Rebound after Kennedy Slide |
| 2020-04-17 | +10.40% | +2.70% | −8.05% | Pandemic volatility |

**The years since 2014.** Adjusted annual returns were −6.1% (2014), −12.8% (2015), +19.9% (2016), −3.8% (2017), −15.1% (2018), +7.2% (2019) and −36.2% (2020). They then ran +57.6% (2021), +87.4% (2022), −6.3% (2023), +11.3% (2024), +16.0% (2025) and +33.0% in 2026 through 2026-12-21. In 2026, `XOM` rose from a $120.34 close on 2025-12-31 (low $118.49 on 2026-01-07) to a high close of $187.25 on 2026-10-30. It then pulled back to $155.90 on 2026-12-21.

## 5. What drives it

1. **Crude oil and natural gas prices.** Upstream generated $10.15 billion of pretax income in Q3 2026 (Q3 2026 Form 10-Q). Higher energy prices lift upstream realizations directly. Kilian and Park (2009, #3827) show that oil supply shocks and global demand shocks affect US equities differently.
2. **Refining and chemical margins.** Energy Products generated $9.82 billion of pretax income in Q3 2026, almost matching Upstream. Integrated downstream refining can cushion upstream weakness when crude falls faster than refined fuels. That helps explain `XOM`'s low 0.279 full-sample daily correlation with `CL=F`.
3. **Capital discipline and cash returns.** In the first nine months of 2026, ExxonMobil spent $20.18 billion on capex while generating $57.91 billion of operating cash flow (Q3 2026 Form 10-Q). It repurchased $15.1 billion of shares over that span, cutting share count from 4.145 billion at 2026-03-31 to 4.079 billion at 2026-09-30 (`sec-xbrl`).
4. **Litigation and regulatory risk.** State and municipal climate tort lawsuits, including the U.S. Supreme Court case *Suncor Energy (U.S.A.) Inc. v. County Commissioners of Boulder County* (Docket No. 25-170), create legal and headline risk.

**Literature.** Existing reviews in `docs/literature/`:

- [The impact of oil price shocks on the U.S. stock market](../literature/oil-shocks-stock-market.md): Kilian and Park (2009) separate oil supply shocks from demand shocks.
- [Oil and the stock markets](../literature/oil-and-stock-markets.md): Jones and Kaul (1996) show that rational cash-flow updates explain U.S. stock reactions to oil shocks.
- [Oil price shocks and stock market activity](../literature/oil-price-shocks-volatility.md): Sadorsky (1999) documents asymmetric oil volatility effects that outweigh short-term interest rates after 1986.
- [Vertical integration and value-relevance in oil and gas producers](../literature/vertical-integration-oil-valuation.md): Misund (2016) measures how downstream integration smooths upstream earnings volatility.
- [Striking oil: equity predictability](../literature/striking-oil-equity-predictability.md): Driesprong, Jacobsen, and Maat (2008) test whether oil price changes predict equity returns with a lag.
- [Commodity futures facts](../literature/commodity-futures-facts.md): return and risk structure of energy futures that drive upstream revenues.
- [Share repurchase underreaction](../literature/share-repurchase-underreaction.md): long-horizon drift after large buyback programs, relevant to ExxonMobil's sustained repurchases.
- [Post-earnings drift](../literature/post-earnings-drift.md): drift after quarterly earnings surprises, testable on `XOM`'s 123 quarters in `alpha-vantage-earnings`.
- [Event studies](../literature/event-studies.md): standard framework for measuring abnormal returns around 8-K filings and court dates.
- [Betting against beta](../literature/betting-against-beta.md): low-beta stocks earn higher risk-adjusted returns. `XOM`'s beta against `SPY` is 0.77.
- [Lazy prices](../literature/lazy-prices.md): filing text changes as a signal across S&P 100 stocks.

Primary sources tracked as open literature issues:

- **#910:** Lakonishok and Lee (2001) examine whether insider trading predicts stock returns.
- **#911:** Cohen, Malloy and Pomorski (2012) separate routine from opportunistic insider trades.

## 6. What the project knows

Ten dedicated `XOM` strategies (`xom-*`) test oil-shock regimes, refining margins, volatility filters, peer spreads, energy rotation, rising rates, and earnings drift. All ten failed (`rejected`), and none beat buy-and-hold `XOM` (or passive `1/N`) on net Sharpe:

| Strategy | Span | Net return a year | Net Sharpe | Max DD | DSR | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `xom-earnings-surprise-drift` | 2020–2026 | +8.29% | +0.419 | −13.1% | 0.859 | **rejected** |
| `xom-integrated-energy-rotation` | 1962–2026 | +6.56% | +0.187 | −50.4% | 0.933 | **rejected** |
| `xom-vix-trend-vol-target` | 1990–2026 | +3.78% | +0.141 | −43.7% | 0.804 | **rejected** |
| `xom-cvx-pairs-reversion` | 1962–2026 | +5.08% | +0.093 | −44.3% | 0.773 | **rejected** |
| `xom-oil-equity-lead-lag` | 1986–2026 | +2.93% | +0.038 | −38.2% | 0.596 | **rejected** |
| `xom-oil-demand-shock-regime` | 1993–2026 | +2.03% | +0.009 | −62.4% | 0.520 | **rejected** |
| `xom-upstream-divergence-spread` | 1982–2026 | +2.96% | −0.003 | −33.8% | 0.491 | **rejected** |
| `xom-cvx-supermajor-momentum` | 1962–2026 | +3.31% | −0.056 | −43.0% | 0.327 | **rejected** |
| `xom-inflation-rate-regime` | 1962–2026 | +1.93% | −0.185 | −54.3% | 0.069 | **rejected** |
| `xom-refining-crack-margin-regime` | 2000–2026 | −1.70% | −0.309 | −59.1% | 0.058 | **rejected** |

**Note, 2026-12-31 (#2762):** `xom-earnings-surprise-drift` now reads every earnings release since 2004, and its test starts in May 2012, not May 2020. Its Sharpe ratio falls to +0.175, its drawdown is −24.5%, and its DSR is 0.748. So `xom-integrated-energy-rotation` now has the highest Sharpe ratio of the ten rules. The verdict stays `rejected`. The table and the text show the earlier run.

In addition, `XOM` sits in `lng-energy-infrastructure-rotation` (`candidate`, 1962–2026, Sharpe +0.321, DSR 0.995) and in 61 S&P 100 strategies. Because `index-history` records `XOM` as an S&P 100 member continuously since 2008-12-02, every S&P 100 strategy can hold `XOM` throughout its test window. No S&P 100 verdict below isolates `XOM` itself. Across those 61 S&P 100 strategies (`backtests/`), 23 are `candidate` and 38 are `rejected`. The table lists the representative non-redundant families and top strategies:

| Strategy | Start | Net return a year | Net Sharpe | 1/N Sharpe | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| `accruals-sp100` | 2009 | 21.9% | 1.01 | 0.79 | candidate |
| `share-count-shrink-sp100` | 2010 | 13.4% | 0.80 | 0.75 | candidate |
| `quality-profit-safety-sp100` | 2009 | 17.0% | 0.79 | 0.79 | candidate |
| `gross-profitability-sp100` | 2010 | 13.2% | 0.78 | 0.75 | candidate |
| `sp100-attention` | 2016 | 15.4% | 0.78 | 0.74 | candidate |
| `insider-open-market-buyers` | 2008 | 13.0% | 0.69 | 0.82 | candidate |
| `asset-growth-sp100` | 2010 | 13.0% | 0.68 | 0.75 | candidate |
| `pead-sp100-sue` | 2011 | 12.3% | 0.68 | 0.80 | candidate |
| `fund-breadth-top-fifth` | 2008 | 10.9% | 0.67 | 0.82 | candidate |
| `sp100-momentum-12-1` | 2009 | 13.3% | 0.63 | 0.79 | candidate |
| `financial-comps-sp100` | 2010 | 10.9% | 0.53 | 0.79 | candidate |
| `greenwald-epv-sp100` | 2011 | 8.7% | 0.45 | 0.73 | candidate |
| `insider-copy-hashed` | 2008 | 17.1% | 0.80 | 0.82 | **rejected** |
| `graham-defensive-eight` | 2016 | 16.5% | 0.78 | 0.72 | **rejected** |
| `emotion-sadness-tail-drop-21d` | 2023 | 18.9% | 0.94 | none | **rejected** |
| `har-news-hold-vol-managed-open-wide` | 2024 | 12.1% | 0.74 | none | **rejected** |
| `piotroski-f-score-sp100` | 2010 | 2.7% | 0.17 | 0.81 | **rejected** |
| `lazy-prices-sp100` | 2009 | 0.2% | −0.23 | 0.80 | **rejected** |
| `sp100-weekly-reversal` | 2008 | −45.3% | −3.72 | none | **rejected** |

- Eight additional `fund-copy-*` strategies are `candidate` (net Sharpe 0.53 to 0.63), and `sp100-announcement-month` (0.61), `sp100-attention-spike-skip` (0.66) and `insider-buyers-in-uptrend` (0.56) are also `candidate`. The remaining 15 `emotion-*` strategies, 4 `har-*` strategies, 5 `insider-*` strategies, 3 `graham-*` strategies, 2 `piotroski-*` long-short strategies, `pead-sp100-next-announcement` and `sp100-calm-conditions` are `rejected`.
- **Portfolios.** Eight portfolios hold one or more of those S&P 100 strategies (`all-kinds-climbed-pool`, `bonds-daily-curve-carry-two-equity-rules-hrp`, `crypto-monthly-paper-trades-hrp`, `eight-sources-equal-risk`, `eight-sources-past-risk`, `equities-daily-four-rules-hrp`, `equities-quarterly-invvol`, `equities-weekly-four-sources-minvar`), giving indirect exposure to `XOM`.
- **Data caveats for existing rules.** Because `sec-xbrl` lacks `cogs` for `34088` and stops `long_term_debt` in 2017 (section 3), `gross-profitability-sp100`, `piotroski-f-score-sp100` and `graham-defensive` read incomplete or stale accounting fields for `XOM`.
- **Earlier draws.** No earlier draw targeted `XOM`. `draw-1222080354` is its first research draw. Related energy reports exist for [SLB](SLB.md), crude oil positioning ([COT-CL](COT-CL.md)) and heating oil ([HO](HO.md)).

## 7. This quarter

### The quarter's news

The quarter runs from 2026-10-01 to `data_through`, 2026-12-21. Returns below come from `scripts/ticker_news.py XOM`, measured against `SPY`.

| Session | Event | When the market learned it | Return | Less SPY |
| --- | --- | --- | ---: | ---: |
| 2026-10-05 | U.S. Supreme Court oral arguments in *Suncor Energy v. Boulder County* (Docket No. 25-170) | During the session | −0.01% | −0.68% |
| 2026-10-16 | Form 8-K Item 7.01 (3Q26 Market and Planned Impacts to Earnings, accepted 12:02 UTC) | Before the open, so the same session | +2.46% | +3.57% |
| 2026-10-30 | Q3 2026 results (Form 8-K Item 2.02 and 7.01, accepted 10:32 UTC) | Before the open, so the same session | +2.16% | +3.93% |
| 2026-11-02 | Q3 2026 Form 10-Q (accepted 17:41 UTC) | During the session | −4.05% | −3.57% |

- **Q3 2026 results.** On 2026-10-30, ExxonMobil reported Q3 2026 GAAP net income of $15.41 billion ($3.72 diluted EPS, Q3 2026 Form 10-Q). Adjusted EPS was $4.23 against the $3.90 consensus (+8.46% surprise, `alpha-vantage-earnings`). `XOM` gained 2.16% (+3.93% vs `SPY`) to close at its 2026 high of $187.25.
- **Price path.** `XOM` closed at $162.75 on 2026-09-30, peaked at $187.25 on 2026-10-30, touched its quarterly low close of $146.63 on 2026-12-15 and finished at $155.90 on 2026-12-21. Total return for the quarter to date was −3.60%. Its worst single sessions were 2026-12-11 (−5.26%, when `CL=F` fell 6.06%) and 2026-11-04 (−4.62%, −6.27% vs `SPY`), with no SEC filing on either date.
- **Insiders.** Under CIK `2115436`, 17 Form 4 filings across 2026-11-25, 2026-11-30 and 2026-12-17 recorded $0 in open-market buys or sells (`sec-insiders`).

**News and emotions (`gdelt`).** `scripts/ticker_news.py XOM` covers 83 days of 2026Q4 through 2026-12-22, matching `exxon mobil` and `exxon` (`registry/tickers/XOM.yaml`). The quarter recorded 8,023 mentions, a share of 10.7 per 10,000 articles of `_all`. That share is above every 2024 and 2025 quarter (5.7 to 7.9) and second only to 2023Q4 (11.8) and 2026Q1 (11.7). Anger fell to 5.33 words per 1,000 from 7.77–8.26 across 2026Q1–2026Q3. Fear rose to 3.50 (from 3.20 in 2026Q3), and joy reached 0.46 (the highest quarter since 2023). The five busiest days were 2026-10-05 (603 mentions, the Supreme Court oral argument), 2026-10-30 (428, Q3 2026 earnings) and 2026-11-05 (341, −2.35% return). Next were 2026-11-04 (309, −4.62% return) and 2026-11-10 (306, −0.16% return). Because ExxonMobil has high daily coverage, mention counts are not thin, though no SEC filing matches the early-November spikes.

### Ahead

Known events from 2026-12-22 through the end of 2027Q1 (2027-03-31):

- **Q4 and FY 2026 results:** EDGAR accepted the last three fourth-quarter Item 2.02 8-Ks before the open on 2024-02-02, 2025-01-31 and 2026-01-30 (`sec-edgar`). The next release is likely in late January 2027, with the same-day session taking the news.
- **FY 2026 Form 10-K:** ExxonMobil filed its FY 2025 Form 10-K on 2026-02-18. The FY 2026 Form 10-K will be the first annual report under CIK `2115436`, populating annual `sec-xbrl` series under the new CIK.
- **Dividend declaration:** ExxonMobil declared its Q1 2026 dividend ($1.03 per share) on 2026-01-29 (FY 2025 Form 10-K). The board typically declares the next Q1 dividend in late January.
- **Supreme Court ruling:** the Court heard *Suncor Energy v. Boulder County* (Docket No. 25-170) on 2026-10-05 and typically decides argued cases before June 2027.
- **Company risk:** no announced stock split, merger, spin-off or delisting risk appears in the filings read for this report.

## 8. Ideas

None of these ideas is evidence of an edge. Each comes after reading the full history to `data_through`, so any backtest counts as a trial in its family and splits at `data_through`.

- **Integrated-oil pair drift after earnings surprises.** On each Item 2.02 release of `XOM` or `CVX`, read the earnings surprise from `alpha-vantage-earnings`. Also measure the release-day return gap between `XOM` and `CVX` (2026 correlation 0.877). Hold the positive-surprise leader against the peer for 20 trading sessions. Source: [post-earnings drift](../literature/post-earnings-drift.md). Refuted if the mean 20-day net spread return fails to beat zero with t-statistic over 2, or if the DSR is below 0.95. `data_through: 2026-12-21`.
- **Energy majors after oil-shock decomposition.** Hold an equal-weight basket of integrated oil majors (`XOM`, `CVX`, `COP`) when trailing three-month `CL=F` and `SPY` returns are both positive. That condition proxies a global demand shock rather than an adverse supply shock. Hold `DTB3` otherwise. Source: Kilian and Park (2009, #3827) and Driesprong, Jacobsen and Maat (2008, #1557). Refuted if net Sharpe does not beat buy-and-hold of the same basket, or if the DSR is below 0.95. `data_through: 2026-12-21`.
- **Share-count shrinkage inside large-cap energy and industrials.** Test a revision of `share-count-shrink-sp100` (net Sharpe 0.80, candidate) that combines trailing 12-month share-count reduction from `sec-xbrl` with positive operating-cash-flow coverage of dividends and buybacks. Source: [share repurchase underreaction](../literature/share-repurchase-underreaction.md). Counts as a trial in the `share-count-shrink-sp100` family. Refuted if net Sharpe does not improve on `share-count-shrink-sp100` after costs, or if the family DSR is below 0.95. `data_through: 2026-12-21`.
