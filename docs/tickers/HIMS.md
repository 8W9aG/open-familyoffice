---
ticker: HIMS
written: 2027-01-02T04:55:00Z
quarter: 2027Q1
data_through: 2026-12-31
driver: ""
summary: >-
  HIMS is Hims & Hers Health, Inc., a direct-to-consumer telehealth platform listed on NYSE.
  Our daily store spans 7.3 years from its SPAC listing through 2026-12-31, showing 77.47%
  annual volatility, an 87.29% post-SPAC crash, and low 0.296 SPY correlation. Its 2026 pivot
  from compounded GLP-1s to branded pharma partnerships drove rapid revenue growth alongside
  sharp gross-margin compression.
sources:
  - https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001773751
  - https://investors.hims.com/
  - https://doi.org/10.1093/rfs/hhad019
  - https://doi.org/10.1377/hlthaff.2016.1130
  - https://doi.org/10.1093/restud/rdy038
---

## 1. What it is

`HIMS` is the Class A common stock of Hims & Hers Health, Inc. (CIK `0001773751`), a U.S. corporation headquartered in San Francisco, California. The company operates a direct-to-consumer (DTC) telehealth platform connecting cash-pay subscribers with licensed clinicians and mail-order pharmacies. Core specialties include dermatology, sexual health, mental health, and weight management.

The company began inside the Atomic venture studio in 2016. It went public on NYSE on `2021-01-21` by merging with Oaktree Acquisition Corp, a Special Purpose Acquisition Company (SPAC). Our price history begins earlier on `2019-09-13` with the SPAC's predecessor shares.

`HIMS` trades on NYSE in USD during regular U.S. market hours (09:30 to 16:00 Eastern) with active retail and institutional volume. `registry/tickers/HIMS.yaml` uses the equity venue default cost model because it sets no custom spread override. Under `open_familyoffice/tax.py`, `HIMS` is a standard U.S. C-corporation equity. U.S. taxable investors face long-term capital gains rates on holdings above one year. U.K. investors face capital gains tax and 15% U.S. dividend withholding under a valid W-8BEN if the firm ever pays dividends.

## 2. Who runs it

- **Andrew Dudum (Co-Founder, Chief Executive Officer, and Chairman of the Board).** Dudum founded Hims in 2016 inside Atomic, a venture studio he co-founded in 2013 (Hims & Hers DEF 14A). Earlier he studied at Wharton and worked at TokBox. He leads the company as CEO and Chair since inception and through the 2021 SPAC merger. No SEC enforcement action or accounting restatement appears against him in our sources.
- **Yemi Okupe (Chief Financial Officer).** Okupe joined Hims & Hers from outside in January 2022 (Hims & Hers DEF 14A). Earlier he served as Divisional CFO for UberEats and Uber's global mobility business (2019 to 2021). He also served as Divisional CFO of Braintree at PayPal and finance lead for Google Payments. No restatement or enforcement action appears against him in our sources.

Our `sec-insiders` store for CIK `1773751` holds 267 filing-date records through `2026-12-31`. In calendar year 2026, insiders logged 113 Form 4 filings. One director bought 48,400 shares (\$1,172,974) on `2026-05-26`, while insiders sold 595,079 shares (\$16,707,555), all under planned Rule 10b5-1 programs.

**Hindsight.** Judging management after `HIMS` survived the 2021–2022 SPAC bust knows the outcome in advance. Executive tenure is a description here, never an edge.

## 3. The data

`registry/tickers/HIMS.yaml` registers `yahoo-finance` (`HIMS`), `sec-edgar`, `sec-xbrl`, and `sec-insiders` (`1773751`). The `yahoo-finance` series runs from `2019-09-13` to `2026-12-31` (1,835 daily bars, 1,834 returns). Median spacing is 1.0 day with zero gaps above 7 days (the longest gap is 4 days, `2020-01-17` to `2020-01-21`).

**Survivorship:** Selecting `HIMS` in 2027 carries strong de-SPAC survivorship bias because most 2021 SPACs lost permanent capital. Single-stock backtests on `HIMS` overstate unconditional expected returns for SPAC cohorts.

Pre-merger bars (`2019-09-13` to `2021-01-20`) reflect the Oaktree Acquisition Corp SPAC trust floor near \$10 before operating-business volatility began. Our store lacks quarterly subscriber counts, monthly churn rates, customer acquisition costs, and GLP-1 versus core revenue splits. Better sources to consider (`wanted`) include quarterly subscriber metrics, FDA 503A/503B compounding notices, and short-interest series.

## 4. How it behaves

From `2019-09-13` to `2026-12-31`, `HIMS` returned 2.81% a year at 77.47% annual volatility for a Sharpe ratio of 0.38 ± 0.37 over `DTB3` (from `scripts/ticker_profile.py HIMS`). Geometric compounding lags arithmetic returns sharply because 77.47% volatility imposes roughly 30% a year of variance drag. Its worst drawdown was 87.29% from `2021-02-08` to `2022-05-11` during the post-SPAC growth sell-off, which recovered in 769 trading days.

Returns show strong right skew (0.68) and heavy tails. Kurtosis is 11.30 (normal = 3), with Hill tail exponents of 2.87 ± 0.30 (lower) and 2.60 ± 0.27 (upper). Daily return autocorrelation is flat at lag 1 (-0.000, Bartlett SE 0.023), positive at lag 5 (0.066), and negative at lag 21 (-0.040). Absolute-return autocorrelation stays high across lags 1 (0.221), 5 (0.225), and 21 (0.153), confirming persistent volatility clustering.

