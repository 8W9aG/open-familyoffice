---
ticker: QCOM
written: 2026-12-29T06:00:00Z
quarter: 2026Q4
data_through: 2026-12-28
driver: ""
summary: >-
  QCOM is the NASDAQ-listed common stock of Qualcomm Incorporated, a fabless semiconductor
  designer and wireless standard-essential patent licensor. Across 35 years of daily history
  (1991-12-13 to 2026-12-28), QCOM compounded at 19.35% a year with 48.53% volatility, a
  0.55 Sharpe over DTB3, and an 86.75% dot-com drawdown that took 4,243 days to recover.
  Our store captures prices, SEC filings, XBRL fundamentals, earnings, 13F ownership, and
  GDELT news, but lacks USPTO patent citations and handset-unit telemetry.
sources:
  - https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000804328
  - https://www.sec.gov/data-research/sec-markets-data/spreads-depth-individual-security
  - https://investor.qualcomm.com/financial-information/quarterly-results
  - https://www.qualcomm.com/news/releases
---

## 1. What it is

Qualcomm Incorporated (`QCOM`) is a US fabless semiconductor and intellectual-property company based in San Diego, California. It operates two main revenue engines. QCT (Qualcomm CDMA Technologies) designs mobile, automotive, IoT, and edge-AI system-on-chip silicon. QTL (Qualcomm Technology Licensing) collects royalties on cellular and wireless standard-essential patents.

`QCOM` trades on the NASDAQ Global Select Market in USD during standard US equity hours (09:30 to 16:00 Eastern, plus extended sessions). It is a constituent of the S&P 500, S&P 100, NASDAQ-100, and major semiconductor ETFs (`SMH`, `SOXX`). Its registered one-way half-spread in `registry/tickers/QCOM.yaml` is 1.55 basis points, checked on 2026-12-08 against SEC market-structure spread data.

Liquidity is deep, with roughly $1.80 billion in 252-day median daily dollar volume across recent sessions. Under `open_familyoffice/tax.py`, `QCOM` is a standard US corporate equity. US investors face qualified dividend rates (after holding-period rules) and short-term or long-term capital gains. UK investors face dividend income tax and capital gains tax. US treaty withholding on dividends is 15% in an ISA or GIA and 0% in a SIPP.

## 2. Who runs it

Qualcomm's SEC proxy statements (DEF 14A) and filings under CIK `0000804328` identify its chief executive, chief financial officer, and independent board chair.

- **Cristiano R. Amon (President and Chief Executive Officer):** Appointed CEO and director effective June 30, 2021, promoted internally to succeed Steve Mollenkopf. Amon joined Qualcomm in 1995 as an engineer and served as President from 2018 to 2021, overseeing QCT and corporate strategy. Under his tenure, Qualcomm expanded QCT into automotive and data-center AI while managing Apple's gradual modem transition.
- **Akash Palkhiwala (Executive Vice President, Chief Financial Officer, and Chief Operating Officer):** Appointed CFO in November 2019 after serving as Interim CFO from August 2019. Qualcomm promoted him internally after he joined in March 2001. Earlier roles included Senior Vice President and Treasurer (2014 to 2015) and Senior Vice President of QCT Finance (2015 to 2019).
- **Mark D. McLaughlin (Chairman of the Board):** Joined Qualcomm's board in August 2011 and serves as independent Chairman. Earlier he served as CEO and Chairman of Palo Alto Networks (2011 to 2018) and President and CEO of VeriSign.

**Hindsight.** Leadership records describe past tenure and never constitute a trading edge.

In our local `sec-insiders` store for CIK `804328` (1,231 daily rows through December 2026), recent Form 4 activity shows only Rule 10b5-1 planned officer sales. Examples include `$3.81M` on 2026-12-17 and `$0.42M` on 2026-12-21, with zero open-market purchases. Our aggregate `sec-insiders` series does not break out individual officer names, so officer-by-officer Form 4 attribution is not available in our copy.

