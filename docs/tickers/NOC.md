---
ticker: NOC
written: 2026-12-30T10:35:00Z
quarter: 2026Q4
data_through: 2026-12-29
driver: ""
summary: >-
  Northrop Grumman (NOC) is a U.S. prime aerospace and defense contractor that generates 84% of
  sales from the U.S. government across stealth bombers, nuclear deterrence, sensors, and space.
  Its 45-year history shows a 0.56 beta to SPY, near-zero correlation to bonds, gold, and Bitcoin,
  and positive average daily returns in all four VIX and yield-curve regimes. Pre-1994 bars reflect
  standalone Northrop Corporation before the Grumman acquisition.
sources:
  - https://www.sec.gov/edgar/browse/?CIK=0001133421
  - https://www.sec.gov/files/company_tickers.json
  - https://investor.northropgrumman.com/
  - https://news.northropgrumman.com/
  - https://www.northropgrumman.com/who-we-are/leadership
  - https://finance.yahoo.com/
  - https://www.interactivebrokers.com/en/pricing/commissions-stocks.php
---

## 1. What it is

`NOC` is the common stock of Northrop Grumman Corporation. It trades on the New York Stock Exchange in U.S. dollars (`registry/tickers/NOC.yaml`). Its SEC filer number (CIK) is 1133421.

- **Business segments.** Northrop Grumman operates four segments: Aeronautics Systems, Defense Systems, Mission Systems, and Space Systems (2025 Form 10-K). Flagship programs include the B-21 Raider stealth bomber, the Sentinel intercontinental ballistic missile replacement, F-35 center fuselages, and solid rocket motors.
- **Customer concentration.** The U.S. government generated 84% of FY2025 consolidated sales (2025 Form 10-K). Year-end 2025 total backlog reached $95.7 billion.
- **2026 operating scale.** In Q3 2026 (reported 2026-10-20), sales rose 7% year over year to $11.12 billion, with $1.12 billion in net earnings ($7.89 diluted EPS). Aeronautics Systems grew 14% to $3.58 billion, and Defense Systems rose 12% to $2.31 billion. Net awards hit $16 billion (1.5x book-to-bill), lifting total backlog to a record $110 billion ($109.6 billion). Management raised FY2026 EPS and segment operating-income guidance.
- **Dividend.** On 2026-11-18, the board declared a quarterly cash dividend of $2.47 per share ($9.88 annualized, about 1.70% yield at $582.75).

**Venue, hours, and costs.** Regular NYSE hours run 09:30 to 16:00 Eastern Time. Over the last 252 trading days, median daily volume was 795,800 shares ($463.71 million). Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), commission is $0.005 per share ($1.00 minimum), or about 0.09 basis points at $582.75. Default short-borrow fee is 0.20% per year.

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow standard equity rules in each jurisdiction:

- **US (2026):** FIFO with wash-sale rules. The long-term capital gains rate applies after 12 months.
- **UK (2026/27):** Same-day, 30-day, then Section 104 pooling, with a GBP 3,000 annual allowance.
- **Australia (2026-27):** FIFO with a 50% discount after 12 months.
- **New Zealand (2026-27):** Tax rules treat trading gains as ordinary income.
- **UAE (2026):** No personal capital gains tax.
- **Dividends:** U.S. withholding is 0% (US), 15% (UK, Australia, New Zealand), or 30% (UAE).

## 2. Who runs it

- **Kathy J. Warden (Chair, Chief Executive Officer, and President).** Warden joined Northrop Grumman in September 2008 as Vice President of Cyber and SIGINT Systems (Northrop Grumman DEF 14A and leadership disclosures). The board promoted her to President and Chief Operating Officer in January 2018, to CEO on 2019-01-01 (succeeding Wesley G. Bush), and to Chair in August 2019. Earlier she spent nearly a decade at General Electric and held executive roles at Veridian Corporation and General Dynamics. Public filings list no SEC enforcement action or accounting restatement during her tenure.
- **John Greene (Corporate Vice President and Chief Financial Officer).** On 2025-11-06, Northrop Grumman filed a Form 8-K appointing Greene from outside the firm as CFO effective 2026-01-07. He succeeded Kenneth Crews, who stayed as an advisor through 2026-02-20. Greene previously served as CFO of Discover Financial Services, Bioverativ, and Willis Group Holdings, and held finance leadership roles at HSBC and General Electric. Public filings list no enforcement action or restatement under his leadership.
- **Insider trading (`sec-insiders`, CIK 1133421).** Our store holds 521 Form 4 filing days from 2006-01-04 to 2026-11-04. Open-market buys occurred on 11 days ($2.30 million total), against 264 days with sales ($568.78 million total). In 2026 through 2026-11-04, insiders logged 19 filing days with $0.00 million in open-market buys and $26.38 million in sales. Our aggregated `sec-insiders` series sums daily activity across officers and directors and does not split trades by executive name.

