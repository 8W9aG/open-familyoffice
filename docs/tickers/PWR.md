---
ticker: PWR
written: 2026-12-24T13:42:00Z
quarter: 2026Q4
data_through: 2026-12-23
driver: ""
summary: >-
  Quanta Services, Inc. is the largest North American specialty contractor building electric
  power transmission, substations, and AI data-center power infrastructure. Over 28.9 years on
  the NYSE, PWR compounded at 16.89% per year with 49.77% volatility and a 97.07% dot-com bust.
sources:
  - https://investors.quantaservices.com/
  - https://www.sec.gov/edgar/browse/?CIK=0001050915
  - https://www.prnewswire.com/
  - https://www.quantaservices.com/
---

# PWR — Quanta Services

## 1. What it is

Quanta Services, Inc. is a Houston-based Fortune 200 engineering and specialty infrastructure contractor. The company designs, builds, and maintains electric power grids, high-voltage transmission lines, substations, renewable interconnects, and underground utility networks across North America.

Its common stock trades on the New York Stock Exchange under `PWR` as a constituent of the S&P 500 Index. Regular trading runs 09:30 to 16:00 Eastern Time with deep institutional liquidity and tight bid-ask spreads.

Under `open_familyoffice/costs/tax.py`, U.S. investors treat gains as short-term or long-term domestic equity capital gains. Quarterly cash dividends qualify as U.S. qualified dividends when holding-period rules are met.

## 2. Who runs it

Quanta Services separates the Chair and CEO roles, a governance structure in place since 2013.

- **Earl C. "Duke" Austin, Jr. (President and Chief Executive Officer).** Austin became CEO in March 2016 after serving as Chief Operating Officer from 2013 and leading the Electric Power and Oil and Gas divisions. He entered Quanta through its acquisition of North Houston Pole Line LP and steered its shift toward grid modernization and renewable transmission.
- **Jayshree Desai (Chief Financial Officer).** Desai became CFO after serving as Chief Corporate Development Officer and overseeing Quanta's acquisition pipeline. She previously served as CFO of EDP Renewables North America, COO of Clean Line Energy Partners, and President of ConnectGen.
- **Doyle N. Beneby (Independent Chairman of the Board).** Beneby became independent Chair in May 2024 after serving on the board. He previously served as CEO of Midland Cogeneration Venture (2018–2022), New General Power International (2015–2016), and CPS Energy (2010–2015).

**Hindsight.** Knowing that Austin scaled Quanta into a Fortune 200 leader describes past execution rather than proving a future edge.

Our local `sec-insiders` store for CIK `0001050915` is still completing its initial historical Form 4 backfill as of `2026-12-23`. Once uploaded, incremental daily ticks will track executive Form 4 purchases and sales automatically.

## 3. The data

`registry/tickers/PWR.yaml` registers `yahoo-finance` (`PWR`), `sec-edgar` (`1050915`), `sec-xbrl` (`1050915`), and `sec-insiders` (`1050915`), plus `wikipedia` (`Quanta Services`).

- **Price history:** `yahoo-finance/PWR` spans `1998-02-12` through `2026-12-23` (7,261 daily bars, 7,260 returns). Median spacing is 1.0 day with zero gaps over 7 days (longest gap 7 days from `2001-09-10` to `2001-09-17`).
- **Splits and dividends:** `Close` rose 88.65x (`$7.50` to `$664.85`) while `Adj Close` rose 90.42x (`$7.352865` to `$664.85`). Price appreciation generated nearly 98% of cumulative wealth because Quanta only initiated its dividend in 2019.
- **Known gaps:** Our copy lacks structured quarterly backlog and remaining performance obligation (RPO) tables, craft-labor headcount figures, and state utility capital-budget filings. Adding quarterly RPO and utility capex series would sharpen fundamental timing tests.

