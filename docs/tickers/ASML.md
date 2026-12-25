---
ticker: ASML
written: 2026-12-24T12:48:00Z
quarter: 2026Q4
data_through: 2026-12-23
driver: ""
summary: >-
  ASML Holding N.V. is the sole commercial supplier of extreme ultraviolet lithography systems
  for leading-edge semiconductor fabrication. Over 31.8 years on NASDAQ, the shares compounded at
  23.32% per year with 48.19% volatility and a 90.00% dot-com drawdown.
sources:
  - https://www.asml.com/en/investors/shares
  - https://www.asml.com/en/company/governance/board-of-management
  - https://www.asml.com/en/company/governance/supervisory-board
  - https://www.asml.com/en/investors/financial-results/q3-2026
  - https://www.asml.com/en/investors/financial-calendar
  - https://www.asml.com/en/investors/shares/dividend
  - https://www.sec.gov/edgar/browse/?CIK=0000937966
  - https://www.techpowerup.com/
  - https://www.euronext.com/
---

# ASML — ASML Holding

## 1. What it is

ASML Holding N.V. is a Dutch semiconductor equipment manufacturer headquartered in Veldhoven, Netherlands. The company holds a global monopoly in extreme ultraviolet (EUV) lithography systems and leads deep ultraviolet (DUV) immersion lithography.

Its U.S. shares trade on NASDAQ as New York Registry Shares under `ASML` rather than as standard American Depositary Receipts. Its primary ordinary-share listing trades on Euronext Amsterdam under `ASML` in euros.

U.S. regular trading runs 09:30 to 16:00 Eastern Time with deep institutional liquidity. Transaction costs stay tight for a single equity, though large moves around European open create overnight gaps.

Under `open_familyoffice/costs/tax.py`, U.S. investors treat capital gains as short-term or long-term equity gains. Dividends from a Dutch issuer face Dutch statutory dividend withholding tax (15%), which U.S. and U.K. treaties normally credit against domestic tax.

## 2. Who runs it

ASML uses a two-tier Dutch corporate governance structure with a Board of Management and an independent Supervisory Board.

- **Christophe Fouquet (President and Chief Executive Officer).** Fouquet became CEO in April 2024, promoted from within to succeed Peter Wennink and Martin van den Brink. He joined ASML in 2008, led the Applications and EUV business lines, and previously worked at KLA-Tencor (2003–2008) and Applied Materials (1997–2001).
- **Roger Dassen (Executive Vice President and Chief Financial Officer).** Dassen joined ASML as CFO in June 2018 from outside the company. He previously served as Global Vice Chair of Deloitte and CEO of Deloitte Netherlands, and stood for a four-year reappointment at the April 2026 AGM.
- **Nils Andersen (Chair of the Supervisory Board).** Andersen became Chair in April 2023 after joining the Supervisory Board in 2015. He previously served as CEO of A.P. Moller-Maersk (2007–2016) and Carlsberg (2001–2007) and chaired AkzoNobel (2018–2023) and Unilever.
- **Marco Pieters (Chief Technology Officer).** ASML appointed Pieters to the expanded Board of Management as CTO ahead of the April 2026 AGM.

**Hindsight.** Knowing that Fouquet scaled EUV and Dassen navigated the 2020–2026 chip cycle describes their tenure rather than proving a future edge.

As a Dutch foreign private issuer filing Form 20-F and Form 6-K (SEC CIK `0000937966`), ASML officers are exempt from U.S. Section 16(a) Form 4 filings. Our `sec-insiders` store therefore holds no Form 4 insider transactions for ASML through `2026-12-23`.

## 3. The data

`registry/tickers/ASML.yaml` registers `yahoo-finance` (`ASML`), `sec-edgar` (`937966`), `sec-xbrl` (`937966`), and `sec-insiders` (`937966`), plus `wikipedia` (`ASML Holding`).

- **Price history:** `yahoo-finance/ASML` spans `1995-03-15` through `2026-12-23` (7,998 daily bars, 7,997 returns). Median spacing is 1.0 day with zero gaps over 7 days (longest gap 7 days from `2001-09-10` to `2001-09-17`).
- **Splits and dividends:** `Close` rose 498.28x (`$2.7394` to `$1,365.01`) while `Adj Close` rose 776.70x (`$1.757439` to `$1,365.01`). Reinvested dividends added roughly 35.8% of cumulative wealth, far less than in mature consumer staples.
- **Known gaps:** Our copy lacks Euronext Amsterdam EUR intraday bars, quarterly net-bookings backlog figures, and Netherlands AFM insider-transaction notifications. Adding quarterly bookings and Euronext EUR quotes would sharpen FX and cycle tests.

