---
ticker: JNJ
written: 2026-12-24T10:40:00Z
quarter: 2026Q4
data_through: 2026-12-23
driver: ""
summary: >-
  Johnson & Johnson (JNJ) is a US healthcare company focused on Innovative Medicine and
  MedTech after spinning off Kenvue in 2023. Our store holds 65 years of clean daily bars
  from 1962 to 2026, showing low equity beta (0.53 against SPY) and heavy dividend
  compounding, though it lacks FDA recall, patent-citation and individual Form 4 feeds.
sources:
  - https://www.sec.gov/data-research/sec-markets-data/spreads-depth-individual-security
  - https://www.investor.jnj.com/
  - https://www.jnj.com/media-center/press-releases/johnson-johnson-reports-q3-2026-results
  - https://www.jnj.com/media-center/press-releases/fda-approves-talvey-and-tecvayli-for-second-line-multiple-myeloma
  - https://www.jnj.com/media-center/press-releases/johnson-johnson-announces-executive-committee-appointments-and-retirements
  - https://www.jnj.com/media-center/press-releases/johnson-johnson-provides-update-on-phase-3-librexias-stroke-study
  - https://www.jnj.com/media-center/press-releases/johnson-johnson-to-host-fourth-quarter-2026-earnings-call-january-26-2027
---

## 1. What it is

`JNJ` is the common stock of Johnson & Johnson, a New Brunswick, New Jersey healthcare company founded in 1886 (`registry/tickers/JNJ.yaml`). After spinning off its consumer health unit Kenvue in 2023, the company operates two divisions. Innovative Medicine covers oncology, immunology, neuroscience and cardiovascular drugs, while MedTech covers surgery, orthopaedics, interventional solutions and vision.

The shares trade on the New York Stock Exchange in US dollars during regular US equity hours (09:30 to 16:00 Eastern Time). Liquidity is deep. SEC market-structure data puts the quoted spread at `1.23` bps since `2013-01-01` (`registry/tickers/JNJ.yaml`, checked `2026-12-08`).

Under `open_familyoffice/costs/tax.py`, `JNJ` is a standard US domestic C-corporation equity. In a US taxable account, dividends qualify for preferential rates when holding-period rules hold, and capital gains follow short-term or long-term schedules. In a UK GIA, dividends face 15% US withholding under the US-UK treaty (0% in a SIPP, 15% in an ISA).

## 2. Who runs it

Johnson & Johnson combines the Chair and Chief Executive roles under an internal career executive, balanced by an independent Lead Director (2026 Proxy Statement DEF 14A, `https://www.investor.jnj.com/`).

- **Joaquin Duato (Chair and Chief Executive Officer):** Internal promotion with more than 40 years at the company. He took over as CEO in January 2022 and became Chair in January 2023. Earlier roles include Vice Chairman of the Executive Committee (2018–2021) and Worldwide Chairman of Pharmaceuticals (2011–2018). Under his tenure, J&J completed the 2023 Kenvue separation and bought oncology and MedTech assets. He also steered ongoing legacy talc litigation.
- **Joseph J. (Joe) Wolk (EVP, CFO and Vice Chairman):** Internal finance executive who became CFO in 2018. On `2026-12-14`, J&J named him Vice Chairman of the Executive Committee effective `2027-01-04`. He adds Global Supply Chain, Engineering, Aviation and Global Security to his CFO duties.
- **Marillyn A. Hewson (Lead Independent Director):** Former Chair and CEO of Lockheed Martin. She serves as J&J's Lead Independent Director in the 2026 proxy to oversee independent board committees.
- **December 2026 Executive Committee retirements:** On `2026-12-14`, J&J announced two executive retirements. Tim Schmid (MedTech chair) and Kathryn Wengel (Technical Operations and Risk) will step down.

**Insider filings:** Our `sec-insiders` store (`200406`) records 391 aggregate daily Form 4 entries up to `2026-12-10`, not individual officer names. Between `2026-06-12` and `2026-11-13`, officers and directors recorded zero open-market purchases and `\$73.9M` in open-market sales across seven dates, led by `\$32.2M` on `2026-08-14` and `\$16.6M` on `2026-08-07`.

