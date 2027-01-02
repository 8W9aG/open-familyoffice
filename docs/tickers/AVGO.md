---
ticker: AVGO
written: 2027-01-02T02:30:00Z
quarter: 2027Q1
data_through: 2026-12-31
driver: ""
summary: >-
  AVGO is Broadcom Inc., a fabless semiconductor designer and enterprise infrastructure
  software company listed on NASDAQ. Our daily store covers 17.4 years of split-adjusted
  prices, SEC filings, and insider trades, showing strong compounding alongside 38.62%
  volatility and a 1.40 SPY beta. Its near-zero correlation with gold and Treasuries makes
  it a natural candidate for volatility-scaled and macro-gated barbells.
sources:
  - https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001730168
  - https://investors.broadcom.com/
  - https://www.sec.gov/litigation/litreleases/2008/lr20574.htm
  - https://doi.org/10.1111/jofi.12059
  - https://doi.org/10.1287/mnsc.1060.0511
  - https://doi.org/10.1287/isre.1090.0250
---

## 1. What it is

`AVGO` is the common stock of Broadcom Inc. (CIK `0001730168`), a U.S. corporation headquartered in Palo Alto, California. The company operates two main segments: semiconductor solutions and infrastructure software. Its semiconductor business designs custom AI accelerators (XPUs), high-speed Ethernet switches, optical interconnects, and wireless components on a fabless model. Its software business sells enterprise virtualization, mainframe, and cybersecurity products led by VMware Cloud Foundation.

The modern company began as Avago Technologies, a 2005 private-equity carve-out of Agilent's semiconductor unit, which listed on NASDAQ under `AVGO` in August 2009. Avago acquired the original Broadcom Corporation in 2016 and adopted its name. It later acquired Brocade (2017), CA Technologies (2018), Symantec's enterprise security unit (2019), and VMware (2023).

`AVGO` trades on NASDAQ in USD during regular U.S. market hours (09:30 to 16:00 Eastern) with high institutional liquidity. `registry/tickers/AVGO.yaml` records an effective spread estimate of 9.13 bps since 2013-01-01. Under `open_familyoffice/tax.py`, `AVGO` is a standard U.S. C-corporation equity. U.S. taxable investors face long-term capital gains rates on holdings over one year and qualified dividend treatment. U.K. investors face capital gains tax and U.S. dividend withholding (15% under the U.S.-U.K. treaty with a valid W-8BEN).

## 2. Who runs it

- **Hock Tan (President and Chief Executive Officer).** Tan became CEO in March 2006 when Silver Lake recruited him from outside to lead Avago Technologies (Broadcom DEF 14A). Earlier he served as VP of Finance at Commodore International. He then rose to CEO of Integrated Circuit Systems (1999 to 2005) and sold it to Integrated Device Technology in 2005. Under Tan, Avago completed its 2009 IPO and executed the serial acquisitions that built modern Broadcom. Our `sec-insiders` store records heavy net selling by Broadcom officers and directors in 2026 rather than open-market buying.
- **Kirsten Spears (Chief Financial Officer and Chief Accounting Officer).** Spears became CFO and CAO in December 2020 through internal promotion (Broadcom DEF 14A). She previously held senior finance and accounting roles at LSI Corporation, joining Avago as corporate controller after the 2014 LSI acquisition. No restatement or enforcement action appears against her in our sources.
- **Henry Samueli (Chairman of the Board).** Samueli co-founded the original Broadcom Corporation in 1991 and served as its CTO. He joined the merged board in 2016 and became Chair in December 2018 (Broadcom DEF 14A). In May 2008, the SEC and DOJ charged Samueli and other Broadcom executives over 1998–2003 stock-options backdating (SEC Litigation Release 20574). A federal judge dismissed the criminal charges in December 2009 for prosecutorial misconduct, and the civil case ended in 2010.

Our `sec-insiders` copy for CIK `1730168` covers 263 filing-date records through `2026-12-31`. In calendar year 2026, insiders logged 38 Form 4 filings totaling 1,000 shares bought (\$373,570, one director on `2026-06-15`) and 2,679,324 shares sold (\$935,287,662). Three planned Rule 10b5-1 director sales of roughly \$250 million each (`2026-03-28`, `2026-06-26`, and `2026-09-25`) accounted for \$750 million of the total.

**Hindsight.** Reviewing Tan's 20-year record today knows how each acquisition turned out. Management quality is a description here, never a trading edge.

## 3. The data