## 3. The data

`registry/tickers/QCOM.yaml` registers eight datasets: `yahoo-finance` (`QCOM` daily OHLCV), `sec-edgar` (`804328` Form 8-K events), `sec-xbrl` (`804328` GAAP fundamentals), and `index-history` (`QCOM` S&P 100 membership). It also registers `sec-insiders` (`804328` Form 4 counts), `alpha-vantage-earnings` (`QCOM` EPS), `sec-13f-filers` and `sec-13f-filer-sizes` (`747525103`), plus `gdelt` (`QCOM@hourly`) and Wikipedia pageviews.

**Survivorship:** `QCOM` is a long-lived S&P 100 survivor from its December 1991 IPO. Single-ticker backtests over a 35-year survivor carry upward selection bias relative to all 1991 telecom and chip IPOs.

Our `yahoo-finance` series spans 1991-12-13 to 2026-12-28 with 8,821 daily bars and 1.0-day median spacing. Zero gaps exceed seven days (the longest runs from 2001-09-10 to 2001-09-17). Adjusted close incorporates splits and dividends cleanly. `sec-edgar` records exact UTC filing timestamps and post-close session stamps, and `sec-xbrl` uses point-in-time filing dates.

What our copy cannot show includes USPTO patent grant counts, patent citations, handset OEM unit sell-through, and TSMC foundry wafer allocation. It also lacks individual officer Form 4 names. Adding a point-in-time USPTO patent-value feed or foundry utilization series would strengthen fundamental tests.

## 4. How it behaves

Across 8,821 daily bars from 1991-12-13 to 2026-12-28 (8,820 returns), `QCOM` compounded at 19.35% a year. Annualized volatility reached 48.53%, with a Sharpe ratio over `DTB3` of 0.55 ± 0.17. That high average return hides extreme path risk. Its largest drawdown was 86.75% from 2000-01-03 to 2002-08-05 during the dot-com telecom bust, and full recovery required 4,243 days.

The return distribution is positively skewed (+0.87) and strongly fat-tailed (kurtosis 12.51 against 3 for normal). Hill tail exponents are 2.77 ± 0.13 on the lower tail and 2.39 ± 0.11 on the upper tail. Those fat tails reflect explosive 1999 wireless rallies alongside sharp earnings and litigation drops.

Raw daily returns show mild short-horizon mean reversion. Lag-1 autocorrelation is -0.024 and lag-5 is -0.024 against a Bartlett IID standard error of 0.011, while lag-21 is -0.005. Absolute returns cluster heavily at 0.272 (lag 1), 0.231 (lag 5), and 0.175 (lag 21), creating persistent volatility regimes.

Calendar means peak in November (+0.337% ± 0.118% per day, fiscal Q4 earnings) and March (+0.281% ± 0.111%). February (-0.062% ± 0.110%) and April (0.000% ± 0.142%) lag. Across day-of-week splits, Wednesday averages +0.163% ± 0.077% and Monday averages +0.085% ± 0.072%.

Under the `VIXCLS` and `T10Y2Y` condition split, Condition 3 (high VIX, steep yield curve, 13.3% of days) averages +0.244% ± 0.123% per day at 4.213% daily standard deviation. Condition 1 (low VIX, steep curve, 33.0% of days) averages +0.123% ± 0.046% at 2.478% daily volatility. Condition 2 (low VIX, flat or inverted curve, 33.4% of days) drops to +0.061% ± 0.046%.

`QCOM` correlates 0.513 with `SPY` with a Newey-West beta of 1.32 ± 0.04. It is nearly uncorrelated with `AGG` (0.005, beta 0.03 ± 0.15) and `GLD` (0.064, beta 0.13 ± 0.04), and correlates 0.188 with `BTC-USD` (beta 0.12 ± 0.02). The latest dependency-graph build reports no usable predictive edge for `QCOM`.

## 5. What drives it

