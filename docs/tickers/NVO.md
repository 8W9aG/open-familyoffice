---
ticker: NVO
written: 2027-01-02T11:00:00Z
quarter: 2027Q1
data_through: 2026-12-31
driver: ""
summary: >-
  The NYSE American Depositary Receipt of Novo Nordisk A/S, representing one Class B
  share traded in Copenhagen. Our store holds 11,511 daily bars from 1981-04-30 through
  2026-12-31, with 14.48% annual return, 30.26% volatility, low 0.335 SPY correlation,
  and an unrecovered 74.71% drawdown from its June 2024 peak. Adding NVO in 2027
  carries survivorship hindsight and describes history rather than proving an edge.
sources:
  - https://www.interactivebrokers.com/en/pricing/commissions-stocks.php
  - https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000353278&type=20-F
  - https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000353278&type=6-K
  - https://www.novonordisk.com/investors/financial-results.html
  - https://www.novonordisk.com/about/corporate-governance.html
  - https://www.novonordisk-us.com/media/news-archive.html
  - https://novonordiskfonden.dk/en/who-we-are/
  - https://www.irs.gov/businesses/international-businesses/denmark-tax-treaty-documents
---

## 1. What it is

`NVO` is the NYSE-listed American Depositary Receipt of Novo Nordisk A/S (`registry/tickers/NVO.yaml`). Each ADR represents one Class B ordinary share traded on Nasdaq Copenhagen under `NOVO-B` (Form 20-F, `https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000353278&type=20-F`). Novo Nordisk is a Danish pharmaceutical company specializing in diabetes, obesity, and rare endocrine and blood disorders.

**Share structure and control.** Novo Nordisk issues unlisted Class A shares and publicly traded Class B shares (`https://www.novonordisk.com/about/corporate-governance.html`). The Novo Nordisk Foundation controls the company through its wholly owned investment arm, Novo Holdings A/S (`https://novonordiskfonden.dk/en/who-we-are/`). Novo Holdings owns the Class A shares and a large block of Class B shares, securing controlling voting power.

**Business and scale.** GLP-1 medicines for diabetes and obesity drive most revenue (`https://www.novonordisk.com/investors/financial-results.html`). Full-year 2025 net sales reached DKK 309,064 million, up 10% at constant exchange rates, with DKK 127.7 billion in operating profit. For the first nine months of 2026, reported sales reached DKK 254.5 billion. Adjusted sales reached DKK 227.746 billion, up 2% at constant exchange rates. Core franchises include Ozempic, Wegovy (injectable and the 2026 oral Wegovy pill), and newly approved Glemway (CagriSema).

**Venue, hours and costs.** Regular NYSE trading runs from 09:30 to 16:00 Eastern Time. Over the last 252 bars through 2026-12-31, median daily volume reached 12.27 million ADRs, or roughly $535.0 million. Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), orders pay $0.005 per share with a $1.00 minimum. At the 2026-12-31 close of $39.70, $0.005 equals 1.26 basis points. The registry uses the default equity spread and 0.20% annual borrow fee.

**Tax (`open_familyoffice/costs/tax.py`).** Capital gains follow standard US-listed equity rules across each regime:

- **US (2026):** first in, first out, with the wash-sale rule and long-term rates after 12 months.
- **UK (2026/27):** same-day, 30-day, then Section 104 pooling, with a GBP 3,000 exemption.
- **Australia (2026-27):** first in, first out, with a 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains count as taxable income.
- **UAE (2026):** no personal tax on capital gains.
- **Dividends:** Novo Nordisk pays cash dividends in Danish kroner. Denmark withholds 27% at source, while the US-Denmark tax treaty caps portfolio withholding at 15% (`https://www.irs.gov/businesses/international-businesses/denmark-tax-treaty-documents`). Eligible holders must file a reclaim for the 12% excess or claim foreign tax credits where allowed.

## 2. Who runs it

Executive and board records below draw on Novo Nordisk Form 6-K filings and corporate governance disclosures (`https://www.novonordisk.com/about/corporate-governance.html`).

