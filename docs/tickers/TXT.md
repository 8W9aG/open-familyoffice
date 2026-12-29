---
ticker: TXT
written: 2026-12-29T09:20:00Z
quarter: 2026Q4
data_through: 2026-12-28
driver: ""
summary: >-
  Textron Inc. is an S&P 500 aerospace, defense, and industrial manufacturer that agreed in
  November 2026 to divest its Industrial segment and become a pure-play aerospace and defense
  company. Over 53.8 years of Yahoo Finance daily prices, TXT delivered 7.58% a year at 35.19%
  volatility with a 94.72% drawdown in 2007–2009 and a 1.22 equity beta. Our registered copy
  captures daily prices and SEC filings but lacks segment-level backlog, order book, and
  aircraft-delivery series.
sources:
  - https://www.sec.gov/Archives/edgar/data/217346/000021734626000006/txt-20260103.htm
  - https://www.sec.gov/Archives/edgar/data/217346/000021734626000044/txt-20261003.htm
  - https://www.sec.gov/Archives/edgar/data/217346/000021734626000043/txt-20261029.htm
  - https://www.sec.gov/Archives/edgar/data/217346/000110465926122606/tm2628414d4_8k.htm
  - https://www.sec.gov/Archives/edgar/data/217346/000110465926129345/tm2629751d1_8k.htm
  - https://www.sec.gov/Archives/edgar/data/217346/000110465926135585/tm2631393d1_8k.htm
  - https://www.sec.gov/Archives/edgar/data/217346/000110465925101558/tm2529295d1_8k.htm
  - https://www.sec.gov/Archives/edgar/data/217346/000155278124000573/e24423-txt_8k.htm
  - https://www.sec.gov/Archives/edgar/data/217346/000155278126000084/e26011_txt-def14a.htm
  - https://data.sec.gov/submissions/CIK0000217346.json
---

## 1. What it is

Textron Inc. (`TXT`, CIK `217346`) is a Delaware-incorporated aerospace, defense, and industrial manufacturer based in Providence, Rhode Island (FY2025 Form 10-K, filed 2026-02-11). It is an S&P 500 constituent and trades on the New York Stock Exchange in U.S. dollars.

Textron reported FY2025 consolidated revenue of $14.80 billion and net income of $921 million (FY2025 Form 10-K, 2026-02-11). It operated five segments: Textron Aviation (Cessna and Beechcraft), Bell (military and commercial rotorcraft, including MV-75 FLRAA), and Textron Systems. It also ran Industrial (Kautex and Textron Specialized Vehicles) and Finance. On November 18, 2026, Textron agreed to sell its Industrial segment for $1.2 billion in cash (Form 8-K, 2026-11-18). That transaction makes Textron a pure-play aerospace and defense company.

Common shares trade on the NYSE during regular hours (09:30 to 16:00 ET). Over the 252 trading days through 2026-12-28, median daily dollar volume was $132.1 million at a $82.36 close. `registry/tickers/TXT.yaml` uses default equity execution costs because we lack an SEC individual-security spread entry. Under `open_familyoffice/tax.py`, `TXT` is a U.S. domestic C-corporation stock. U.S. investors pay capital gains and qualified dividend rates. UK and Australian residents pay 15% U.S. dividend withholding under treaty plus local capital gains tax.

## 2. Who runs it