Four economic mechanisms govern `QCOM`'s cash flows and valuation:

1. **Patent productivity and originality:** [Hirshleifer, Hsu, and Li (2013)](../literature/innovative-efficiency-stock-returns.md) show that patents and citations per R&D dollar predict positive cross-sectional alpha. [Hirshleifer, Hsu, and Li (2018)](../literature/innovative-originality-stock-returns.md) link cross-class patent originality to persistent profitability. [Cohen, Diether, and Malloy (2013)](../literature/misvaluing-innovation.md) show that markets underreact to persistent R&D track records.
2. **Creative destruction across semiconductor rivals:** [Kogan, Papanikolaou, Seru, and Stoffman (2017)](../literature/technological-innovation-patent-value.md) measure private patent value from grant-day returns and document capital reallocation toward top innovators. [Lee, Sun, Wang, and Zhang (2019)](../literature/technological-links-returns.md) show that technology-linked peers predict focal-firm returns through sluggish price adjustment.
3. **Customer concentration and supply-chain links:** [Cohen and Frazzini (2008)](../literature/economic-links-predictable-returns.md) show that customer returns predict supplier returns under investor inattention. Qualcomm's reliance on Apple, Samsung, and Chinese smartphone OEMs makes customer-link and handset-cycle shifts central to QCT revenue.
4. **Volatility clustering and trend persistence:** `QCOM` exhibits 48.53% realized volatility and 0.272 lag-1 absolute autocorrelation. Those traits motivate volatility-managed exposure ([Moreira and Muir, 2017](../literature/volatility-managed-portfolios.md)) and time-series momentum ([Moskowitz, Ooi, and Pedersen, 2012](../literature/time-series-momentum.md)).

## 6. What the project knows

Four existing strategies in `registry/strategies/` include `QCOM` as part of a multi-stock semiconductor or S&P 100 universe:

- `amd-semi-tech-leaders-rotation`: `candidate` (net Sharpe 0.428), ranking seven technology-linked semiconductor peers (`AMD`, `NVDA`, `AVGO`, `INTC`, `MU`, `QCOM`, `LRCX`) weekly by 63-day return.
- `financial-comps-sp100`: `candidate` (net Sharpe 0.569), selecting S&P 100 peers by accounting ratios where `QCOM` enters under SIC `3663`.
- `sndk-semi-vol-managed-trend`: `candidate` (net Sharpe 0.351), weekly volatility-managed trend across ten semiconductor equities including `QCOM`.
- `sndk-mu-earnings-diffusion`: `rejected` (net Sharpe 0.174), testing post-`MU` earnings diffusion across nine semiconductor peers including `QCOM`.

