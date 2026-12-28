---
ticker: JPM
written: 2026-12-28T03:35:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  JPMorgan Chase (JPM) is the largest U.S. universal bank, combining retail deposits,
  commercial and investment banking, payments, and asset management. Over 46.8 years
  of daily history it compounded at 13.00% a year with 34.85% volatility, a 1.34 beta
  to SPY, a -0.85 beta to AGG, and a 74.02% maximum drawdown in 2000–2002. Its deposit
  franchise hedges rate duration under normal conditions, but credit cycles and equity
  beta dominate its long-run return distribution.
sources:
  - https://www.jpmorganchase.com/ir/quarterly-earnings
  - https://www.jpmorganchase.com/newsroom/press-releases/2026/jpmorganchase-announces-cfo-transition
  - https://www.jpmorganchase.com/newsroom/press-releases/2026/jpmorganchase-declares-common-stock-dividend-december-2026
  - https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000019617
  - https://www.sec.gov/data-research/sec-markets-data/spreads-depth-individual-security
  - https://www.jpmorganchase.com/about/our-leadership
---

## 1. What it is

`JPM` is the common stock of JPMorgan Chase & Co., the largest U.S. banking institution by assets. The firm runs three client segments. Consumer & Community Banking handles retail deposits, credit cards, mortgages, and auto loans. The Commercial & Investment Bank covers investment banking, markets trading, payments, and wholesale lending. Asset & Wealth Management managed 5.2 trillion USD in assets as of Q3 2026.

`JPM` trades on the New York Stock Exchange (`NYSE`) in USD during standard U.S. equity hours (09:30 to 16:00 Eastern Time), plus extended sessions. Liquidity is deep: over the 252 trading days through `2026-12-24`, median daily dollar volume reached 2,612.21 million USD. `registry/tickers/JPM.yaml` models its effective half-spread cost at 1.93 bps since `2013-01-01`, sourced from SEC market-structure spread data.

Across the tax regimes in `open_familyoffice/tax.py`, `JPM` is a U.S. domestic common stock rather than an offshore fund. Qualified dividends and long-term capital gains qualify for U.S. preferential rates for eligible U.S. holders. Non-U.S. holders face U.S. dividend withholding tax (30% statutory, reduced to 15% under standard treaties such as the U.S.–UK treaty) plus home capital-gains rules.

## 2. Who runs it

- **Jamie Dimon (Chairman and Chief Executive Officer).** Dimon became Chief Executive Officer on December 31, 2005, and Chairman on December 31, 2006. That followed the 2004 merger of Bank One Corporation into JPMorgan Chase, where he served as Bank One's Chairman and CEO from 2000 to 2004. Earlier, he served as President of Citigroup and Travelers Group before leaving in 1998. Under his tenure, JPMorgan Chase acquired Bear Stearns and Washington Mutual in 2008 and First Republic Bank in 2023. Regulatory settlements during his tenure include the 2012 "London Whale" enforcement actions and 2013 mortgage-backed securities settlements (`sec-edgar`, CIK `19617`).
- **Jeremy Barnum (Chief Financial Officer, transitioning to Vice Chairman).** Barnum became Chief Financial Officer in May 2021 after an internal promotion from Head of Global Research. Earlier, he led finance as CFO of the Corporate & Investment Bank and joined J.P. Morgan in 1994. On November 17, 2026, JPMorgan Chase announced via Form 8-K and press release that Barnum will step down as CFO after Q1 2027 earnings. He will transition to Vice Chairman through early 2028 to advise Dimon.
- **Bregje de Best (Incoming Chief Financial Officer).** On November 17, 2026, the firm named de Best, then CFO of the Commercial & Investment Bank, to succeed Barnum as firmwide CFO. She joins the Operating Committee following Q1 2027 earnings in April 2027.
- **Board governance.** Dimon holds both the Chairman and CEO roles, with an independent Lead Director overseeing executive sessions. In early December 2026, the board elected former U.S. House Speaker Paul Ryan to the Board of Directors and its Risk Committee.
- **Insider filings (`sec-insiders`, CIK `19617`).** Our store holds 582 daily aggregate Form 4 rows through `2026-11-13`. Because `sec-insiders` aggregates daily filings without individual officer names, we report firmwide totals. In 2026 through `2026-11-13`, the store records zero open-market insider buys and several planned Rule 10b5-1 officer sales from April through September. The largest day was 55.30 million USD across eight officer filings on `2026-04-15`. In Q4 2026 through `2026-11-13`, the store records zero open-market buys or sales, with only routine grant or vesting filings on `2026-10-01`, `2026-10-15`, and `2026-11-13`.

