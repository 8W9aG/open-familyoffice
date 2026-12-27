---
ticker: MSFT
written: 2026-12-27T07:15:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  The common stock of Microsoft Corporation, a US enterprise software and cloud platform on
  NASDAQ. Our copy holds 10,276 daily bars from 1986-03-13 to 2026-12-24 with no gap longer
  than seven days. Its four-decade compounding is hindsight because the registry picked it as
  a present-day giant, and heavy AI capital spending now tests its balance-sheet discipline.
sources:
  - https://www.microsoft.com/en-us/investor/earnings/fy-2027-q1/press-release-webcast
  - https://www.sec.gov/Archives/edgar/data/0000789019/000119312526323660/msft-20260630.htm
  - https://www.sec.gov/Archives/edgar/data/0000789019/000119312526436149/msft-ex99_1.htm
  - https://news.microsoft.com/source/2026/09/15/microsoft-announces-quarterly-dividend-increase-7/
  - https://www.microsoft.com/en-us/investor/dividends-and-stock-history
  - https://www.sec.gov/data-research/sec-markets-data/spreads-depth-individual-security
  - https://www.microsoft.com/en-us/investor/corporate-governance/board-of-directors
  - https://news.microsoft.com/ignite-2026/
  - https://www.stocktitan.net/news/MSFT/
  - https://finance.yahoo.com/markets/article/microsoft-stock-is-getting-crushed-openais-slowdown-may-be-to-blame-105251901.html
  - https://www.fool.com/coverage/stock-market-today/2026/01/29/stock-market-today-jan-29-microsoft-falls-after-azure-growth-slows-and-ai-spending-raises-investor-concerns
  - https://techcrunch.com/2013/07/19/as-shares-fall-12-percent-microsoft-experiences-its-biggest-drop-since-2000/
  - https://ir.nasdaq.com/news-releases/news-release-details/anthropic-pbc-join-nasdaq-100-indexr-inclusion-coincide-annual
  - https://www.irs.gov/pub/irs-lbi/tax-treaty-table-1.pdf
---

## 1. What it is

`MSFT` is the common stock of Microsoft Corporation, a US enterprise software and cloud infrastructure company. It trades on NASDAQ. Microsoft reported 7.43 billion shares outstanding on 2026-07-23. At the 2026-12-24 close of $466.63, the equity market value is about $3.47 trillion.

**Business.** Microsoft's fiscal year ends on 30 June. In fiscal 2026, revenue reached $331.8 billion (up 18%) and operating income reached $155.2 billion (up 21%). Microsoft Cloud generated $214.4 billion of that revenue. Starting in fiscal 2027, Microsoft reports two operating segments instead of three:

| Segment, quarter to 2026-09-30 | Revenue | Change from a year before |
| --- | ---: | ---: |
| Agents and Infra | $76.8 billion | +25% |
| Devices and Consumer | $15.5 billion | −3% |

**Venue, hours, and costs.** The regular NASDAQ session runs from 09:30 to 16:00 Eastern Time. Over the last 252 trading days, median daily volume reached 29.14 million shares, or $12.98 billion. Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), orders pay $0.005 a share with a $1.00 minimum. At $466.63 a share, that commission is about 0.1 basis points. `registry/tickers/MSFT.yaml` records a quoted spread of 3.04 basis points since 2013-01-01 from SEC market-structure data. Before 2013, the harness estimates spreads from daily ranges. The model's default short borrow fee is 0.20% a year.

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow each jurisdiction's share rules:

- **US (2026):** first in, first out, with the wash-sale rule. Holdings above one year pay long-term rates.
- **UK (2026/27):** same-day, 30-day, then Section 104 pooling, with a GBP 3,000 annual exemption.
- **Australia (2026-27):** first in, first out, with a 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains count as ordinary income.
- **UAE (2026):** zero personal capital gains tax.
- **Dividends:** the model withholds US dividend tax at 0% (US), 15% (UK, Australia, New Zealand), or 30% (UAE). Microsoft paid $3.71 in dividends during calendar 2026, a 0.80% trailing yield.

## 2. Who runs it

Microsoft's 2026 DEF 14A proxy statement and corporate governance filings name the top officers and board leaders below.