**Note, 2027-01-02 (#2762):** `sndk-mu-earnings-diffusion` now reads every `MU` earnings release since 2004, where it read those since December 2017. Its Sharpe ratio falls to −0.348, its drawdown is −77.1%, and its DSR is 0.022. The verdict stays `rejected`.

No prior single-name strategy or dedicated research draw focused solely on `QCOM`.

## 7. This quarter

### The quarter's news

Two primary corporate events marked `QCOM` in 2026Q4 through `data_through` (`2026-12-28`):

- **2026-10-21 (quarterly dividend declaration):** Qualcomm announced a $0.92 quarterly cash dividend (Qualcomm press release, 2026-10-21). It paid on December 17, 2026 to holders of record December 3, 2026. The next regular session (`2026-10-22`) fell 2.88% (-1.70% less `SPY`).
- **2026-11-04 (Q4 FY2026 earnings and license renewals):** After the close at `21:03:36Z` (SEC Form 8-K Item 2.02, CIK `804328`), Qualcomm reported Q4 FY2026 results. Non-GAAP revenue reached $10.44 billion and non-GAAP EPS reached $2.17. Full-year FY2026 GAAP revenue reached $43.1 billion. Management highlighted record $2.0 billion quarterly automotive revenue and renewed long-term QTL patent licenses with Apple, Huawei, and Transsion. It guided Q1 FY2027 revenue to $10.4–$11.2 billion while noting handset memory-cost headwinds and Apple's modem transition. The market absorbed the release on `2026-11-05`, when `QCOM` fell 9.49% (-5.08% less `SPY`).

In `scripts/ticker_news.py QCOM`, `gdelt` covers 74 days of 2026Q4 through 2026-12-13 with 3,225 mentions. Share held at 4.7 mentions per 10,000 articles of `_all`, matching 2026Q3 and trailing 2026Q2's 6.1. Media tone turned more anxious: `fear` rose to 2.38 words per 1,000 (highest in the 16-quarter table) and `sadness` reached 8.10. Meanwhile, `joy` fell to 0.68 (lowest in the table) and `anger` eased to 3.14. The busiest days were `2026-11-05` (191 mentions) and `2026-11-06` (169 mentions) around Q4 FY2026 earnings, followed by `2026-10-06` (153), `2026-10-13` (134), and `2026-12-04` (97). Coverage is dense enough to avoid thin-sample noise, though `gdelt` trails price history by 15 days.

### Ahead

Looking into 2027Q1, Qualcomm's next scheduled catalyst is its Q1 FY2027 earnings release (historically early February, following `2026-02-04` and `2025-02-05` in `sec-edgar/804328`). Key items include the projected $650+ million data-center AI revenue ramp and automotive run-rate durability above $8 billion annualized. Smartphone demand under tighter memory pricing also remains in focus. Routine quarterly dividend declarations and S&P 100 / NASDAQ-100 index rebalances also fall in 2027Q1.

## 8. Ideas

- **Volatility-managed QCOM trend (`qcom-vol-managed-trend`):** Scale `QCOM` inversely by trailing 21-day volatility when above its 200-day trend, parking idle cash in bills. Source: [Moreira and Muir (2017)](../literature/volatility-managed-portfolios.md) and `docs/tickers/QCOM.md`. Refuted if net Sharpe fails to beat buy-and-hold or fails StepM. `data_through: 2026-12-28`.
- **QCOM-vs-SMH semiconductor relative strength (`qcom-smh-relative-rotation`):** Rotate weekly between `QCOM`, `SMH`, and bills based on 126-day absolute and relative momentum. Source: [Kogan, Papanikolaou, Seru, and Stoffman (2017)](../literature/technological-innovation-patent-value.md). Refuted if net Sharpe lags 1/N or fails DSR. `data_through: 2026-12-28`.
- **Customer-link QCOM-AAPL rotation (`qcom-aapl-customer-link`):** Use `AAPL` trailing 21-day return as a customer-momentum signal for `QCOM` alongside trend gating. Source: [Cohen and Frazzini (2008)](../literature/economic-links-predictable-returns.md). Refuted if net Sharpe falls below buy-and-hold or fails null permutation. `data_through: 2026-12-28`.
- **QCOM short-horizon mean reversion (`qcom-short-term-reversal`):** Test whether `QCOM`'s -0.024 lag-1 and lag-5 autocorrelation supports a 5-day oversold bounce rule inside an uptrend. Source: [Lehmann (1990)](../literature/weekly-reversal-lehmann.md) and `docs/tickers/QCOM.md`. Refuted if net return after 1.55 bps spread fails to beat bills or buy-and-hold. `data_through: 2026-12-28`.
- **QCOM-GLD-TLT crisis-insulated barbell (`qcom-gld-tlt-barbell`):** Pair high-beta `QCOM` (1.32 SPY beta, 0.064 GLD corr) with `GLD` and `TLT` via risk-parity trend gating. Source: [Hirshleifer, Hsu, and Li (2018)](../literature/innovative-originality-stock-returns.md) and `docs/tickers/QCOM.md`. Refuted if net Sharpe fails to beat 1/N or fails StepM. `data_through: 2026-12-28`.