**Survivorship:** Selecting ASML in 2026 selects the sole surviving EUV winner after Nikon and Canon exited leading-edge lithography. Historical backtests overstate the ex-ante expected return of a 1995 equipment buyer.

## 4. How it behaves

Over `1995-03-15` to `2026-12-23`, `ASML` delivered a 23.32% annual return with 48.19% annual volatility and a 0.62 ± 0.18 Sharpe ratio over `DTB3`.

The largest loss reached 90.00% from `2000-03-03` to `2002-10-07` during the dot-com semiconductor bust. Recovery took 3,461 trading days, nearly a decade.

Daily returns show positive skew (0.24) and heavy tails (kurtosis 7.96, lower Hill α 2.80 ± 0.14, upper Hill α 2.59 ± 0.13). Lag-1 raw autocorrelation sits at -0.018 (Bartlett SE 0.011), while absolute returns cluster strongly (lag 1: 0.233, lag 5: 0.237, lag 21: 0.176).

Across calendar months, January averaged +0.433% per day (SE 0.132%) while August (-0.111%) and September (-0.136%) lagged. Across `VIXCLS`/`T10Y2Y` regimes, calm steep markets (Condition 1, 36.4% of days) averaged +0.158% per day with 2.462% volatility. Stressed steep markets (Condition 4) averaged +0.097% with 4.185% volatility.

`ASML` carries a high market beta of 1.51 ± 0.05 to `SPY` (correlation 0.594) and near-zero correlation to `AGG` (0.013). In 2026 through `2026-12-23`, `ASML` gained +28.37% (`$1,069.86` to `$1,365.01`) at 50.67% volatility.

Peer correlations tightened sharply in 2026 relative to full-sample history: `EWN` rose from +0.589 to +0.878, `LRCX` from +0.647 to +0.873, and `AMAT` from +0.674 to +0.843. Meanwhile, `MCHI` correlation fell from +0.457 to +0.373 as export restrictions decoupled ASML from Chinese equities.

The latest dependency graph build contains no usable edge for `ASML`.

## 5. What drives it

- **Customer concentration and supply-chain momentum:** A handful of leading foundries and memory makers drive most EUV and DUV orders. [Economic Links and Predictable Returns](../literature/economic-links-predictable-returns.md) and [Customer-Base Concentration](../literature/customer-base-concentration.md) link customer shocks to supplier predictability.
- **Capital-equipment bullwhip cycles:** Multi-quarter lead times and shortage gaming amplify downstream chip swings into severe upstream order cycles. [Information Distortion in a Supply Chain: The Bullwhip Effect](../literature/supply-chain-bullwhip-effect.md) and [Capital Investments and Stock Returns](../literature/capital-investments-stock-returns.md) frame these boom-bust regimes.
- **Geopolitical export controls:** U.S. and Dutch licensing rules directly govern ASML's China revenue and servicing access. [Measuring Geopolitical Risk](../literature/measuring-geopolitical-risk.md) and [Chip War](../literature/chip-war.md) document how geopolitical shocks depress fixed investment and equity multiples.
- **Monopoly barriers and R&D scale:** EUV optics require multi-decade R&D spending that deters entry. [Industry Concentration and Average Stock Returns](../literature/industry-concentration-returns.md), [Semiconductor Learning Spillovers](../literature/semiconductor-learning-spillovers.md), and [R&D and Stock Valuation](../literature/rd-stock-valuation.md) analyze how market power and R&D shape returns.
- **Cross-listing and euro exposure:** ASML reports in euros while trading on NASDAQ in dollars. [Location of Trade and Twin Stocks](../literature/location-of-trade-twin-stocks.md) and [Multinational FX Exposure](../literature/multinational-fx-exposure.md) examine home-market and currency linkages.

## 6. What the project knows

`ASML` is newly registered in this cycle, so no prior draw in `registry/draws/` targeted it before `2026-12-23`.

Earlier semiconductor deep dives on `SOXX`, `MU`, `AMD`, `STX`, and `WDC` showed that trend and peer-rotation strategies survive multiple-testing hurdles better than short-horizon dip-buying rules. Ten dedicated ASML strategies (`asml-equipment-triopoly-rotation`, `asml-foundry-customer-lead`, `asml-wafer-capex-rotation`, `asml-soxx-dispersion-switch`, `asml-ewn-dutch-location-switch`, `asml-euro-fx-regime`, `asml-china-decoupling-regime`, `asml-vix-capex-vol-target`, `asml-rate-regime-growth-filter`, and `asml-bullwhip-dip-reversion`) test these mechanisms directly.