**Hindsight.** Reading Dimon's twenty-year tenure today benefits from knowing how the 2008 and 2023 acquisitions played out. A strong historical management record describes the past and does not establish a forward trading edge.

## 3. The data

`registry/tickers/JPM.yaml` registers eight datasets for `JPM`: `yahoo-finance`, `sec-edgar` and `sec-xbrl` (CIK `19617`), `sec-insiders`, `sec-13f-filers` and `sec-13f-filer-sizes` (CUSIP `46625H100`), `alpha-vantage-earnings`, and `index-history`. News sentiment uses `gdelt` with aliases `jpmorgan` and `jp morgan`.

**Survivorship:** Selecting `JPM` today reflects four decades of survival and consolidation across Chemical Bank, Chase Manhattan, J.P. Morgan, Bank One, Bear Stearns, Washington Mutual, and First Republic. Historical return statistics overstate the return of an average 1980 U.S. money-center bank.

Key data limits in our local copy:

- **Adjusted-close reinvestment assumption.** `yahoo-finance` total returns assume frictionless dividend reinvestment at the ex-date close, ignoring dividend withholding tax.
- **Aggregate insider series.** `sec-insiders` drops individual executive identities, so we cannot separate Dimon or Barnum trades from other Section 16 officers in backtests.
- **Missing bank-specific balance-sheet series.** Our store lacks quarterly Call Report / FR Y-9C deposit betas, Common Equity Tier 1 (CET1) ratios, unrealized securities marks, and net charge-off rates. These fields are `wanted:` candidates for future bank-fundamental strategies.
- **GDELT coverage lag.** The `gdelt` series for `JPM` runs through `2026-12-13` (74 days in 2026Q4), eleven calendar days short of `data_through`.

## 4. How it behaves

From `scripts/ticker_profile.py JPM`, our `yahoo-finance` history spans `1980-03-17` to `2026-12-24` (11,790 daily bars, 11,789 returns, 46.8 years). Median bar spacing is 1.0 trading day, with zero gaps exceeding 7 days (the longest gap is 7 days across the September 2001 market closure).

- **Return, risk, and tail profile.** `JPM` compounded at 13.00% a year with 34.85% annualized volatility and a Sharpe ratio over `DTB3` of 0.41 ± 0.15. Daily returns show positive skew (0.44) and heavy tails (kurtosis 17.46). Hill tail exponents are 2.69 ± 0.11 (lower) and 2.44 ± 0.10 (upper).
- **Major drawdowns.** The largest drawdown was 74.02% from `2000-03-23` to `2002-10-09`, recovering in 1,575 trading days after Enron, WorldCom, and telecom credit losses. Later crisis drawdowns were 68.15% in 2007–2009 (`2007-05-09` to `2009-03-09`) and 43.63% in March 2020 (`2020-01-02` to `2020-03-23`). The 2021–2022 bear market cut 38.77% (`2021-10-22` to `2022-10-11`), and autumn 2026 pulled back 20.08% (`2026-08-12` to `2026-12-15`).
- **2026 price level.** `JPM` closed at 311.50 USD on `2026-12-24`, down 14.70% from its `2026-08-12` all-time closing high of 365.18 USD. That left 2026 YTD total return at -1.47% and Q4 2026 total return at -5.37%.
- **Autocorrelation and seasonality.** Lag-1 return autocorrelation is mildly negative (-0.034 versus 0.009 Bartlett SE), while lag-5 (+0.005) and lag-21 (-0.015) sit near zero. Absolute-return autocorrelations are high (0.312 at lag 1, 0.274 at lag 5, 0.196 at lag 21), confirming strong volatility clustering. Across calendar months, January (+0.175% ± 0.078%) and April (+0.162% ± 0.071%) show the highest mean daily returns, while September (-0.096% ± 0.077%) is the only negative month.
- **Market conditions and benchmarks.** Across the four `VIXCLS`/`T10Y2Y` conditions, mean daily returns peak in conditions 1 (+0.112% ± 0.031%, std 1.665%) and 2 (+0.102% ± 0.036%, std 1.986%). Returns turn slightly negative in condition 3 (-0.013% ± 0.070%, std 2.393%) and carry double the dispersion in condition 4 (+0.082% ± 0.071%, std 3.161%). Against benchmarks, `JPM` is a high-beta equity proxy (`SPY` correlation 0.696, Newey-West beta 1.34 ± 0.05) with a negative bond beta (`AGG` correlation -0.126, beta -0.85 ± 0.20). Gold exposure is near zero (`GLD` correlation -0.044, beta -0.08 ± 0.05) and crypto linkage is weak (`BTC-USD` correlation 0.159, beta 0.07 ± 0.02). The latest dependency graph build records no usable edge for `JPM`.