**Hindsight.** We know Warden's and Greene's earlier records only after the fact. A manager's past record is a description, not an edge.

## 3. The data

The primary price source is `yahoo-finance` (`NOC`), with 11,339 daily bars from 1981-12-31 to 2026-12-29. Additional registered sources cover SEC filings, fundamentals, and insider transactions.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily OHLCV, splits, and dividends | No intraday quotes, survivorship-biased universe |
| `sec-edgar` | Filing events such as 8-K Item 2.02 | 41 filing events in our copy for CIK 1133421 |
| `sec-xbrl` | As-filed quarterly and annual fundamentals | Starts in 2007, Q4 standalone rows often absent |
| `sec-insiders` | Daily Form 4 open-market sums | Aggregates across all filers |

- **Gaps:** No gap exceeds 7 calendar days. The longest is 7 days from 2001-09-10 to 2001-09-17 during the post-9/11 NYSE closure.
- **Corporate history and splits:** Northrop Corporation acquired Grumman Corporation in 1994 to form Northrop Grumman. Pre-1994 bars therefore reflect standalone Northrop Corporation. In 2011, the company spun off Huntington Ingalls Industries (`HII`), creating an odd-ratio adjustment on 2011-03-31. In June 2018, it acquired Orbital ATK for $7.8 billion in cash plus assumed debt.
- **Survivorship:** `NOC` enters the registry as a surviving S&P 500 prime contractor. Merged or acquired aerospace peers from earlier decades do not appear.

**What our copy cannot show, and better sources:**

- **Department of Defense contract awards and backlog** (USAspending.gov and DoD daily contract notices, free, medium): captures B-21, Sentinel, and missile awards ahead of quarterly filings.
- **Direct Geopolitical Risk Index** (Caldara and Iacoviello daily/monthly CSV, free, medium): our store holds FRED's `USEPUINDXD` but not the direct GPR series.
- **GDELT news sentiment** (`gdelt`, free, low): `gdelt` has no series for `NOC` yet.
- **Consensus earnings estimates** (paid, medium): required for true earnings-surprise tests.

## 4. How it behaves

The profile (`scripts/ticker_profile.py NOC`) covers 11,339 daily bars from 1981-12-31 to 2026-12-29 (last close $582.75). `NOC` set an adjusted all-time high of $757.84 on 2026-03-02 and ended 2026-12-29 at -23.10% below that peak. Full-year 2026 return through 2026-12-29 stands at +3.90%, including +21.06% in Q4 2026.

- **Return and risk:** Annual return is 12.94% at 27.38% annual volatility, giving a Sharpe ratio of 0.45 ± 0.15 over `DTB3`.
- **Drawdowns:** The largest loss was -69.38% from 1985-07-16 to 1990-07-27, during the late-Cold War peace-dividend slump before the 1994 Grumman merger, recovering in 1,042 days. After the 1994 merger, the largest drawdown was -66.90% from 1998-02-27 to 2000-03-02 following the blocked Lockheed Martin merger and dot-com rotation. During COVID-19 (2020-01-30 to 2020-03-23) `NOC` fell -29.63%, and from 2022-10-31 to 2023-10-05 it fell -22.28%.
- **Distribution and tails:** Daily returns show slight positive skew (0.12) and heavy kurtosis (12.32 versus 3.00 for normal). Hill tail exponents are 2.60 ± 0.11 on the lower tail and 3.02 ± 0.13 on the upper tail.
- **Autocorrelation:** Lag-1 raw autocorrelation is +0.037 (above four Bartlett SEs of 0.009), while lags 5 (+0.005) and 21 (-0.010) sit near zero. Absolute-return autocorrelation is strong at lags 1 (0.203), 5 (0.139), and 21 (0.068), showing persistent volatility clustering.
- **Calendar patterns:** Weekday means cluster tightly from +0.051%/day (Tuesday) to +0.073%/day (Thursday). Monthly means peak in February (+0.139%/day) and July (+0.132%/day), and turn slightly negative in September (-0.004%/day) and October (-0.021%/day).
- **Market conditions (`VIXCLS`, `T10Y2Y`):** `NOC` posts positive average daily returns in all four regimes. Calm Condition 1 (32.1% of days) averages +0.123%/day (std 1.316%), and Condition 2 (33.1%) averages +0.028%/day (std 1.646%). High-VIX Condition 3 (12.9%) averages +0.096%/day (std 1.863%), and Condition 4 (21.9%) averages +0.039%/day (std 2.007%).
- **Benchmarks and graph:** Daily correlation with `SPY` is 0.403 (Newey-West beta 0.56 ± 0.03 over 8,536 days). Correlation is -0.020 with `AGG` (beta -0.09 ± 0.23), 0.054 with `GLD` (beta 0.07 ± 0.03), and 0.043 with `BTC-USD` (beta 0.02 ± 0.01). The latest dependency graph build has no usable edge for `NOC`.