- **Lisa M. Atherton (President and CEO, Chairman-elect).** Promoted from inside, Atherton took office as President and CEO on January 4, 2026, succeeding Scott C. Donnelly (Form 8-K, 2025-10-22). On December 8, 2026, the board appointed her Chairman effective January 1, 2027 (Form 8-K, 2026-12-08). She joined Textron in 2007 and led Textron Systems as President and CEO from 2017 to January 2023. She became Bell COO in January 2023 and served as Bell President and CEO from April 2023 to January 2026 (Form 8-K, 2025-10-22). She joined the Southwest Airlines board in 2024. Public SEC filings through 2026-12-28 record no restatements or enforcement actions against her. In 2026 Form 4 filings (`data.sec.gov/submissions/CIK0000217346.json`), she exercised 7,600 options at $34.50 and sold 7,600 shares at $98.68 on February 13, 2026. On March 1, 2026, she received 27,118 award shares (2,008 shares withheld for taxes at $98.65). Our `sec-insiders` series (`217346`) tracks 257 insider-filing days through 2026-11-24.
- **David Rosenberg (EVP and CFO).** Promoted from inside, Rosenberg became CFO on March 1, 2025, succeeding retiring CFO Frank T. Connor (Form 8-K, 2024-10-23). He previously served as Vice President of Investor Relations and as CFO of Textron Aviation from 2018 through 2023. After the 2014 Beechcraft acquisition, he led integration as Vice President of Integration and Strategy (Form 8-K, 2024-10-23). Public SEC filings through 2026-12-28 record no restatements or enforcement actions against him. Form 4 filings record an equity award of 6,102 shares on March 1, 2026, with no open-market purchases or sales in 2026.
- **Scott C. Donnelly (Executive Chairman through December 31, 2026).** Hired from General Electric in June 2008 as COO, Donnelly became CEO in December 2009 and Chairman in September 2010 (2026 DEF 14A, 2026-03-05). He transitioned to Executive Chairman on January 4, 2026 (Form 8-K, 2025-10-22). Before Textron, he spent 19 years at General Electric, culminating as President and CEO of GE Aviation. On December 8, 2026, Textron announced his retirement as Executive Chairman and director effective December 31, 2026 (Form 8-K, 2026-12-08). On February 13, 2026, Form 4 filings record his exercise of 219,619 options at $49.58 and sale of 219,619 shares between $98.15 and $99.66. On March 1, 2026, he received 13,017 award shares (19,777 withheld for tax at $98.65).

**Hindsight.** Reviewing Donnelly's 16-year CEO tenure today knows that Textron survived the 2008–2009 finance crisis, wound down Textron Financial, and won the U.S. Army FLRAA program. A manager's record is a description, not an edge.

## 3. The data

`registry/tickers/TXT.yaml` registers four daily series: `yahoo-finance` (`TXT`), `sec-edgar` (`217346`), `sec-xbrl` (`217346`), and `sec-insiders` (`217346`).

- **Span and gaps:** `yahoo-finance/TXT` covers 1973-02-21 to 2026-12-28 (13,577 daily bars, 13,576 returns, median spacing 1.0 day). The series has zero gaps over 7 days. The longest gap is 7 days (2001-09-10 to 2001-09-17) from the post-9/11 NYSE closure.
- **Adjustments and timestamps:** Yahoo Finance backward-adjusts historical closes for splits and dividends. Daily bars stamp the NYSE close and become available after the close.
- **Survivorship:** `TXT` survived 53.8 years including a 94.72% crisis drawdown in 2008–2009. Evaluating a surviving single stock over half a century introduces severe survivorship bias relative to industrial peers that went bankrupt or merged.
- **What our copy cannot show:** Our store lacks segment-level revenue, operating-margin, and backlog time series (business-jet deliveries, Bell military mix, and MV-75 milestones). It also lacks quarterly earnings-surprise consensus (`alpha-vantage-earnings`), 13F ownership (`sec-13f-filers`), and SEC individual-security bid-ask spreads.

## 4. How it behaves

Over 53.8 years (1973-02-21 to 2026-12-28), `TXT` compounded at 7.58% per year with 35.19% annualized volatility, yielding a Sharpe ratio over `DTB3` of 0.26 ± 0.14 (`scripts/ticker_profile.py TXT`).

The defining feature of `TXT`'s history is extreme crisis drawdown risk paired with fat tails. Its largest peak-to-trough loss was 94.72% from 2007-12-07 to 2009-03-06, driven by credit losses in Textron Financial Corp. and the collapse of business-jet orders during the Global Financial Crisis. Recovery to the prior high took 3,380 calendar days (over nine years). Daily returns show mild positive skew (0.27) and extreme excess kurtosis (36.94 versus 3 for normal). Hill tail exponents are 2.39 ± 0.09 on the lower tail and 2.45 ± 0.09 on the upper tail, placing `TXT` near the infinite-variance boundary.

Linear return autocorrelation is near zero across lags 1 (0.003), 5 (0.004), and 21 (0.006) against a Bartlett IID standard error of 0.009. By contrast, absolute-return autocorrelation is strong at lags 1 (0.265), 5 (0.245), and 21 (0.169), confirming heavy volatility clustering. Across weekdays, Tuesday (+0.080%), Wednesday (+0.101%), and Thursday (+0.078%) show higher mean daily returns than Monday (-0.003%) and Friday (+0.007%). Across months, November (+0.138%) and July (+0.135%) are the strongest, while September (-0.059%) and August (-0.048%) are the weakest.