- **Satya Nadella (Chairman and Chief Executive Officer).** Microsoft promoted Nadella to CEO in February 2014 to succeed Steve Ballmer and named him Chairman in June 2021. He joined Microsoft in 1992 from Sun Microsystems and previously led the Cloud and Enterprise and Server and Tools divisions. His fiscal 2026 SEC-reported total compensation was $90.63 million, down about 6% from $96.5 million in fiscal 2025. Under Rule 10b5-1 plans, Form 4 filings show sales of 149,205 shares in September 2025 and 86,525 shares on 2026-09-01 (about $43.39 million). Filings also record a bona fide gift of 4,704 shares in November 2026.
- **Amy Hood (Executive Vice President and Chief Financial Officer).** Microsoft promoted Hood to CFO in May 2013. She joined Microsoft in 2002 after investment banking roles at Goldman Sachs and previously served as CFO of Microsoft's Business Division. Her fiscal 2026 total compensation was $33.72 million, including $29.1 million in stock awards. Form 4 filings show Rule 10b5-1 sales of 41,674 shares on 2026-09-14 (about $20.76 million). She also sold scheduled blocks of 7,305 shares each on 2026-10-13 and 2026-11-10.
- **Sandra Peterson (Lead Independent Director).** Peterson serves as Lead Independent Director with authority over independent executive sessions, board agendas, and CEO evaluation and succession. At the 2026 annual meeting, shareholders voted down a proposal to split the Chair and CEO roles (about 22.6% support).

**Project insider data.** Our local `sec-insiders` store for CIK `789019` holds 915 daily aggregate rows from 2006-01-03 to 2019-12-02. It omits officer identities and does not yet include 2020–2026 Form 4 filings.

**Hindsight.** Knowing today that Microsoft's cloud pivot succeeded under Nadella and Hood is hindsight. Executive tenure describes governance and does not establish a trading edge.

## 3. The data

The primary price series is `yahoo-finance` symbol `MSFT`, with 10,276 daily bars from 1986-03-13 to 2026-12-24. Seven additional datasets cover `MSFT` in `registry/tickers/MSFT.yaml`:

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily OHLCV bars, splits, and dividends | No intraday quotes and no delisted peers |
| `sec-edgar` | Filing event dates such as 8-K Item 2.02 | Short recent history window |
| `sec-xbrl` | Point-in-time reported fundamentals | Starts around 2009, company totals only |
| `index-history` | S&P 100 constituent membership | Starts December 2008, can lag changes |
| `sec-insiders` | Daily sums of Form 4 insider activity | Aggregate only, ends 2019-12-02 locally |
| `alpha-vantage-earnings` | Historical quarterly EPS and surprises | Lacks Azure growth and capex consensus |
| `sec-13f-filers` / `sec-13f-filer-sizes` | Institutional 13F breadth and sizing | Quarterly lag of up to 45 days |

- **Gaps:** zero gaps exceed seven days. The longest gap runs from 2001-09-10 to 2001-09-17 after the September 11 market closure.
- **Splits and dividends:** the store holds nine splits from 1987-09-21 to 2003-02-18 and regular dividends from 2003-02-19, including the $3.08 special dividend on 2004-11-15. `open_familyoffice/data/markets/actions.py` adjusts total returns for splits and cash dividends.
- **Survivorship:** `MSFT` enters the registry because it is a $3.47 trillion company in 2026. Its 40-year return describes a survivor, not an ex-ante 1986 stock pick.

**What our copy cannot show, and better sources:**

- **Segment revenue and cloud backlog** (Microsoft earnings releases, free, medium): `sec-xbrl` omits Azure growth rates and commercial remaining performance obligations.
- **Analyst consensus for Azure and capex** (paid, high): EPS surprises alone miss the cloud growth and capital-spending expectations that drove 2026's largest single-day moves.
- **Officer-level Form 4 history through 2026** (SEC EDGAR XML, free, low): our local `sec-insiders` series stops in December 2019 and drops officer names.

## 4. How it behaves

These figures come from `scripts/ticker_profile.py MSFT` through 2026-12-24. They describe history and test no hypothesis.