- **Maziar "Mike" Doustdar, President and Chief Executive Officer.** Doustdar took office on August 7, 2025, following an internal promotion (`https://www.novonordisk.com/about/corporate-governance.html`). He replaced long-time CEO Lars Fruergaard Jørgensen after repeated 2025 guidance cuts. Doustdar previously served as Executive Vice President of International Operations and led commercial expansion outside North America. Public filings record no restatements or enforcement actions tied to his tenure.
- **Lars Rebien Sørensen, Chair of the Board.** Shareholders elected Sørensen as Chair at an extraordinary general meeting on November 14, 2025 (`https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000353278&type=6-K`). He replaced Helge Lund after a governance dispute between the board and the Novo Nordisk Foundation over restructuring speed. Sørensen previously served as Novo Nordisk's CEO from 2000 to 2016 and chaired the Novo Nordisk Foundation. Public filings record no enforcement actions or restatements tied to his tenure.
- **Karsten Munk Knudsen and Luigi La Corte, Chief Financial Officer.** Knudsen served as CFO from 2018 through December 2026 after 27 years at Novo Nordisk. In November 2026, the company announced his departure to become CEO of the Lundbeck Foundation on January 1, 2027 (`https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000353278&type=6-K`). Novo Nordisk hired Luigi La Corte from outside as Executive Vice President and CFO. La Corte previously served as CFO of Swiss dermatology firm Galderma. Public filings record no enforcement actions or restatements tied to either executive.
- **Form 4 insider trades (`sec-insiders`).** As a foreign private issuer filing Form 20-F and Form 6-K, Novo Nordisk officers are exempt from US Section 16 Form 4 reporting. Our local `sec-insiders` store holds no Form 4 transactions for `NVO`.

**Hindsight.** Reading these leadership transitions in January 2027 knows how the 2025–2026 valuation reset unfolded. Executive history is context, never a trading edge.

## 3. The data

The primary price source is `yahoo-finance`, symbol `NVO`, holding 11,511 daily bars from 1981-04-30 through 2026-12-31 (`registry/tickers/NVO.yaml`). Three SEC datasets (`sec-edgar`, `sec-xbrl`, `sec-insiders`) link to CIK `353278`.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily USD ADR bars, adjusted for splits and dividends | No Copenhagen `NOVO-B` local prices, no ADR premium |
| `sec-edgar` | Form 20-F and 6-K filing events | Foreign private issuer cadence differs from US 10-Q/8-K |
| `sec-xbrl` | IFRS annual fundamentals as filed | Annual 20-F cadence, DKK reporting currency |
| `sec-insiders` | Form 4 insider table | Empty because foreign private issuers are exempt |

- **Gaps:** No gap exceeds 7 days. The longest runs from 2001-09-10 to 2001-09-17 during the US exchange closure.
- **Dividends and splits:** Yahoo's adjusted close accounts for historical stock splits (including the 2-for-1 split in September 2023) and Danish cash dividends.
- **ADR currency and premium blindness:** `NVO` trades in US dollars while `NOVO-B` trades in Danish kroner. Denmark pegs the krone tightly to the euro under ERM II, so USD/EUR moves translate directly into ADR returns.
- **Survivorship:** Adding `NVO` in 2027 selects a 45-year European pharmaceutical winner with full hindsight.

**What our copy cannot show, and better sources:**

- **Copenhagen ordinary share prices (`NOVO-B.CO`) and live `USDDKK` quotes** (free, high): needed to track ADR premia and European-to-US overnight transmission.
- **Weekly US GLP-1 prescription data (IQVIA / Symphony Health)** (paid, high): drives quarterly revenue surprises before earnings dates.
- **FDA PDUFA calendar and clinical trial registry timestamps** (free, high): needed to model binary readout risk systematically.

## 4. How it behaves

These figures come from `scripts/ticker_profile.py NVO` through 2026-12-31. They describe history and test no hypothesis.