## 5. What drives it

Four structural mechanisms govern `JPM` equity returns:

1. **Deposit market power and duration hedging.** Drechsler, Savov & Schnabl (2017) ([`deposits-channel-monetary-policy.md`](../literature/deposits-channel-monetary-policy.md)) show that banks with local deposit market power widen deposit spreads when policy rates rise. Drechsler, Savov & Schnabl (2021) ([`banking-on-deposits-maturity-transformation.md`](../literature/banking-on-deposits-maturity-transformation.md)) show that banks match deposit expense betas (near 0.34–0.35) to fixed-rate asset income betas one-for-one. That hedge neutralizes net interest-rate duration under normal conditions and explains `JPM`'s negative beta (-0.85) to `AGG`.
2. **Rate-surprise valuation shocks.** English, Van den Heuvel & Zakrajšek (2018) ([`interest-rate-risk-bank-equity.md`](../literature/interest-rate-risk-bank-equity.md)) show that bank equity prices fall after unanticipated FOMC rate hikes and yield-curve steepening. Core-deposit-heavy banks fall more because depositors shift cash into higher-yielding funds. Multi-month rate trends therefore mix competing margin, discount-rate, and deposit-sorting effects.
3. **Too-big-to-fail size pricing and post-2008 capital buffers.** Gandhi & Lustig (2015) ([`bank-size-anomalies.md`](../literature/bank-size-anomalies.md)) document that the largest U.S. commercial banks earned lower risk-adjusted returns than smaller banks during 1970–2005. Implicit systemic guarantees absorbed tail risk and lowered required equity returns. Post-2010 G-SIB capital surcharges, annual Federal Reserve stress tests, and `JPM`'s fee businesses complicate whether that discount persists today.
4. **Credit-cycle and capital-markets beta.** `JPM` earns large non-interest fees in underwriting, M&A, markets trading, and asset management alongside consumer cards and wholesale loans. High-yield credit spreads (`BAMLH0A0HYM2`), equity volatility (`VIXCLS`), and broad market direction (`SPY`) dominate its drawdowns.

## 6. What the project knows

Before this deep dive, no dedicated `jpm-*` strategy existed in `registry/strategies/`. Two existing strategies from the `IBKR` deep dive include `JPM` as a peer or rotation leg:

- `ibkr-financial-stack-rotation` (`rejected`): 12-month momentum rotation across `IBKR`, `SCHW`, `JPM`, `GS`, and `MS` earned +7.97%/yr with 18.82% volatility, a net Sharpe of +0.30, and a -70.20% maximum drawdown.
- `ibkr-jpm-broker-vs-money-center-bank` (`rejected`): relative-strength duel between `IBKR` and `JPM` earned +7.91%/yr with 17.36% volatility, a net Sharpe of +0.31, and a -59.48% maximum drawdown.

No prior `registry/draws/` entry targeted `JPM` directly.

## 7. This quarter

### The quarter's news

Four material corporate events shaped `JPM` during Q4 2026 (through `2026-12-24`):

- **2026-10-13 (before open, session `2026-10-13`):** JPMorgan Chase reported Q3 2026 net income of 15.3 billion USD (EPS 5.57 USD, up 10% YoY). Managed revenue reached 50.9 billion USD (+8%) and net interest income hit 27.1 billion USD (+13%) with 20% ROTCE. Share buybacks slowed to 1 billion USD (Q3 2026 earnings release and Form 8-K, October 13, 2026). From `scripts/ticker_news.py JPM`, `JPM` fell -0.86% on the session (-0.85% less `SPY`).
- **2026-11-17 (session `2026-11-17`):** The firm named Bregje de Best to succeed Jeremy Barnum as CFO after Q1 2027 earnings (Form 8-K, November 17, 2026). Barnum will become Vice Chairman through early 2028. `JPM` fell -2.44% (-1.42% less `SPY`).
- **2026-12-08 (session `2026-12-08`):** The board declared a 1.65 USD quarterly common dividend (press release, December 8, 2026). It is payable January 31, 2027, to holders of record on January 6, 2027. `JPM` fell -1.03% (-1.48% less `SPY`).
- **2026-12-18 (session `2026-12-18`):** JPMorgan Chase scheduled its Q4 and full-year 2026 earnings call for January 14, 2027 (press release, December 18, 2026). `JPM` rose +1.11% (-0.37% less `SPY`).