- **Return and risk:** `MSFT` compounded at 24.62% a year with 33.24% annual volatility. Its Sharpe ratio over `DTB3` bills was 0.73 ± 0.16.
- **Largest loss:** 69.45% from 1999-12-27 to 2009-03-09. Recovery took 1,955 trading days from the 2009 low, leaving a 1999 peak buyer underwater for more than 14 years.
- **Distribution:** daily returns show skew of −0.06 and excess kurtosis of 13.84 (normal = 3). Hill tail exponents are 2.79 ± 0.12 on losses and 2.85 ± 0.13 on gains, indicating heavy symmetric tails.
- **Autocorrelation:** raw return autocorrelation is near zero at lags 1, 5, and 21 (−0.015, 0.004, and −0.014, SE 0.010). Absolute return autocorrelation is strong (0.236, 0.195, and 0.130), showing persistent volatility clustering.
- **Calendar:** Wednesday shows the highest daily mean (+0.211% ± 0.044%) and Friday the lowest (+0.032% ± 0.046%). January (+0.229% ± 0.078%) and October (+0.227% ± 0.092%) lead monthly means, while February (−0.033% ± 0.067%) is the only negative month.
- **Market conditions (`VIXCLS`, `T10Y2Y`):** daily mean returns stay nearly flat across all four macro regimes (0.097%, 0.079%, 0.092%, and 0.105%). Daily standard deviation climbs from 1.704% in calm condition 1 to 2.401% in turbulent condition 4.
- **Benchmarks and peers:** `MSFT` correlates 0.658 with `SPY` (beta 1.10 ± 0.02), −0.001 with `AGG`, 0.033 with `GLD`, and 0.218 with `BTC-USD`. Across registered peers, daily correlations are +0.758 with `VGT`, +0.754 with `IYW`, +0.672 with `VIG`, +0.571 with `IWM`, +0.458 with `NVDA`, +0.427 with `AAPL`, +0.414 with `AMZN`, and −0.204 with `TLT`.
- **Dependency graph:** no usable edge appears in the latest build.

**2026 performance and largest historical moves.** Through 2026-12-24, `MSFT` returned −2.71% year-to-date and −8.84% in Q4 2026. It closed at $466.63, down 16.04% from its 2026 high of $555.80 on 2026-11-04 (and up from its 2026 low of $352.83 on 2026-06-25). Across its 40-year history, the worst sessions occurred on 1987-10-19 (−30.12%), 1987-10-26 (−18.65%), 2000-04-24 (−15.60%), 2020-03-16 (−14.74%), 2000-04-03 (−14.47%), and 2013-07-19 (−11.40%, Surface RT write-down). In 2026, earnings reactions dominated: −9.99% on 2026-01-29 after rising capex and 39% Azure growth, and +15.51% on 2026-07-30 after 43% Azure growth.

## 5. What drives it

1. **Azure cloud and AI workloads.** Azure revenue reached $33.2 billion in FY2027 Q1 (quarter ended 2026-09-30), up 48% year-on-year, lifting total Microsoft Cloud revenue 30% to $63.9 billion.
2. **Hyperscaler capital intensity.** FY2027 Q1 capital expenditures reached $45.2 billion ($39.4 billion cash paid for property and equipment), rivaling operating income of $45.9 billion. Heavy depreciation and upfront cash outlays test future returns on invested capital.
3. **Contracted backlog and OpenAI exposure.** Commercial remaining performance obligations jumped 73% year-on-year to $677 billion on 2026-09-30. Yahoo Finance reports Microsoft holds roughly 24% of OpenAI, which added $5.0 billion to fiscal 2026 net income. Partner growth sentiment creates a recurring volatility catalyst.
4. **Enterprise software moat and pricing power.** Microsoft 365 Copilot surpassed 30 million paid seats in fiscal 2026, anchoring recurring enterprise cash flows.
5. **Macro beta, tax, and antitrust.** Equity market beta sits at 1.10 with zero bond correlation (`AGG` −0.001). Microsoft continues to contest a $28.9 billion IRS transfer-pricing notice for 2004–2013 alongside regulatory scrutiny of cloud licensing.

**Literature.** Reviews in `docs/literature/` that bear on `MSFT`:

- [Asset Growth and the Cross-Section of Stock Returns](../literature/asset-growth-cross-section-returns.md): rapid total-asset expansion predicts lower future returns (19.5% equal-weighted, 8.4% value-weighted), framing Microsoft's AI capex surge.
- [Capital Investments and Stock Returns](../literature/capital-investments-stock-returns.md): abnormal capex spikes precede negative benchmark-adjusted returns, especially in cash-rich firms.
- [Organization Capital and the Cross-Section of Expected Returns](../literature/organization-capital-expected-returns.md): cumulated SG&A and key-talent moats carry a 4.7%–4.8% return premium. This explains why book-value screens understate software platforms.
- [Intangible Capital and the Investment-q Relation](../literature/intangible-capital-investment-q.md): intangible investment adjusts slowly and drives modern firm valuation.
- [The Fall of the Labor Share and the Rise of Superstar Firms](../literature/superstar-firms-labor-share.md): scalable intangible platforms concentrate industry sales and markups in a few dominant winners.
- [Post-earnings drift](../literature/post-earnings-drift.md), [Earnings Announcement Premium](../literature/earnings-announcement-premium.md), [Quality Minus Junk](../literature/quality-minus-junk.md), and [Do Stocks Outperform Treasury Bills?](../literature/do-stocks-outperform-treasury-bills.md): frame earnings reactions, profitability, and extreme right-tail stock concentration.

## 6. What the project knows

`MSFT` appears across S&P 100 factor universes and six targeted cross-ticker strategies built around mega-cap platforms and hyperscaler capex.

| Strategy | Span | Net return a year | Net Sharpe | Benchmark Sharpe | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| `aapl-megacap-tech-winner-take-all` | 1981–2026 | +19.15% | +0.813 | +0.736 | candidate |
| `vgt-mega-cap-core-rotation` | 1981–2026 | +18.99% | +0.797 | +0.671 | candidate |
| `aapl-msft-platform-duopoly-switch` | 1981–2026 | +14.45% | +0.734 | +0.653 | candidate |
| `gross-profitability-sp100` | 2010–2026 | +13.80% | +0.750 | +0.660 | candidate |
| `asset-growth-sp100` | 2010–2026 | +13.10% | +0.640 | +0.830 | candidate |
| `amd-hyperscaler-capex-diffusion` | 2012–2026 | +8.61% | +0.422 | +0.847 | **rejected** |
| `stx-hyperscaler-capex-diffusion` | 2003–2026 | −1.38% | −0.089 | +0.622 | **rejected** |
| `wdc-hyperscaler-capex-lead` | 1997–2026 | −3.44% | −0.243 | +0.412 | **rejected** |

Across the S&P 100 library, `greenwald-epv-sp100`, `insider-open-market-buyers`, `pead-sp100-sue`, and `sp100-momentum-12-1` hold `candidate` status without beating equal-weight 1/N after costs. Fourteen `emotion-*-jump-*` rules and value screens are **rejected**. Mega-cap relative-strength rotation strategies (`aapl-megacap-tech-winner-take-all`, `aapl-msft-platform-duopoly-switch`, `vgt-mega-cap-core-rotation`) all hold `candidate` status, whereas using `MSFT` as a capex lead signal for hardware suppliers (`AMD`, `STX`, `WDC`) failed.

**Earlier draws.** `draw-1208205633` produced the initial research report on 2026-12-08.

## 7. This quarter

### The quarter's news

From 2026-10-01 to 2026-12-24, six dated events moved `MSFT`. Session returns come from `scripts/ticker_news.py MSFT`.