Calendar averages peak on Mondays (0.828% ± 0.298%) and in May (0.700% ± 0.481%), while August (-0.570% ± 0.325%) and October (-0.278% ± 0.306%) lag. Across `VIXCLS` and `T10Y2Y` regimes, Condition 2 (75.9% of days) averaged 0.201% ± 0.134% (std 4.983%), while Condition 1 (20.2% of days) averaged -0.060% ± 0.220%. High-VIX regimes hurt: Condition 3 (1.5% of days, -0.688% ± 0.567%) and Condition 4 (2.4% of days, -0.048% ± 1.106%, std 7.338%).

`HIMS` carries low broad-market correlation despite high beta. `SPY` correlation is 0.296 (beta 1.16 ± 0.17), and `AGG` correlation is 0.075 (beta 0.95 ± 0.30). `GLD` correlation is 0.092 (beta 0.38 ± 0.10), and `BTC-USD` correlation is 0.180 (beta 0.25 ± 0.04). The latest dependency-graph build reports no usable edge for `HIMS`.

## 5. What drives it

Three economic mechanisms govern `HIMS` returns:

- **De-SPAC dilution and capital-market regime.** [spac-returns-and-dilution.md](../literature/spac-returns-and-dilution.md) shows SPAC IPO investors earn high pre-merger returns while post-merger public holders suffer steep year-one losses from promote and warrant dilution. That overhang drove `HIMS`'s 87.29% post-merger drawdown before revenue scaling took over.
- **Direct-to-consumer telehealth demand expansion.** [dtc-telehealth-access-spending.md](../literature/dtc-telehealth-access-spending.md) shows 88% of DTC telehealth visits represent net-new utilization rather than in-person clinic substitution. Convenience unlocks latent consumer spending, tying `HIMS` directly to household discretionary liquidity and employment.
- **Pharmaceutical advertising elasticity and FDA regulation.** [dtc-pharma-advertising-demand.md](../literature/dtc-pharma-advertising-demand.md) estimates +0.76% own-ad revenue elasticity, -0.55% rival business stealing, and +0.20% category spillovers. In weight management, FDA 503B compounding rules and branded pharma partnerships with Novo Nordisk and Eli Lilly directly control `HIMS`'s gross margins.

## 6. What the project knows

No prior strategy, portfolio, or research draw in `registry/` used `HIMS` before this report.

## 7. This quarter

### The quarter's news

In Q4 2026, Hims & Hers released Q3 2026 earnings via Form 8-K Item 2.02 after the close on `2026-11-09` (Hims & Hers IR). `sec-edgar/1773751.jsonl` maps the filing to session close `2026-11-10T21:00:00+00:00`. Revenue rose 49% year-over-year to \$890.4 million, while gross margin fell from 74% to 57% and net income swung to a \$33.0 million loss. Management narrowed full-year 2026 revenue guidance to \$3.13–\$3.15 billion during its shift from compounded GLP-1s to branded Novo Nordisk and LillyDirect channels.

The market digested the release during the `2026-11-10` session. `scripts/ticker_news.py HIMS --event 2026-11-10` reports a -16.61% session return for `HIMS` and -16.24% excess return versus `SPY`.

For `gdelt` sentiment: Not applicable. `gdelt` has no historical mention series for `HIMS` yet.

### Ahead

Hims & Hers's Q4 and full-year 2026 earnings release falls in late February 2027, matching its historical late-February 8-K 2.02 cadence in `sec-edgar/1773751.jsonl`. Key catalysts through `2027Q2` include gross-margin stabilization under branded GLP-1 distribution, FDA rulemaking on the 503B bulks list, and U.S. marketing efficiency.

## 8. Ideas

- **Volatility-managed `HIMS` trend:** Scale `HIMS` to a 12% volatility target when its 63-day trend is positive to cut variance drag. Source: `docs/tickers/HIMS.md` (`77.47%` vol, `0.221` lag-1 abs autocorr). Refutation: net Sharpe below `0.40` or drawdown above `25%`. `data_through: 2026-12-31`.
- **Orthogonal `HIMS` and `DBA` agriculture barbell:** Pair `HIMS` with agricultural commodities (`DBA`) by inverse volatility to stay uncorrelated with equities and gold. Source: `docs/tickers/HIMS.md` and [dtc-telehealth-access-spending.md](../literature/dtc-telehealth-access-spending.md). Refutation: `Mkt-RF` above `0.20` or DSR below `0.95`. `data_through: 2026-12-31`.
- **Credit-spread-gated `HIMS` and `DBA` sleeve:** Hold `HIMS` and `DBA` only when `BAA10Y` credit spreads sit at or below their 252-day mean. Source: [spac-returns-and-dilution.md](../literature/spac-returns-and-dilution.md). Refutation: lower net Sharpe than the ungated barbell. `data_through: 2026-12-31`.
- **Market-neutral `HIMS` versus `LLY` GLP-1 spread:** Trade long-short relative momentum between `HIMS` and `LLY` to isolate GLP-1 regulatory shifts. Source: [dtc-pharma-advertising-demand.md](../literature/dtc-pharma-advertising-demand.md). Refutation: negative net Sharpe or DSR below `0.95`. `data_through: 2026-12-31`.
- **Labor-gated `HIMS` and `IEF` barbell:** Hold `HIMS` and `IEF` when 21-day `ICSA` jobless claims stay below their 126-day average. Source: [dtc-telehealth-access-spending.md](../literature/dtc-telehealth-access-spending.md). Refutation: drawdown above `15%` or DSR below `0.95`. `data_through: 2026-12-31`.