## 7. This quarter

### The quarter's news

- **2026-10-14 (before U.S. open, session `2026-10-14`):** ASML reported Q3 2026 net sales of EUR 11.7 billion and net income of EUR 5.0 billion. Gross margin reached 57.5% on 121 shipped systems. Management guided Q4 sales to EUR 14.2–15.2 billion and full-year 2026 sales to EUR 44–45 billion, yet shares fell -3.94% (-2.86% less `SPY`).
- **2026-10-27 (ex-dividend session `2026-10-27`):** NASDAQ New York Registry Shares traded ex-dividend for the Q3 2026 interim dividend announced on `2026-10-14`, gaining +2.94% (+2.38% less `SPY`).
- **2026-12-18 to 2026-12-22 (sessions `2026-12-18`, `2026-12-21`, `2026-12-22`):** U.S. lawmakers passed the MATCH Act tightening extraterritorial export controls on DUV immersion tools and China servicing. ASML warned of supply-chain disruption while Dutch and EU officials pushed back. `ASML` moved +2.74% (+1.27% less `SPY`) on `2026-12-18`, -1.80% (-2.37% less `SPY`) on `2026-12-21`, and -4.16% (-3.78% less `SPY`) on `2026-12-22`.

| Session | Return | Less SPY |
| --- | ---: | ---: |
| 2026-10-14 | -3.94% | -2.86% |
| 2026-10-27 | +2.94% | +2.38% |
| 2026-12-18 | +2.74% | +1.27% |
| 2026-12-21 | -1.80% | -2.37% |
| 2026-12-22 | -4.16% | -3.78% |
| 2026-12-23 | +1.11% | +0.32% |

Our `gdelt` store has no mentions for `ASML` yet because the ticker was newly registered in `2026Q4`.

### Ahead

- **2027-01-27:** Scheduled release of Q4 and full-year 2026 financial results, including 2027 gross margin guidance and High-NA EUV shipment updates.
- **2027Q1 export-control implementation:** U.S. Commerce Department rulemaking under the MATCH Act and Dutch government licensing negotiations remain primary catalysts for ASML's China servicing revenue.
- **2027 DUV capacity ramp:** Management plans a 30% capacity expansion for DUV immersion systems in 2027 to serve non-restricted AI and logic demand.

## 8. Ideas

- **Wafer-fab equipment triopoly rotation:** Rotate monthly into the top two momentum leaders among `ASML`, `AMAT`, and `LRCX` when trend is positive. Source: [Capital Investments and Stock Returns](../literature/capital-investments-stock-returns.md). Refutation test: deflated Sharpe ratio below 0.95 or lower Sharpe than equal-weight `1/N`. `data_through: 2026-12-23`.
- **Foundry-customer momentum lead:** Hold `ASML` weekly only when `NVDA` 63-day return and `ASML` 126-day return are both positive. Source: [Economic Links and Predictable Returns](../literature/economic-links-predictable-returns.md). Refutation test: deflated Sharpe ratio below 0.95 or no drawdown reduction versus buy-and-hold. `data_through: 2026-12-23`.
- **Dutch home-market switch:** Switch monthly between `ASML` and `EWN` using 126-day momentum with a cash filter. Source: [Location of Trade and Twin Stocks](../literature/location-of-trade-twin-stocks.md). Refutation test: deflated Sharpe ratio below 0.95 or inferior risk-adjusted return versus `1/N`. `data_through: 2026-12-23`.
- **China export-control decoupling filter:** Hold `ASML` weekly only when its 126-day return exceeds `MCHI` and stays positive. Source: [Measuring Geopolitical Risk](../literature/measuring-geopolitical-risk.md). Refutation test: deflated Sharpe ratio below 0.95 over `2011–2026`. `data_through: 2026-12-23`.
- **Bullwhip dip reversion:** Buy `ASML` daily after a 5-day drop worse than -6% while the 200-day trend stays positive. Source: [Information Distortion in a Supply Chain: The Bullwhip Effect](../literature/supply-chain-bullwhip-effect.md). Refutation test: negative or insignificant Sharpe ratio after transaction costs. `data_through: 2026-12-23`.