In `gdelt` (74 covered days in 2026Q4 through `2026-12-13`), `JPM` recorded 6,014 mentions, an 8.7 per 10,000 share of `_all` articles. That sits well below the 2024–2025 quarterly range of 15.6 to 42.1. Emotion intensities rose modestly relative to 2026Q3: anger 2.43 (vs. 1.87), fear 1.80 (vs. 1.16), sadness 6.01 (vs. 5.63), and anticipation 0.71 (vs. 0.60). The busiest day of Q4 was `2026-10-14` (245 mentions, the day after Q3 earnings), followed by `2026-10-01` (232), `2026-10-21` (206), `2026-10-20` (198), and `2026-10-22` (194). Mention volume is thin relative to 2024 peaks and reflects both firm news and J.P. Morgan research citations matched by the `jpmorgan` and `jp morgan` aliases.

### Ahead

- **2027-01-06:** Record date for the 1.65 USD quarterly common dividend (payable `2027-01-31`).
- **2027-01-14:** Scheduled Q4 and full-year 2026 earnings release and conference call (led by Dimon and Barnum).
- **February 2027:** Annual JPMorgan Chase Investor Day (expected 2027 NII and expense guidance).
- **April 2027:** Q1 2027 earnings release and formal CFO handover from Jeremy Barnum to Bregje de Best.

## 8. Ideas

- **Volatility-managed `JPM` trend:** Scale `JPM` trend exposure inversely by realized volatility to exploit volatility clustering (abs lag-1 autocorrelation 0.312) and cap 68%–74% crisis drawdowns. *Source:* `docs/tickers/JPM.md` and `docs/literature/volatility-managed-portfolios.md`. *Refutation test:* Fails if net Sharpe does not exceed `JPM` buy-and-hold (+0.41) or fails DSR/StepM. `data_through: 2026-12-24`.
- **`JPM` versus `TLT` negative-beta barbell:** Rotate or risk-weight between `JPM` and `TLT` using trend/momentum to harvest `JPM`'s -0.85 beta to `AGG` and deposit-hedged duration profile. *Source:* `docs/literature/banking-on-deposits-maturity-transformation.md` and `docs/tickers/JPM.md`. *Refutation test:* Fails if net Sharpe does not beat `1/N` or collapses out of sample after 2021. `data_through: 2026-12-24`.
- **`JPM` versus `GLD` cyclical-gold barbell:** Pair `JPM` with `GLD` (correlation -0.044) via dual-momentum rotation to separate credit-expansion regimes from financial-stress regimes. *Source:* `docs/tickers/JPM.md` and `docs/literature/bank-size-anomalies.md`. *Refutation test:* Fails if net Sharpe lags `1/N` or fails StepM/post-source OOS tests. `data_through: 2026-12-24`.
- **Credit-spread regime gate (`BAMLH0A0HYM2`):** Hold `JPM` only when high-yield spreads stay tight and `JPM` trends up, exiting before credit-cycle drawdowns like 2000–2002 and 2008. *Source:* `docs/tickers/JPM.md` and `docs/literature/bank-size-anomalies.md`. *Refutation test:* Fails if credit-spread filtering underperforms simple `JPM` trend on net Sharpe and drawdown. `data_through: 2026-12-24`.
- **Yield-curve slope regime (`T10Y2Y`):** Test whether `JPM` earns higher risk-adjusted returns when the 10Y–2Y curve stays positive, directly testing English, Van den Heuvel & Zakrajšek (2018). *Source:* `docs/literature/interest-rate-risk-bank-equity.md`. *Refutation test:* Fails if curve-gated `JPM` underperforms unconditional `JPM` or `JPM` trend. `data_through: 2026-12-24`.
- **Money-center peer momentum duel (`JPM` vs. `GS`/`BAC`/`MS`/`WFC`):** Test cross-sectional momentum among the largest U.S. banks to see whether `JPM` leads peers through stress cycles. *Source:* `docs/literature/bank-size-anomalies.md`. *Refutation test:* Fails if peer rotation underperforms `1/N` after transaction costs. `data_through: 2026-12-24`.
- **Short-term pullback mean reversion in uptrends:** Exploit `JPM`'s negative lag-1 autocorrelation (-0.034) by buying short-term pullbacks only while `JPM` trades above its 200-day moving average. *Source:* `docs/tickers/JPM.md`. *Refutation test:* Fails if net Sharpe trails `JPM` buy-and-hold or costs erase the signal. `data_through: 2026-12-24`.