`registry/tickers/AVGO.yaml` registers `yahoo-finance` (`AVGO`), `sec-edgar`, `sec-xbrl`, and `sec-insiders` (`1730168`), `index-history`, `alpha-vantage-earnings`, `alpha-vantage-listing-fees`, and `sec-13f-filers` / `sec-13f-filer-sizes` across three historical CUSIPs (`Y0486S104`, `Y09827109`, `11135F101`). The `yahoo-finance` series runs from `2009-08-06` to `2026-12-31` (4,378 daily bars, 4,377 returns). Median spacing is 1.0 day with zero gaps above 7 days (the longest gap is 5 days during Hurricane Sandy, `2012-10-26` to `2012-10-31`).

**Survivorship:** Selecting `AVGO` in 2027 carries acute survivorship bias because Broadcom became a trillion-dollar AI winner. Every backtest on `AVGO` alone overstates unconditional single-stock expected returns.

Our `yahoo-finance` bars reflect split- and dividend-adjusted closes, including the 10-for-1 stock split in July 2024. The store lacks intraday order-book depth, customer-level XPU backlog, hyperscaler capex guidance tables, and VMware renewal-rate disclosures. Better sources to consider (`wanted`) include quarterly segment revenue breakdowns, hyperscaler capital expenditure forecasts, and options implied-volatility surfaces.

## 4. How it behaves

From `2009-08-06` to `2026-12-31`, `AVGO` delivered a 39.83% annual return with 38.62% annual volatility and a Sharpe ratio of 1.02 ± 0.24 over `DTB3` (from `scripts/ticker_profile.py AVGO`). Its worst drawdown was 48.30% from `2020-02-12` to `2020-03-18` during the COVID-19 liquidity shock, which recovered in 110 trading days. Returns show mild positive skew (0.23) and heavy tails. Kurtosis is 11.03 (normal = 3), with Hill tail exponents of 2.93 ± 0.20 (lower) and 2.81 ± 0.19 (upper).

Daily return autocorrelation at lag 1 is -0.043 (nearly three standard errors below zero at Bartlett SE 0.015), indicating mild short-term mean reversion. Lags 5 (-0.008) and 21 (0.006) are noise. Absolute-return autocorrelation is strong across lags 1 (0.178), 5 (0.132), and 21 (0.060), confirming pronounced volatility clustering. Calendar averages peak on Wednesdays (0.275% ± 0.081%) and in December (0.408% ± 0.145%) and May (0.364% ± 0.126%), matching Broadcom's fiscal Q4 and Q2 earnings months.

Across `VIXCLS` and `T10Y2Y` market conditions, `AVGO` earned positive daily means in calm regimes. Condition 1 (49.4% of days) averaged 0.210% ± 0.043% (std 2.011%), and Condition 2 (43.5% of days) averaged 0.164% ± 0.058% (std 2.553%). High-VIX regimes hurt sharply: Condition 3 (0.8% of days, -1.021% ± 0.672%, std 3.917%) and Condition 4 (6.3% of days, -0.061% ± 0.235%, std 3.916%).

`AVGO` carries high equity beta and near-zero safe-haven correlation. `SPY` correlation is 0.620 (beta 1.40 ± 0.03), and `AGG` correlation is 0.016 (beta 0.13 ± 0.27). `GLD` correlation is 0.045 (beta 0.10 ± 0.05), and `BTC-USD` correlation is 0.183 (beta 0.12 ± 0.02 across 2,880 days). The latest dependency-graph build reports no usable edge for `AVGO`.

## 5. What drives it

Four economic mechanisms govern `AVGO` returns:

- **Hyperscaler custom silicon (XPU) demand and customer concentration.** Broadcom co-designs custom AI accelerators and networking switches for a small set of frontier cloud buyers. [customer-base-concentration.md](../literature/customer-base-concentration.md) shows concentrated customer bases raise operating efficiency and asset turnover. [customer-concentration-cost-of-equity.md](../literature/customer-concentration-cost-of-equity.md) shows high buyer concentration raises equity financing risk and crash exposure if a major buyer switches.
- **Fabless specialization.** Broadcom relies on external foundries for leading-edge wafer fabrication. [semiconductor-firm-boundaries.md](../literature/semiconductor-firm-boundaries.md) explains how specialized design firms outperform integrated manufacturers on modular design tasks while avoiding fabrication capex drag. [semiconductor-learning-spillovers.md](../literature/semiconductor-learning-spillovers.md) and [chip-war.md](../literature/chip-war.md) document the foundry concentration and geopolitical supply-chain risks this model creates.
- **Serial M&A and technological synergy.** Broadcom's history rests on leveraged acquisitions. [corporate-innovations-ma.md](../literature/corporate-innovations-ma.md) shows technological overlap drives merger pairing and post-merger innovation, while product-market overlap invites regulatory friction. [serial-acquirers-returns.md](../literature/serial-acquirers-returns.md) documents that public-target acquirers often face negative announcement returns.
- **Cross-business IT integration.** Broadcom's software pillar (CA, Symantec, VMware) stabilizes cash flows during chip downcycles. [it-integration-ma-value.md](../literature/it-integration-ma-value.md) shows acquirers with strong cross-business IT integration earn higher long-run operating gains in complementary cross-industry deals.