Across the four `VIXCLS`/`T10Y2Y` market conditions, `TXT` earns almost all of its return in Condition 1 (32.1% of days). That calm-VIX, positive-slope regime averages +0.130% ± 0.035% per day at 1.873% daily volatility. Condition 3 (inverted curve, 12.9% of days) averages -0.019% ± 0.059% per day. Condition 4 (high VIX, 21.9% of days) averages +0.034% ± 0.071% per day at 3.178% daily volatility. Against benchmarks, `TXT` shows a 0.608 correlation and 1.22 ± 0.04 Newey-West beta to `SPY`, and -0.053 correlation (-0.41 ± 0.25 beta) to `AGG`. Its correlation is 0.032 (0.07 ± 0.05 beta) to `GLD` and 0.156 (0.08 ± 0.02 beta) to `BTC-USD`. The latest dependency graph has no usable edge for `TXT` yet because it is newly onboarded.

## 5. What drives it

Four economic mechanisms drive `TXT` returns:

- **Durable-goods cyclicality:** Business jets, commercial helicopters, and specialized vehicles are long-lived capital goods. Their orders drop sharply in credit contractions and rebound in expansions. [durability-output-stock-returns.md](../literature/durability-output-stock-returns.md) documents that durable-goods producers carry higher systematic risk, higher volatility, and a countercyclical expected-return premium over nondurables and services.
- **Multi-segment complexity and information lag:** Textron mixes civil aviation, military rotorcraft, defense systems, and industrial vehicles. Investors therefore process sector news more slowly for `TXT` than for pure-play peers. [complicated-firms.md](../literature/complicated-firms.md) shows that lagged returns of single-segment peer portfolios predict multi-segment conglomerate returns.
- **Conglomerate discount and internal capital allocation:** [diversification-discount-firm-value.md](../literature/diversification-discount-firm-value.md) and [cost-of-diversity-inefficient-investment.md](../literature/cost-of-diversity-inefficient-investment.md) document a 13%–15% valuation discount in diversified firms linked to cross-subsidization across diverse divisions. Textron's November 2026 Industrial divestiture directly tests whether narrowing divisional diversity unlocks value.
- **Defense procurement and fiscal cycles:** Bell military programs (such as MV-75 FLRAA) and Textron Systems depend on Pentagon appropriations and political cycles. Relevant reviews include [government-spending-political-cycles.md](../literature/government-spending-political-cycles.md), [defense-procurement-incentives.md](../literature/defense-procurement-incentives.md), and [geopolitical-risk-defense-volatility.md](../literature/geopolitical-risk-defense-volatility.md). Compare pure-play defense primes in [LMT.md](LMT.md), [RTX.md](RTX.md), and [PPA.md](PPA.md).

## 6. What the project knows

Ten strategies in `registry/` trade `TXT` across single-asset timing, pure-play peer lead-lag, aerospace-defense rotation, and cross-asset barbells:

- `txt-defense-aviation-stack`: **candidate** (1962–2026, +8.80%/yr, Sharpe +0.292 vs. +0.376 1/N, max drawdown -81.50%).
- `txt-gld-durables-gold-barbell`: **candidate** (1974–2026, +7.02%/yr, Sharpe +0.240 vs. +0.318 1/N, max drawdown -29.01%, post-2013 OOS Sharpe +0.628 vs. +0.581).
- `txt-vol-managed-trend`: **rejected** (1974–2026, +5.07%/yr, Sharpe +0.116, max drawdown -53.70%).
- `txt-credit-spread-cycle`: **rejected** (2024–2026, -2.70%/yr, Sharpe -0.512, limited by short `BAMLH0A0HYM2` history).
- `txt-vix-curve-condition1`: **rejected** (1990–2026, +5.42%/yr, Sharpe +0.244, post-2007 OOS Sharpe +0.001).
- `txt-pureplay-peer-leadlag`: **rejected** (2005–2026, -1.53%/yr, Sharpe -0.174, max drawdown -54.73%).
- `txt-gd-business-jet-duel`: **rejected** (1962–2026, +5.67%/yr, Sharpe +0.143, max drawdown -54.13%).
- `txt-lmt-cyclical-defense-switch`: **rejected** (1962–2026, +6.50%/yr, Sharpe +0.190, max drawdown -45.96%).
- `txt-rtx-aero-conglomerate-pair`: **rejected** (1963–2026, +5.78%/yr, Sharpe +0.148, max drawdown -45.21%).
- `txt-tlt-cyclical-treasury-barbell`: **rejected** (1974–2026, +4.62%/yr, Sharpe +0.076, max drawdown -37.93%).