**Hindsight.** Leadership records reflect how past corporate actions ended. Management tenure is a description here, never a tested trading edge.

## 3. The data

`registry/tickers/JNJ.yaml` registers eight sources: `yahoo-finance` (`JNJ`), `sec-edgar`, `sec-xbrl`, `sec-insiders` (`200406`), `index-history`, `alpha-vantage-earnings`, `sec-13f-filers` and `sec-13f-filer-sizes` (`478160104`).

- **Span and continuity:** `yahoo-finance` holds `16,354` daily bars from `1962-01-02` to `2026-12-23`. Median spacing is `1.0d` with zero gaps longer than 7 days. The longest gap is the 7-day 9/11 market closure (`2001-09-10` to `2001-09-17`).
- **Adjustments and dividend compounding:** Adjusted close rises `4,312.22x` (`\$0.059406` to `\$256.17`) while unadjusted close rises `1,146.79x` (`\$0.2234` to `\$256.17`). Reinvested dividends supply roughly 73.4% of total 65-year wealth.
- **Known faults and gaps:** `yahoo-finance` back-adjusts splits and dividends retrospectively, so unadjusted ratios require care. `sec-insiders` aggregates daily Form 4 totals without officer names. `gdelt` covers `2023Q1` to `2026Q4` only.
- **What our copy cannot show:** Our store lacks FDA clinical-trial calendars, PDUFA dates and Class I recall logs. It also lacks patent-expiration schedules, Medicare negotiation lists and talc docket filings.

## 4. How it behaves

From `scripts/ticker_profile.py JNJ` (1962-01-02 to 2026-12-23, `16,353` daily returns):

- **Return and risk:** Annual return `13.75%`, annual volatility `22.75%`, and Sharpe ratio over `DTB3` of `0.48 ± 0.12`. In 2026 through `2026-12-23`, `JNJ` gained `26.40%` (`\$202.66` to `\$256.17`) at `21.76%` annualised volatility.
- **Largest loss:** `50.67%` from `1972-11-01` to `1977-04-25`, recovering in `1,495` trading days during the Nifty Fifty unwinding and 1970s stagflation.
- **Distribution:** Skew `0.09` and kurtosis `10.36`, with fat symmetric tails (Hill tail α lower `2.98 ± 0.10`, upper `2.89 ± 0.10`).
- **Autocorrelation:** Raw lag-1 autocorrelation is `+0.038` (nearly five times the `0.008` Bartlett SE), while lag-5 (`+0.005`) and lag-21 (`-0.004`) vanish. Absolute returns cluster strongly (lag-1 `0.253`, lag-5 `0.168`, lag-21 `0.103`).
- **Calendar patterns:** Tuesdays (`+0.119% ± 0.026%`) and Wednesdays (`+0.096% ± 0.024%`) lead daily means. Mondays sit flat (`+0.002%`). By month, April (`+0.119%`), October (`+0.111%`) and November (`+0.127%`) lead, while September (`+0.010%`) and January (`+0.014%`) lag.
- **Market conditions (`VIXCLS`, `T10Y2Y`):** Calm steep-curve regimes (Condition 1, 32.1% of days) average `+0.082% ± 0.019%` at `1.025%` daily std. High-volatility regimes (Condition 4, 21.9%) drop to `+0.024% ± 0.037%` at `1.651%` daily std.
- **Benchmarks and peers:** Over `8,533` overlapping days, `JNJ` correlates `+0.480` with `SPY` at a Newey-West beta of `0.53 ± 0.02`. Correlations with `AGG` (`+0.003`), `GLD` (`+0.018`) and `BTC-USD` (`+0.056`) are near zero. In 2026, `SPY` correlation fell to `-0.015` and `TLT` flipped from `-0.175` to `+0.165`. Pharma peers stayed tight (`ABBV` `+0.552`, `MRK` `+0.525`, `AMGN` `+0.516`, `LLY` `+0.492`).
- **Extreme sessions:** Worst days reflect systemic crashes and product-safety shocks. Key drops include `1987-10-19` (`-18.35%`, Black Monday), `2002-07-19` (`-15.85%`, FDA Eprex probe) and `2018-12-14` (`-10.04%`, Reuters talc report). Other shocks include `2000-03-24` (`-9.69%`, Propulsid withdrawal) and the 1982 Tylenol slide (`-17.2%` from `1982-09-29` to `1982-10-05`).
- **Dependency graph:** No usable edge in the latest build.