**Survivorship:** Selecting `PWR` in 2026 picks the dominant surviving grid contractor after the 2000–2002 telecom-fiber collapse wiped out many peers. Historical backtests overstate the ex-ante expected return of a 1998 engineering contractor buyer.

## 4. How it behaves

Over `1998-02-12` to `2026-12-23`, `PWR` delivered a 16.89% annual return with 49.77% annual volatility and a 0.53 ± 0.19 Sharpe ratio over `DTB3`.

The largest loss reached 97.07% from `2000-06-16` to `2002-10-07` during the telecom-fiber collapse, including a -68.05% single-day crash on `2002-07-02`. Recovery took 6,583 calendar days, more than eighteen years underwater.

Daily returns show sharp negative skew (-1.17) and extreme kurtosis (43.76, lower Hill α 2.53 ± 0.13, upper Hill α 2.36 ± 0.12). Lag-1 raw autocorrelation is positive (+0.026, Bartlett SE 0.012), and absolute returns cluster strongly (lag 1: 0.214, lag 5: 0.173, lag 21: 0.164).

Across days of the week, Thursday averaged +0.289% per day (SE 0.083%). Across calendar months, October (+0.223%) and May (+0.217%) led while July (-0.219%) lagged.

Across `VIXCLS`/`T10Y2Y` regimes, calm steep markets (Condition 1, 40.1% of days) averaged +0.143% per day at 2.484% daily volatility. Stressed steep markets (Condition 4, 13.3%) turned negative at -0.061% per day with 4.908% daily volatility.

`PWR` carries a 1.25 ± 0.04 beta to `SPY` (correlation 0.486) and a -0.043 correlation to `AGG`. In 2026 through `2026-12-23`, `PWR` surged +57.65% (`$422.06` to `$664.85`) at 53.50% volatility.

Peer correlations shifted dramatically in 2026 toward AI power-equipment stocks: `GEV` reached +0.723, `CAT` jumped from +0.386 to +0.702, `QQQ` rose to +0.596, and `FCX` rose to +0.460. Meanwhile, regulated utilities decoupled sharply (`NEE` +0.133, `SO` +0.028, and `DUK` -0.141).

The latest dependency graph build contains no usable edge for `PWR`.

## 5. What drives it

- **Order backlog and RPO visibility:** Quanta exited Q3 2026 with a record $63.7 billion backlog and $41.8 billion in RPO. [Does the Stock Market Fully Appreciate Order Backlog](../literature/order-backlog-earnings.md) links order-backlog accumulation to earnings persistence and mispricing.
- **Regulated utility rate-base expansion:** Investor-owned utilities expand transmission rate base when allowed returns exceed borrowing costs. [Behavior of the Firm Under Regulatory Constraint](../literature/averch-johnson-regulation.md) explains this structural capital-spending engine.
- **Serial private-contractor acquisitions:** Quanta built its self-perform craft-labor platform through dozens of private electrical-contractor deals. [What Do Returns to Acquiring Firms Tell Us](../literature/serial-acquirers-returns.md) documents positive abnormal returns when frequent acquirers buy private targets.
- **Core physical infrastructure and AI load:** Data-center substations, 765 kV transmission lines, and renewable interconnects act as productive core capital. [Is Public Expenditure Productive](../literature/public-infrastructure-productivity.md) and [Capital Investments and Stock Returns](../literature/capital-investments-stock-returns.md) frame infrastructure spending cycles.
- **Customer-supplier momentum:** Large-load hyperscaler and utility demand flows directly into Quanta's order book. [Economic Links and Predictable Returns](../literature/economic-links-predictable-returns.md) and [Customer-Base Concentration](../literature/customer-base-concentration.md) analyze supply-chain return linkages.

## 6. What the project knows

`PWR` is newly registered in this cycle, so no prior draw in `registry/draws/` targeted it before `2026-12-23`.