## 5. What drives it

- **Procurement innovation prizes and contract structure.** [Profit regulation of defense contractors and prizes for innovation](../literature/profit-regulation-defense-prizes.md) (Rogerson, 1989) models how multi-decade production awards grant economic rents that compensate upfront R&D risk. [Defense procurement incentives](../literature/defense-procurement-incentives.md) (Rogerson, 1994) explains why fixed-price development options (such as B-21 LRIP lots) expose primes to inflation charges even when backlog is secure.
- **Fiscal cycles and political alignment.** [Government spending, political cycles, and the cross section of stock returns](../literature/government-spending-political-cycles.md) (Belo, Gala, and Li, 2013) shows return spreads across presidential cycles. [Politically connected boards and procurement contracts](../literature/politically-connected-boards-procurement.md) (Goldman, Rocholl, and So, 2013) shows federal contract awards shift across political turnovers. [Identifying government spending shocks](../literature/identifying-government-spending-shocks.md) (Ramey, 2011) proves defense news shocks move markets quarters before outlays appear in national accounts.
- **Geopolitical shocks and prime resilience.** [Defense industry market value](../literature/defense-industry-market-value.md) (Capelle-Blancard and Couderc, 2008) ties defense equity jumps to conflict shocks, contract bids, and earnings. [Geopolitical risk and defense stock volatility](../literature/geopolitical-risk-defense-volatility.md) (Apergis et al., 2018) links geopolitical risk spikes to defense volatility. [Defense procurement fraud, penalties, and contractor influence](../literature/defense-procurement-fraud-penalties.md) (Karpoff, Lee, and Vendrzyk, 1999) shows Top 100 DoD primes suffer smaller abnormal equity losses during compliance disputes. High government switching costs protect incumbents.

## 6. What the project knows

`NOC` is a newly registered ticker (`registry/tickers/NOC.yaml`) with no prior draw history in `registry/draws/`. The `noc-*` strategies introduced alongside this report test volatility-managed trend, cross-asset low-correlation barbells (`GLD`, `VGIT`, `VGSH`, `BTC-USD`, `VHT`), prime-contractor dual momentum (`LMT`, `XAR`), and market-neutral spreads (`SPY`).

## 7. This quarter

### The quarter's news

`gdelt` has no series for `NOC`, so news-mention and emotion counts are not applicable. Session returns below come from `scripts/ticker_news.py NOC`.

| Date | Event | Market timing | Session | Return | Less SPY |
| --- | --- | --- | --- | ---: | ---: |
| 2026-10-20 | Q3 2026 earnings (`8-K 2.02` at 10:00 UTC): $11.12B sales, $7.89 EPS, $110B backlog, raised FY2026 guidance | Before open | 2026-10-20 | +4.57% | +4.24% |
| 2026-11-04 | Post-midterm-election defense sector selloff | During session | 2026-11-04 | -4.53% | -6.19% |
| 2026-11-18 | Quarterly dividend declared at $2.47 per share (payable 2026-12-16) | During session | 2026-11-18 | -1.86% | -1.55% |
| 2026-12-03 | U.S. Navy $134.25M EA-18G and P-8A fleet support contract and defense rally | During session | 2026-12-03 | +3.54% | +3.50% |
| 2026-12-17 | Press release setting Q4 and FY2026 earnings date for 2027-01-26 | During session | 2026-12-17 | +0.43% | -2.87% |

### Ahead

- **Q4 and FY2026 earnings release:** Scheduled for Tuesday, 2027-01-26 before market open, with the earnings webcast at 09:30 Eastern Time. Investors will watch B-21 Raider production-rate expansion updates, Sentinel ICBM program milestones, and 2027 capital-expenditure guidance.
- **Next dividend cycle:** Based on Northrop Grumman's quarterly cadence, the next dividend declaration falls in mid-February 2027, with payment in March 2027.

## 8. Ideas