## 5. What drives it

- **Government profit risk and medical innovation premium:** [Financial Health Economics](../literature/financial-health-economics.md) shows healthcare equities earn a 4% to 6% annual risk-adjusted premium. That premium compensates investors for FDA, drug-pricing and policy risk.
- **Product recalls and tort liability:** [Product Recalls](../literature/product-recall-wealth-impact.md) shows drug recalls destroy equity value beyond direct costs via brand impairment. `JNJ`'s 1982 Tylenol and 2018–2026 talc episodes illustrate this effect.
- **R&D valuation and innovation persistence:** [Misvaluing Innovation](../literature/misvaluing-innovation.md) and [R&D Stock Valuation](../literature/rd-stock-valuation.md) study intangible R&D capital. Markets underreact to persistent R&D ability and off-balance-sheet value after drawdowns.
- **Defensive traits:** [Betting Against Beta](../literature/betting-against-beta.md), [Quality Minus Junk](../literature/quality-minus-junk.md) and [Bond-Like Stocks](../literature/bond-like-stocks.md) frame `JNJ`. They cover its `0.53` beta, dividend growth and rate sensitivity.
- **Post-spinoff focus:** [Restructuring through Spinoffs](../literature/spinoff-returns.md) and [Corporate Focus Spinoffs](../literature/corporate-focus-spinoffs.md) analyse cross-industry separations like the 2023 Kenvue carve-out.

## 6. What the project knows

Five registered multi-stock strategies include `JNJ` in their ticker lists:

- `biotech-ten-pct-owner-buyers` (`candidate`) and `financial-comps-sp100` (`candidate`) both hold `JNJ` as one constituent in broader screens.
- `biotech-insider-net-buyers`, `biotech-post-jump-stabilization` and `narrative-dcf-sp100` are `rejected`.
- Broader S&P 100 value screens (`graham-defensive-count`, `graham-defensive-eight`, `graham-record-yield-momentum`) also evaluate `JNJ` via `sec-xbrl` dividend history and are `rejected`.
- No single-ticker `JNJ` strategy or dedicated `JNJ` explore draw existed prior to this research.

## 7. This quarter

### The quarter's news

Three material Q4 2026 events shaped `JNJ` through `2026-12-23`:

- **2026-10-13 (before the open, session `2026-10-13`):** Q3 2026 earnings release (`https://www.jnj.com/media-center/press-releases/johnson-johnson-reports-q3-2026-results`). Sales rose 5.9% year over year to `\$25.4B` and adjusted EPS hit `\$2.59`. Full-year 2026 guidance rose to `\$101.2B` sales and `\$11.10` adjusted EPS. However, a `\$5.5B` pre-tax talc charge cut GAAP EPS to `\$0.09`, and MedTech slowed. `JNJ` fell `-5.73%` (`-5.72%` vs `SPY`).
- **2026-12-10 (during the session, session `2026-12-10`):** FDA approved `TALVEY` with `DARZALEX FASPRO` and `TECVAYLI` monotherapy for second-line multiple myeloma (`https://www.jnj.com/media-center/press-releases/fda-approves-talvey-and-tecvayli-for-second-line-multiple-myeloma`). Broad equity weakness pulled `JNJ` down `-3.52%` (`-0.59%` vs `SPY`).
- **2026-12-14 (before the open, session `2026-12-14`):** J&J named CFO Joe Wolk Vice Chairman and announced the retirements of Tim Schmid and Kathryn Wengel (`https://www.jnj.com/media-center/press-releases/johnson-johnson-announces-executive-committee-appointments-and-retirements`). J&J also reported that its Phase 3 `LIBREXIA` Stroke trial of milvexian missed its primary endpoint (`https://www.jnj.com/media-center/press-releases/johnson-johnson-provides-update-on-phase-3-librexias-stroke-study`). `JNJ` rose `+0.41%` while `SPY` fell `-1.11%` (`+1.52%` vs `SPY`).