Ten dedicated strategies (`pwr-industrial-grid-rotation`, `pwr-utility-capex-rotation`, `pwr-hyperscaler-grid-lead`, `pwr-ai-power-stack-rotation`, `pwr-spy-infrastructure-switch`, `pwr-copper-electrification-regime`, `pwr-vix-infrastructure-vol-target`, `pwr-rate-regime-grid-filter`, `pwr-yield-curve-capex-regime`, and `pwr-shock-dip-reversion`) test these industrial, utility, AI-load, copper, and macro mechanisms directly.

## 7. This quarter

### The quarter's news

- **2026-10-29 (before U.S. open, session `2026-10-29`):** Quanta Services reported record Q3 2026 revenue of $12.01 billion (+57% YoY) and adjusted diluted EPS of $6.06 (+82% YoY). Backlog hit a record $63.7 billion. Management raised full-year 2026 guidance to $41.3–41.6 billion in revenue and $17.90–18.30 in adjusted EPS, and `PWR` rallied +4.66% (+5.04% less `SPY`).
- **2026-11-17 (announcement session `2026-11-17`):** Quanta's Board declared a quarterly cash dividend of $0.13 per share, an 18% increase payable on `2027-01-13` to holders of record on `2027-01-04`. Shares rose +2.16% (+3.17% less `SPY`).

| Session | Return | Less SPY |
| --- | ---: | ---: |
| 2026-10-29 | +4.66% | +5.04% |
| 2026-10-30 | -2.27% | -0.50% |
| 2026-11-17 | +2.16% | +3.17% |
| 2026-11-18 | +0.68% | +0.99% |

Our `gdelt` store has no mentions for `PWR` yet because the ticker was newly registered in `2026Q4`.

### Ahead

- **2027-01-04:** Ex-dividend and record date for the raised $0.13 quarterly cash dividend, payable on `2027-01-13`.
- **Mid-February 2027 (expected around `2027-02-18`):** Scheduled Q4 and full-year 2026 earnings release, including formal 2027 EPS guidance and updated 765 kV transmission and data-center backlog figures.

## 8. Ideas

- **AI-to-electrons power-stack rotation:** Rotate monthly into the top two momentum leaders among `PWR`, `GEV`, `CAT`, `NVDA`, and `NEE` when trend is positive. Source: [Is Public Expenditure Productive](../literature/public-infrastructure-productivity.md). Refutation test: deflated Sharpe ratio below 0.95 or lower Sharpe than equal-weight `1/N`. `data_through: 2026-12-23`.
- **Regulated-utility capex rotation:** Rotate monthly into the top two momentum leaders among `PWR`, `NEE`, `DUK`, and `SO` with a 200-day trend filter. Source: [Behavior of the Firm Under Regulatory Constraint](../literature/averch-johnson-regulation.md). Refutation test: deflated Sharpe ratio below 0.95 or worse drawdown than `1/N`. `data_through: 2026-12-23`.
- **VIX stress gate:** Hold `PWR` weekly only when 200-day return is positive and `VIXCLS` stays below 25 to avoid Condition 4 losses. Source: [Is Public Expenditure Productive](../literature/public-infrastructure-productivity.md). Refutation test: deflated Sharpe ratio below 0.95 or failure to cut drawdown below 50%. `data_through: 2026-12-23`.
- **Copper electrification confirmation:** Hold `PWR` weekly only when `FCX` 63-day return and `PWR` 126-day return are both positive. Source: [Is Public Expenditure Productive](../literature/public-infrastructure-productivity.md). Refutation test: deflated Sharpe ratio below 0.95 over `1998–2026`. `data_through: 2026-12-23`.
- **Shock dip reversion:** Buy `PWR` daily after a 5-day drop worse than -6% while the 200-day trend stays positive. Source: [Does the Stock Market Fully Appreciate Order Backlog](../literature/order-backlog-earnings.md). Refutation test: negative or insignificant Sharpe ratio after transaction costs. `data_through: 2026-12-23`.