- **Three-pillar all-weather sleeve (`NOC`, `GLD`, `VGIT`):** Combine `NOC` with bullion (`GLD`, corr 0.054) and intermediate Treasuries (`VGIT`, `AGG` corr -0.020) using monthly 200-day trend filtering and 63-day inverse-volatility sizing. Source: `docs/literature/defense-industry-market-value.md`, `docs/literature/fiscal-shocks-debt-financing.md`, `docs/tickers/NOC.md` (`data_through: 2026-12-29`). Refutation test: fails if net Sharpe does not beat 1/N buy-and-hold or fails DSR/StepM.
- **Hard-asset and defense triad (`NOC`, `GLD`, `BTC-USD`):** Pair `NOC` with `GLD` and `BTC-USD` (corr 0.043) under monthly 200-day trend filtering and 63-day inverse-volatility targeting. Source: `docs/literature/profit-regulation-defense-prizes.md`, `docs/literature/time-series-momentum.md`, `docs/tickers/NOC.md` (`data_through: 2026-12-29`). Refutation test: fails if net Sharpe trails 1/N buy-and-hold or fails DSR/StepM.
- **Geopolitical barbell (`NOC`, `GLD`):** Hold `NOC` and `GLD` inversely weighted by 63-day volatility when trailing 200-day return is positive. Source: `docs/literature/geopolitical-risk-defense-volatility.md`, `docs/tickers/NOC.md` (`data_through: 2026-12-29`). Refutation test: fails if net Sharpe trails 1/N buy-and-hold or fails DSR/StepM.
- **Ultra-defensive crisis barbell (`NOC`, `GLD`, `VGSH`):** Pair `NOC` and `GLD` with short-term Treasuries (`VGSH`) at a 10% volatility target to cap equity beta near zero. Source: `docs/literature/defense-procurement-incentives.md`, `docs/tickers/NOC.md` (`data_through: 2026-12-29`). Refutation test: fails if market beta exceeds 0.15 or strategy fails DSR.
- **Defense-duration risk parity (`NOC`, `VGIT`):** Apply monthly 200-day trend filtering and 63-day inverse-volatility sizing to `NOC` and `VGIT` at a 10% volatility target. Source: `docs/literature/fiscal-shocks-debt-financing.md`, `docs/tickers/NOC.md` (`data_through: 2026-12-29`). Refutation test: fails if net Sharpe trails 1/N buy-and-hold or drawdown exceeds -20%.
- **Non-cyclical defensive triad (`NOC`, `VHT`, `GLD`):** Combine defense (`NOC`), healthcare (`VHT`), and gold (`GLD`) under monthly trend-filtered inverse-volatility sizing. Source: `docs/literature/government-spending-political-cycles.md`, `docs/tickers/NOC.md` (`data_through: 2026-12-29`). Refutation test: fails if net Sharpe trails 1/N buy-and-hold or fails DSR.
- **Strategic prime duel (`NOC` vs. `LMT`):** Rotate monthly into the stronger of `NOC` or `LMT` by 126-day return when its 200-day return is positive, scaled to 18% volatility. Source: `docs/literature/profit-regulation-defense-prizes.md`, `docs/literature/dual-momentum.md`, `docs/tickers/NOC.md` (`data_through: 2026-12-29`). Refutation test: fails if 45-year net Sharpe trails 1/N buy-and-hold or fails DSR/StepM.
- **Prime-versus-equal-weight duel (`NOC` vs. `XAR`):** Rotate monthly between concentrated prime `NOC` and modified equal-weight basket `XAR` by 126-day momentum with a 200-day trend gate. Source: `docs/literature/diversification-return-portfolio-rebalancing.md`, `docs/literature/dual-momentum.md`, `docs/tickers/NOC.md` (`data_through: 2026-12-29`). Refutation test: fails if net Sharpe trails 1/N buy-and-hold or fails DSR.
- **Standalone volatility-managed trend (`NOC`):** Hold `NOC` monthly when its 200-day return is positive, scaled by 63-day volatility to a 16% target, else T-bills. Source: `docs/literature/volatility-managed-portfolios.md`, `docs/literature/time-series-momentum.md`, `docs/tickers/NOC.md` (`data_through: 2026-12-29`). Refutation test: fails if 45-year net Sharpe trails `NOC` buy-and-hold or fails DSR/StepM.
- **Market-neutral idiosyncratic spread (`NOC` vs. `SPY`):** Trade monthly long-short relative momentum between `NOC` and `SPY` scaled to 12% volatility to test whether prime-contractor alpha survives zero market beta. Source: `docs/literature/politically-connected-boards-procurement.md`, `docs/tickers/NOC.md` (`data_through: 2026-12-29`). Refutation test: fails if net Sharpe is not positive or fails DSR.