- **Return and risk:** `NVO` compounded at 14.48% per year with 30.26% annualized volatility. Its Sharpe ratio over three-month Treasury bills (`DTB3`) reached 0.47 ± 0.15.
- **Largest loss:** The ADR fell 74.71% from 2024-06-25 to 2026-03-27 and remained unrecovered at 2026-12-31. It closed 2026 at $39.70, down 70.74% from its $146.91 peak close ($135.66 dividend-adjusted) and down 18.08% for full-year 2026.
- **Shape:** Daily returns show sharp negative skew (−0.76) and extreme kurtosis (19.63). Hill tail exponents are 2.65 ± 0.11 for losses and 2.81 ± 0.12 for gains, confirming heavy binary clinical and guidance left tails.
- **Autocorrelation:** Raw daily returns show tiny positive lag-1 autocorrelation (+0.018 against Bartlett SE 0.009) and flat lags 5 and 21 (+0.003 and −0.009). Absolute returns cluster at lags 1, 5, and 21 (0.172, 0.091, and 0.065).
- **Calendar:** Friday (+0.130% ± 0.038%) and Wednesday (+0.118% ± 0.040%) post the highest daily means, while Monday trails (+0.019% ± 0.043%). November (+0.138% ± 0.061%) and June (+0.130% ± 0.051%) lead the months, while September (−0.027% ± 0.059%) trails. Extremes across 17 calendar bins can occur by chance.
- **Market conditions:** `open_familyoffice/evaluation/conditions.py` classifies regimes from `VIXCLS` and `T10Y2Y`. Daily means reached +0.117% in condition 1 (std 1.69%) and +0.069% in condition 2 (std 2.08%). Condition 3 averaged +0.051% (std 1.73%), and condition 4 averaged +0.049% (std 1.89%).
- **Benchmarks:** Correlation with `SPY` is only 0.335 with a Newey-West beta of 0.55 ± 0.02 across 8,538 days. Correlations are 0.049 with `AGG` (beta 0.29 ± 0.11), 0.114 with `GLD` (beta 0.19 ± 0.03), and 0.123 with `BTC-USD` (beta 0.07 ± 0.01).
- **Dependency graph:** The latest build contains no edge for `NVO` because it joins the registry in this PR.

**The largest recent moves.** Binary clinical readouts and guidance resets drove `NVO`'s sharpest post-2024 sessions.

| Date | NVO | Context at the time |
| --- | ---: | --- |
| 2025-07-29 | −21.83% | Second FY2025 guidance cut and CEO transition announcement |
| 2024-12-20 | −17.83% | REDEFINE 1 CagriSema Phase 3 weight-loss readout missed 25% market expectation |
| 2026-02-23 | −16.43% | REDEFINE 4 head-to-head trial failed non-inferiority versus Eli Lilly's tirzepatide |
| 2026-02-03 | −14.64% | Cautious FY2026 guidance citing pricing pressure and regional patent expiries |

## 5. What drives it

- **R&D economics, rebates, and patent cliffs:** [Economics of the Pharmaceutical Industry](../literature/pharmaceutical-industry-economics.md) links drugmaker cash flows to monopoly pricing, rebates, and generic erosion. [R&D Costs](../literature/pharma-rd-costs-dimasi.md) and [Generic Entry and Competition](../literature/pharma-generic-entry-competition.md) show why losing clinical leadership or facing regional patent expiry compresses multiples rapidly.
- **Clinical trial attrition and binary readouts:** [Clinical Trial Success Rates](../literature/clinical-trial-success-rates.md) documents low Phase-to-approval probabilities across drug classes. Head-to-head obesity trials against `LLY` (tirzepatide and retatrutide) turn single trial readouts into 15%–20% gap events.
- **Industrial foundation governance:** [Foundation Ownership and Financial Performance](../literature/foundation-ownership-performance.md) studies Danish foundation-controlled firms. These firms match or beat investor-owned peers without hostile-takeover discipline. Novo Holdings' late-2025 board overhaul shows foundation control still acts fast during strategic stumbles.
- **Pipeline M&A and antitrust:** [Killer Acquisitions](../literature/killer-acquisitions-pharma.md) explains why regulators scrutinize incumbent drugmaker acquisitions for pipeline overlap and market power.
- **Cross-listing and currency translation:** [Foreign Firms and US Cross-Listing](../literature/foreign-firms-us-cross-listing.md) covers ADR valuation and liquidity. Because Denmark pegs DKK to EUR, USD/EUR shifts (`DEXUSEU`) directly move `NVO`'s dollar price alongside European healthcare multiples.

## 6. What the project knows

`NVO` joins the registry in this PR, so no earlier research draw, strategy, or portfolio used `NVO` before `2027-01-02`. This PR adds and backtests ten orthogonal strategies targeting `NVO` in `registry/strategies/nvo-*.yaml` and `backtests/nvo-*.json`.

## 7. This quarter

### The quarter's news

Q4 2026 (`2026-10-01` through `2026-12-31`) saw `NVO` rise 4.72% from $37.91 to $39.70 as regulatory approvals offset clinical and governance overhang. Session returns below come from `scripts/ticker_news.py NVO`.