## 6. What the project knows

Eight existing multi-ticker strategies in `registry/strategies/` include `AVGO` in their universes:

- `amd-semi-tech-leaders-rotation` (`candidate`)
- `asml-wafer-capex-rotation` (`candidate`)
- `financial-comps-sp100` (`candidate`)
- `qcom-fabless-patent-leaders` (`candidate`)
- `sndk-mu-earnings-diffusion` (`rejected`)
- `sndk-semi-vol-managed-trend` (`candidate`)
- `tsm-silicon-stack-winner-take-all` (`candidate`)
- `tssi-ai-rack-infra-stack` (`candidate`)

No prior standalone `avgo-*` strategy family or `AVGO` research draw exists in `registry/draws/` before this report.

## 7. This quarter

### The quarter's news

In Q4 2026, Broadcom released Q4 and full-year FY2026 earnings via Form 8-K Item 2.02 after the close on `2026-12-09` (`sec-edgar/1730168.jsonl`, Broadcom IR). The filing maps to session close `2026-12-10T21:00:00+00:00`. Q4 revenue reached a record \$35.44 billion (+97% YoY). AI semiconductor revenue hit \$22.3 billion (+245% YoY), and software revenue reached \$8.9 billion (+28% YoY). Broadcom also raised its quarterly dividend 11% to \$0.72, authorized a \$20 billion buyback, and lifted FY2027 AI revenue guidance to \$125 billion.

The market digested the release during the `2026-12-10` session. `scripts/ticker_news.py AVGO --event 2026-12-10` reports a +1.99% session return for `AVGO` and +4.92% excess return versus `SPY`.

In `gdelt` (92 days covered in `2026Q4`), `AVGO` reached 9,620 mentions and a 11.4 share per 10,000 articles of `_all`. Both figures are series highs since `2023Q1` (up from 6,524 mentions and 7.3 share in `2026Q3`). Quarterly emotions peaked on fear (4.54 words per 1,000) and sadness (8.81) while joy fell to a series low (0.17). `2027Q1` contains only one day so far (`2027-01-01`, 35 mentions, 5.5 share), which is too thin to interpret.

### Ahead

Broadcom's Q1 FY2027 earnings release falls in early March 2027, matching its historical 8-K 2.02 cadence in `sec-edgar/1730168.jsonl`. The next quarterly dividend ex-date and ongoing \$20 billion buyback execution also run through `2027Q2`. Key forward catalysts include scaling to four custom XPU customers in FY2027, Tomahawk 6 switch ramps, and VMware Cloud Foundation renewals.

## 8. Ideas

- **Inverse-volatility `AVGO` and `GLD` barbell:** Combine `AVGO` with `GLD` using trailing volatility weights to cut `SPY` beta. Source: `docs/tickers/AVGO.md` (`0.045` `GLD` correlation, `1.40` `SPY` beta). Refutation: out-of-sample Sharpe below `0.50` or `Mkt-RF` above `0.40`. `data_through: 2026-12-31`.
- **Dollar-regime `AVGO` and `GLD` rotation:** Hold `AVGO` and `GLD` when `DTWEXBGS` falls, and shift to bills when it rises. Source: `docs/tickers/AVGO.md`. Refutation: no net improvement over static inverse-volatility weights. `data_through: 2026-12-31`.
- **VIX-gated `AVGO` and safe-haven shield:** Hold `AVGO` only during calm VIX regimes, and exit to bills when `VIXCLS` spikes. Source: `docs/tickers/AVGO.md` (Condition 3 mean `-1.021%/day`). Refutation: net Sharpe lower than the unconditional barbell. `data_through: 2026-12-31`.
- **Market-neutral `AVGO` versus `SMH` fabless spread:** Trade long `AVGO` against short `SMH` to isolate custom-silicon alpha from sector beta. Source: [semiconductor-firm-boundaries.md](../literature/semiconductor-firm-boundaries.md) and [it-integration-ma-value.md](../literature/it-integration-ma-value.md). Refutation: negative net Sharpe or unstable `Mkt-RF` loading. `data_through: 2026-12-31`.
- **All-weather `AVGO`, `GLD`, and `GOVT` risk parity:** Weight `AVGO`, `GLD`, and `GOVT` inversely by realized volatility for a low-beta sleeve. Source: `docs/tickers/AVGO.md` (`0.016` `AGG` and `0.045` `GLD` correlations). Refutation: drawdown above `20%` or net Sharpe below `0.60`. `data_through: 2026-12-31`.