No prior draw targeted `TXT`. Related defense coverage exists in [LMT.md](LMT.md), [RTX.md](RTX.md), and [PPA.md](PPA.md).

## 7. This quarter

### The quarter's news

Four material filings hit `TXT` between 2026-10-01 and 2026-12-28 (`scripts/ticker_news.py TXT`):

- **2026-10-29 — Q3 2026 earnings and raised outlook (before open, session 2026-10-29):** Textron reported Q3 2026 revenue of $3.75 billion and net income of $270 million. It also raised full-year adjusted EPS and cash-flow guidance (Form 8-K and Form 10-Q, 2026-10-29). `TXT` gained +11.67% on the session (+12.05% less `SPY`).
- **2026-11-04 — $350 million senior notes issuance (accepted 15:02 ET, session 2026-11-04):** Textron issued $350 million of 5.500% Notes due March 15, 2032 (Form 8-K, 2026-11-04). `TXT` fell -1.25% (-2.91% less `SPY`).
- **2026-11-18 — Agreement to sell Industrial segment (accepted 07:44 ET, session 2026-11-18):** Textron signed a Share Purchase Agreement with Meridian Buyer LLC (Form 8-K, 2026-11-18). The buyer is an affiliate of Kingswood Capital Management. The $1.2 billion cash deal sells Kautex and Textron Specialized Vehicles. Textron expects $1.1 billion in net proceeds for R&D, capex, and 2027 share repurchases. `TXT` rose +1.42% (+1.73% less `SPY`).
- **2026-12-08 — Executive Chairman retirement and Chair succession (accepted 16:10 ET after close, session 2026-12-09):** Textron announced Scott C. Donnelly's retirement effective December 31, 2026, and Lisa M. Atherton's appointment as Chairman effective January 1, 2027 (Form 8-K, 2026-12-08). The filing also noted Corporate Controller Mark S. Bamford's planned April 2027 retirement. `TXT` gained +0.64% (+0.58% less `SPY`).

`gdelt` has no mention of `TXT` in our store, so news-volume and emotion comparisons are not available.

### Ahead

- **2027-01-01:** Lisa M. Atherton assumes the combined Chair and CEO role as the board shrinks from 11 to 10 members (Form 8-K, 2026-12-08).
- **Late January 2027:** Expected FY2026 Q4 earnings release and 2027 standalone aerospace-and-defense guidance.
- **2027 H1:** Expected closing of the $1.2 billion Industrial segment divestiture to Meridian Buyer LLC, subject to regulatory approvals (Form 8-K, 2026-11-18). Textron plans to deploy net proceeds into 2027 buybacks.
- **2027-04-02:** Planned retirement of Vice President and Corporate Controller Mark S. Bamford and transition to Robert D. Edgar (Form 8-K, 2026-12-08).

## 8. Ideas

- **Pure-play peer lead-lag (`complicated-firms.md`):** Test whether lagged monthly returns of pure-play defense and industrial benchmarks (`PPA`, `CAT`) predict `TXT` returns net of costs. Refuted if net Sharpe fails to beat `TXT` buy-and-hold or fails DSR and StepM (`data_through: 2026-12-28`).
- **Volatility-managed durable-goods trend (`durability-output-stock-returns.md`, `volatility-managed-portfolios.md`):** Test whether scaling `TXT` inversely to trailing volatility and exiting below a 200-day trend cuts the 94.72% drawdown. Refuted if net Sharpe and Sortino do not beat buy-and-hold after costs (`data_through: 2026-12-28`).
- **Macro credit-and-curve regime filter (`durability-output-stock-returns.md`, `docs/tickers/TXT.md` §4):** Test whether holding `TXT` only when high-yield spreads (`BAMLH0A0HYM2`) stay calm or `T10Y2Y` stays positive avoids recession crashes. Refuted if net risk-adjusted return fails to clear DSR and StepM (`data_through: 2026-12-28`).
- **Defense-vs-cyclical barbell rotation (`government-spending-political-cycles.md`, `LMT.md`, `RTX.md`):** Test rotating between cyclical `TXT` and defensive primes (`LMT`, `RTX`, `GD`) using momentum. Refuted if net Sharpe trails 1/N equal-weight or fails DSR (`data_through: 2026-12-28`).
- **Cross-asset safe-haven pairing (`docs/tickers/TXT.md` §4):** Test pairing high-beta `TXT` with near-zero-correlation `GLD` or `TLT` via dual-momentum switching. Refuted if the pair fails to beat 1/N and buy-and-hold after costs and multiple-testing adjustments (`data_through: 2026-12-28`).