- **2026-11-04 (before NYSE open, session 2026-11-04: +4.95%, +3.30% vs `SPY`):** Novo Nordisk reported 9M and Q3 2026 results (`https://www.novonordisk.com/investors/financial-results.html`). Q3 adjusted sales rose 4% at constant exchange rates to DKK 79.195 billion, and adjusted operating profit rose 27% to DKK 31.720 billion. Management raised full-year 2026 adjusted sales and operating profit growth guidance to −2% to +2% at constant exchange rates.
- **2026-11-17 (before NYSE open, session 2026-11-17: −2.16%, −1.15% vs `SPY`):** The US FDA approved Sogroya as the first once-weekly growth hormone for children with Turner Syndrome (`https://www.novonordisk-us.com/media/news-archive.html`). Shares dipped modestly with broader healthcare.
- **2026-12-02 (before NYSE open, session 2026-12-02: +1.05%, +1.08% vs `SPY`):** The US FDA approved the higher 25 mg dose of the oral Ozempic pill (`https://www.novonordisk-us.com/media/news-archive.html`). The approval covers adults with type 2 diabetes.
- **2026-12-17 and 2026-12-18 (2026-12-17: +1.51%, −1.79% vs `SPY`, 2026-12-18: −4.28%, −5.75% vs `SPY`):** The US FDA approved Glemway (CagriSema) on December 17 (`https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000353278&type=6-K`). Glemway is the first dual GLP-1 and amylin obesity combination. Shares rallied slightly on the announcement day and sold off 4.28% the next session on competitive pricing concerns.
- **GDELT sentiment:** `scripts/ticker_news.py NVO` reports no `gdelt` mentions yet because `NVO` joins the registry in this PR.

### Ahead

- **US Glemway launch (January 2027):** Commercial rollout of Glemway tests whether dual-peptide efficacy can recapture obesity prescription share from `LLY` (`https://www.novonordisk-us.com/media/news-archive.html`).
- **Full-year 2026 earnings and 2027 outlook (2027-02-03):** Novo Nordisk releases full-year 2026 results and initial 2027 guidance on February 3, 2027 (`https://www.novonordisk.com/investors/financial-results.html`).
- **CFO transition (Q1 2027):** New CFO Luigi La Corte takes over financial guidance and capital allocation following Karsten Munk Knudsen's departure (`https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000353278&type=6-K`).
- **Pricing and international patent erosion:** US pricing negotiations and generic semaglutide entry in international markets remain key margin risks across 2027 (`https://www.novonordisk.com/investors/financial-results.html`).

## 8. Ideas

- **Financial-conditions-gated trend on `NVO`:** Use the Chicago Fed National Financial Conditions Index (`NFCI`) alongside `NVO` trailing momentum and volatility targeting. *Source:* Lakdawalla (2018) and Moreira and Muir (2017). *Refutation test:* Fails if net Sharpe falls below buy-and-hold `NVO` or fails deflated Sharpe and out-of-sample tests. `data_through: 2026-12-31`.
- **USD/EUR currency-gated trend on `NVO`:** Gate `NVO` trend exposure on `DEXUSEU` strength because DKK tracks EUR under ERM II. *Source:* `docs/literature/foreign-firms-us-cross-listing.md`. *Refutation test:* Fails if currency gating lowers net Sharpe or fails to cut maximum drawdown versus buy-and-hold `NVO`. `data_through: 2026-12-31`.
- **Municipal-bond (`MUB`) or floating-rate loan (`BKLN`) defensive barbell with `NVO`:** Pair `NVO`'s low-beta growth profile (0.335 `SPY` correlation) with `MUB` or `BKLN` using inverse-volatility weights and trend gating. *Source:* Moreira and Muir (2017) and Thomsen and Rose (2004). *Refutation test:* Fails if the barbell fails to beat equal-weight buy-and-hold or exceeds 0.30 correlation to existing flagships. `data_through: 2026-12-31`.
- **Market-neutral pharmaceutical relative-value spreads (`NVO` vs `JNJ`, `PFE`, `EWL`, or `EDEN`):** Rank `NVO` against large-cap pharma or European country peers on trailing momentum with volatility-scaled long-short weights. *Source:* Lakdawalla (2018) and Cunningham, Ederer, and Ma (2021). *Refutation test:* Fails if net Sharpe over cash drops below 0.35 or loses money out of sample. `data_through: 2026-12-31`.