In `gdelt` (`scripts/ticker_news.py JNJ`), `2026Q4` covers 85 days with `2,393` mentions (`3.5` per 10,000 articles). Share rebounded from `2.5` in `2026Q2` and `3.0` in `2026Q3` though remained below `2023Q2` (`5.2`). Quarterly anger (`3.33`) and fear (`3.29`) eased from `2025Q4` (`4.25` and `4.81`), while sadness stayed steady (`7.33`). Busiest days were `2026-10-26` (99, medical-congress data), `2026-10-13` (94, Q3 earnings) and `2026-11-17` (94, pipeline and talc coverage). Other busy days were `2026-12-14` (94, leadership and `LIBREXIA` update) and `2026-12-23` (74).

### Ahead

- **2027-01-04:** Effective date for CFO Joseph Wolk's expanded role as Vice Chairman of the Executive Committee.
- **2027-01-26 (06:45 ET release, 08:30 ET call):** Q4 and full-year 2026 earnings release and 2027 guidance (`https://www.jnj.com/media-center/press-releases/johnson-johnson-to-host-fourth-quarter-2026-earnings-call-january-26-2027`).
- **2027 Q1 talc threshold check:** Final claimant verification toward the 95% threshold on the `\$5.5B` non-bankruptcy ovarian talc settlement. Up to `\$3B` of initial payouts run in 2027.

## 8. Ideas

- **Large-pharma innovation rotation:** Monthly top-2 momentum rotation across `{JNJ, LLY, MRK, ABBV, PFE}` gated by 200-day trend ([Financial Health Economics](../literature/financial-health-economics.md)). Refutation: fails to beat `1/N` pharma buy-and-hold on net Sharpe or DSR. `data_through: 2026-12-23`.
- **MedTech relative-strength rotation:** Monthly top-2 momentum rotation across `{JNJ, ABT, MDT, ISRG, TMO}` gated by 200-day trend, testing post-Kenvue MedTech leadership ([Misvaluing Innovation](../literature/misvaluing-innovation.md)). Refutation: fails to clear DSR 0.95 after costs. `data_through: 2026-12-23`.
- **Defensive equity-bond risk parity:** Monthly inverse-volatility blend of `{JNJ, TLT}` exploiting `JNJ`'s low beta and negative full-sample bond correlation ([Bond-Like Stocks](../literature/bond-like-stocks.md)). Refutation: net Sharpe trails `1/N` or DSR falls below 0.95. `data_through: 2026-12-23`.
- **Dividend-King defensive rotation:** Monthly top-2 momentum rotation across `{JNJ, KO, PG, WMT}` testing whether defensive quality leadership persists ([Quality Minus Junk](../literature/quality-minus-junk.md)). Refutation: turnover erodes net Sharpe below `1/N`. `data_through: 2026-12-23`.
- **Recall and litigation shock reversion:** Buy `JNJ` after sharp 5-day drops inside a 200-day uptrend ([Product Recalls](../literature/product-recall-wealth-impact.md)). Refutation: negative or below-benchmark net Sharpe as multi-year tort drags overwhelm short bounces. `data_through: 2026-12-23`.
- **Low-beta VIX defensive overlay:** Weekly volatility-gated `JNJ` trend filter avoiding high-volatility Condition 4 regimes ([Betting Against Beta](../literature/betting-against-beta.md)). Refutation: idle-cash drag forfeits dividend compounding and fails DSR 0.95. `data_through: 2026-12-23`.