- **2026-10-28 after close (session 2026-10-29):** Microsoft reported FY2027 Q1 revenue of $92.3 billion (+19%), GAAP EPS of $4.92, and 48% Azure growth. Capex reached $45.2 billion. Management guided Q2 revenue to $96.0–$97.1 billion and Azure growth to 49%–50%. `MSFT` closed −0.16% (+0.22% less `SPY`).
- **2026-11-05 regular session (session 2026-11-05):** Broad post-midterm AI and mega-cap tech selling pushed `MSFT` down −3.58% (+0.83% less `SPY`), starting a 16.04% pullback from its 2026-11-04 peak.
- **2026-11-17 to 2026-11-20 (Ignite 2026) and 2026-11-19 ex-dividend:** Microsoft unveiled Copilot Cowork, Microsoft IQ, Agent 365, and Cobalt 200 VMs at Ignite. Shares also traded ex-dividend for the raised $0.98 payout. `MSFT` fell −1.77% on 2026-11-19 (+0.19% less `SPY`).
- **2026-12-08 regular session (session 2026-12-08):** At its online annual meeting, shareholders defeated the proposal to split the Chair and CEO roles. `MSFT` rallied +3.99% (+3.55% less `SPY`).
- **2026-12-10 regular session (session 2026-12-10):** Microsoft paid its $0.98 quarterly dividend during a post-FOMC equity selloff. `MSFT` dropped −3.56% (−0.63% less `SPY`).
- **2026-12-21 before open (session 2026-12-21):** The Nasdaq-100 annual reconstitution took effect. `MSFT` gained +1.46% (+0.90% less `SPY`).

**Media volume and emotion (`gdelt`).** `scripts/ticker_news.py MSFT` covers 74 days of 2026Q4 through 2026-12-13, recording 59,639 mentions. Microsoft's share jumped to 86.6 per 10,000 articles, far above every prior quarter since 2023Q1 (range 44.3 to 58.1). Fear rose to a record 4.04 per 1,000 words (prior range 2.82 to 3.75). Joy fell to a record low 0.61 (prior range 0.67 to 0.87), and sadness reached 8.67. The five busiest days clustered around Ignite 2026 and the mid-November drawdown: 2026-11-13 (4,519 mentions), 2026-11-18 (2,759), 2026-11-17 (2,679), 2026-11-19 (2,316), and 2026-11-16 (1,681).

### Ahead

Known events from 2026-12-25 through 2027-03-31:

- **Late January 2027, FY2027 Q2 earnings:** Microsoft has not announced the exact date (last year's release fell on 2026-01-28). Guidance calls for $96.0–$97.1 billion in revenue and 49%–50% constant-currency Azure growth.
- **2027-02-18 ex-dividend and 2027-03-11 payment:** quarterly dividend of $0.98 a share.
- **Capital return and risk:** Microsoft held $40.6 billion in remaining share-repurchase authorization on 2026-06-30, with no announced split, spin-off, or delisting risk.

## 8. Ideas

None of these ideas is evidence of an edge. Each reflects full-history inspection, so any future test counts as a trial and splits at `data_through: 2026-12-24`.

- **Test `MSFT` trend-following with a long-term moving-average gate to avoid multi-year dead zones.** Hold `MSFT` when price exceeds its 200-day average and park in `DTB3` bills otherwise, targeting the 2000–2014 lost decade. Source: section 4 profile and `docs/literature/superstar-firms-labor-share.md`. Refuted if net Sharpe fails to beat buy-and-hold or fails DSR/StepM. `data_through: 2026-12-24`.
- **Rotate between `MSFT` and `GLD` or `TLT` using medium-term momentum.** Pair Microsoft's zero-correlation cross-asset diversifiers (`GLD` +0.033, `TLT` −0.204) to dampen its 69.45% drawdown. Source: section 4 correlation profile. Refuted if net Sharpe lags equal-weight 1/N or fails StepM. `data_through: 2026-12-24`.
- **Rotate among mega-cap software, platform, and quality-dividend peers (`MSFT`, `AAPL`, `NVDA`, `QQQ`, `VGT`, `VIG`, `SPY`).** Test whether superstar-firm momentum concentrates gains while cutting dot-com and 2022 drawdowns. Source: `docs/literature/superstar-firms-labor-share.md` and `docs/literature/organization-capital-expected-returns.md`. Refuted if net Sharpe lags 1/N after costs or fails DSR. `data_through: 2026-12-24`.
- **Compare capex-heavy `MSFT` against asset-light or dividend-growth benchmarks (`VIG`, `SPY`, `IWM`).** Test whether Cooper-Gulen-Schill asset-growth penalties show up as relative underperformance during heavy capex phases. Source: `docs/literature/asset-growth-cross-section-returns.md`. Refuted if a relative-strength switch between `MSFT` and `VIG` or `IWM` fails to beat 1/N after costs. `data_through: 2026-12-24`.
