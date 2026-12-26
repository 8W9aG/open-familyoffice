---
ticker: IBKR
written: 2026-12-26T08:15:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  Interactive Brokers Group (IBKR) is a global automated electronic broker whose
  revenues split between net interest income, commissions, and securities lending.
  Nearly twenty years of daily prices show high long-run compounding (+14.33%/yr),
  a negative bond beta (-0.74 to AGG), and a deep 2008-2009 drawdown (-63.66%).
  Registered daily data captures price, volume, 8-K filings, and Form 4 trades,
  but cannot observe monthly DARTs, client equity, or margin loan balances.
sources:
  - https://www.sec.gov/edgar/browse/?CIK=0001381197
  - https://investors.interactivebrokers.com/
  - https://doi.org/10.1111/jofi.13467
  - https://doi.org/10.1093/qje/qjx019
  - https://doi.org/10.1016/S0304-405X(02)00206-4
  - https://www.businesswire.com/
---

## 1. What it is

Interactive Brokers Group, Inc. (`IBKR`, CUSIP `45841N107`, SEC CIK `0001381197`) is a U.S.-domiciled automated global electronic broker listed on the NASDAQ Global Select Market. The company executes, clears, and settles equities, options, futures, FX, bonds, and digital assets globally. Clients include active retail traders, hedge funds, proprietary groups, and introducing brokers.

Interactive Brokers operates under an umbrella partnership structure (`IBG LLC`). Public Class A shareholders hold an economic stake alongside founder-controlled `IBG Holdings LLC`. The firm earns revenue from three streams. These are net interest income on margin loans and client cash, execution and clearing commissions, and securities lending fees. In Q3 2026, adjusted net revenues reached \$1.87 billion at a 78% pre-tax margin. Net interest income totaled \$1.15 billion and securities lending contributed \$426 million. The company executed a 4-for-1 forward stock split in June 2025.

`IBKR` trades in USD during standard U.S. equity hours (09:30 to 16:00 ET) plus extended sessions. Over the trailing 252 trading days through `2026-12-24`, median daily volume stood at 4.46 million shares (\$360.7 million per day). That liquidity places it among major U.S. financial equities. Under `open_familyoffice/tax.py`, U.S. C-corporation dividends qualify for preferential treatment when holding-period rules apply. UK and Australian residents face 15% U.S. dividend withholding under treaty plus local capital-gains rules.

## 2. Who runs it

Founder Thomas Peterffy controls Interactive Brokers alongside long-tenured internal executives. The company's DEF 14A proxy statements and SEC filings under CIK `0001381197` document this structure.

- **Thomas Peterffy (Founder and Chairman):** Founded the predecessor market-making firm on the American Stock Exchange in 1977 and pioneered automated continuous options market making. He served as Chief Executive Officer for decades before transitioning to Chairman while retaining controlling voting and economic power through `IBG Holdings LLC`.
- **Milan Galik (Chief Executive Officer and President):** Promoted internally. He joined Interactive Brokers in 1990 as a software developer recruited by Thomas Peterffy. In 1991, he launched the German derivatives desk in Frankfurt and later rose through engineering to succeed Peterffy as CEO.
- **Paul J. Brody (Chief Financial Officer, Treasurer, Secretary, and Director):** Promoted internally. He joined the firm in 1987 as Treasurer overseeing clearing and financial controls and became CFO in 2003. Earlier, he worked in commodity trading and credit management at Mocatta Metals Corp and later served as Vice Chairman of The Options Clearing Corporation.

From `sec-insiders` (`1381197`, `2007-07-31` through `2026-12-02`), our store records 884 Form 4 filing days. Insiders bought \$11.79 million across 26 days and sold \$1,414.79 million across 794 days. In 2026 through `2026-12-02`, insiders filed on 16 days with \$0.02 million in planned director purchases (10 days) and \$34.79 million in sales (4 days). Ongoing sales reflect scheduled Rule 10b5-1 plans and periodic `IBG Holdings LLC` membership redemptions rather than open-market distress.

**Hindsight.** Leadership continuity and multi-decade software engineering tenure explain the firm's 78% pre-tax margin in retrospect, not as a guaranteed future edge.

## 3. The data

`registry/tickers/IBKR.yaml` registers four datasets:

- `yahoo-finance` (`IBKR`): 4,943 split- and dividend-adjusted daily OHLCV bars from `2007-05-04` to `2026-12-24`, with zero gaps longer than five days (longest five-day gap was Hurricane Sandy, `2012-10-26` to `2012-10-31`).
- `sec-edgar` (`1381197`): 42 Item 2.02 earnings 8-K timestamps from `2017-10-17` to `2026-10-15T20:01:15+00:00`.
- `sec-xbrl` (`1381197`): Point-in-time SEC XBRL financial statement facts.
- `sec-insiders` (`1381197`): 884 daily Form 4 transaction summaries from `2007-07-31` to `2026-12-02`.

It also tracks `wikipedia-pageviews` (`Interactive_Brokers`, 4,196 daily bars from `2015-07-02`).

**Survivorship:** `IBKR` is a surviving S&P 500 constituent and dominant electronic broker. Single-ticker backtests over its history embed survivorship bias relative to failed or acquired broker-dealers.

Our registered datasets cannot observe monthly Daily Average Revenue Trades (DARTs), ending client equity, client credit balances, margin loan balances, or securities-lending fee splits. Adding monthly brokerage operating metrics (`IBKR` press releases) and Fed funds rate spreads would directly measure the revenue drivers behind price moves.

## 4. How it behaves

From `2007-05-04` to `2026-12-24` (4,943 bars, 4,942 returns), `IBKR` compounded at 14.33% per year (split-adjusted \$5.97 to \$82.87). Annual volatility was 35.33%, giving a Sharpe ratio of 0.51 ± 0.23 over `DTB3`. Its largest drawdown was 63.66% from `2008-02-01` to `2009-03-09`, requiring 2,115 trading days to recover. Following the 2022–2026 rate hikes, `IBKR` gained +328.86% from `2021-12-31` to `2026-12-24`. It reached an all-time adjusted high of \$97.92 on `2026-08-25` before pulling back 15.37% through `2026-12-24` (+29.49% YTD, −2.80% in Q4 2026).

Daily returns show mild negative skew (−0.13), heavy kurtosis (10.64), and fat tails (Hill α lower 2.52 ± 0.16, upper 2.64 ± 0.17). Raw lag-1 autocorrelation is −0.033 (Bartlett SE 0.014), indicating mild next-day reversal. Absolute-return autocorrelation is strong at lag 1 (0.258), lag 5 (0.201), and lag 21 (0.140). Calendar means are strongest on Tuesdays (+0.155% ± 0.067%) and in November (+0.243% ± 0.123%).

Across `VIXCLS` and `T10Y2Y` market conditions, `IBKR` earns +0.103%/day in Condition 1 (45.5% of days) and +0.105%/day in Condition 2 (43.9% of days). It drops −0.686%/day (±0.408%) in Condition 3 (high volatility with an inverted curve, 1.9% of days). In Condition 4 (8.7% of days), it averages −0.022%/day.

Benchmark exposures reveal a distinctive macro profile. `IBKR` carries a 1.08 ± 0.04 beta to `SPY` (correlation 0.601) and a **negative −0.74 ± 0.19 beta to `AGG`** (correlation −0.113). Exposure to `GLD` is near zero (correlation −0.023, beta −0.04 ± 0.05), while comovement with `BTC-USD` is modest (correlation 0.194, beta 0.11 ± 0.01). The latest dependency graph build reports no usable causal edge for `IBKR`.

## 5. What drives it

Three structural mechanisms drive `IBKR` fundamentals and share returns:

- **The deposits channel and net interest margin.** [Drechsler, Savov and Schnabl (2017)](../literature/deposits-channel-monetary-policy.md) show that financial intermediaries widen spreads on liquid client balances when the federal funds rate rises. Net interest income generates roughly 61% of `IBKR`'s adjusted net revenue. Rate hikes lift earnings directly while hurting long-duration bonds, producing `IBKR`'s −0.74 beta to `AGG`.
- **Execution quality and dual-tier routing.** [Schwarz, Barber, Huang, Jorion and Odean (2025)](../literature/actual-retail-price-equity-trades.md) place 85,000 simultaneous market orders across U.S. brokers, including `IBKR Pro` and `IBKR Lite`. They document 7 to 46 bps round-trip execution cost dispersion driven by off-exchange wholesalers. `IBKR`'s direct smart-routing model attracts high-volume professional and active retail accounts without relying on payment for order flow.
- **Securities lending and speculative turnover.** [D'Avolio (2002)](../literature/market-for-borrowing-stock.md) shows that hard-to-borrow "loan specials" (roughly 9% of stocks, averaging 4.30%/yr) surge when turnover and disagreement spike. This explains `IBKR`'s \$426 million Q3 2026 securities-lending revenue and why trading surges soften drawdowns once volatility stabilizes.

## 6. What the project knows

Ten strategies in `registry/strategies/` trade `IBKR` (nine `candidate`, one `rejected`):

- `ibkr-gld-broker-gold-barbell` (`candidate`, StepM pass): +11.63%/yr, Sharpe +0.690 (vs `1/N` +0.675), max DD −36.85%, DSR 0.999.
- `ibkr-btc-speculative-velocity-switch` (`candidate`, StepM pass): +12.65%/yr, Sharpe +0.652 (vs `1/N` +0.782), max DD −45.87%, DSR 0.998.
- `ibkr-qqq-broker-vs-nasdaq-core` (`candidate`, StepM pass): +11.25%/yr, Sharpe +0.625 (vs `1/N` +0.351), max DD −28.56% (vs −82.96%), DSR 0.999, exposure null `p = 0.020`.
- `ibkr-blk-trading-vs-passive-aum` (`candidate`): +9.78%/yr, Sharpe +0.493, max DD −46.57%, DSR 0.994.
- `ibkr-tlt-rate-regime-switch` (`candidate`): +8.47%/yr, Sharpe +0.465, max DD −38.86%, DSR 0.988.
- `ibkr-schw-brokerage-duel` (`candidate`): +9.74%/yr, Sharpe +0.432 (post-2022 OOS +1.084 vs +0.976), max DD −66.18%, DSR 0.996.
- `ibkr-gs-electronic-vs-bulge-bracket` (`candidate`): +7.39%/yr, Sharpe +0.392, max DD −61.70%, DSR 0.979.
- `ibkr-jpm-broker-vs-money-center-bank` (`candidate`): +7.91%/yr, Sharpe +0.305, max DD −59.48%, DSR 0.981.
- `ibkr-financial-stack-rotation` (`candidate`): +7.97%/yr, Sharpe +0.296, max DD −70.20%, DSR 0.978.
- `ibkr-vix-vol-managed-trend` (`rejected`): +4.73%/yr, Sharpe +0.288 (vs buy-and-hold +0.550), max DD −52.55%, DSR 0.896.

No earlier draw targeted `IBKR` before its onboarding in Q4 2026.

## 7. This quarter

### The quarter's news

Three scheduled disclosures drove `IBKR` in Q4 2026 through `2026-12-24`:

- **Q3 2026 earnings (`2026-10-15` after close, session `2026-10-16`):** Filed on Form 8-K Item 2.02 at `2026-10-15T20:01:15+00:00`. Adjusted net revenues rose 16% YoY to \$1.87 billion, net interest income rose 19% to \$1.15 billion, and adjusted diluted EPS hit \$0.67. Accounts reached 5.58 million (+35% YoY) with \$964.7 billion in client equity, while DARTs eased to 4.27 million. `IBKR` rose +2.25% (+1.96% less `SPY`) on `2026-10-15` and fell −3.88% (−2.78% less `SPY`) on `2026-10-16`.
- **October 2026 brokerage metrics (`2026-11-02`):** Reported 4.306 million DARTs (+5% MoM, −4% YoY) and \$928.6 billion in client equity (+19% YoY, −4% MoM). Accounts reached 5.678 million (+34% YoY), margin loans hit \$106.8 billion (+31% YoY), and credit balances totaled \$180.5 billion. `IBKR` fell −2.69% (−2.21% less `SPY`) on `2026-11-02`.
- **November 2026 brokerage metrics (`2026-12-01`):** Reported 5.162 million DARTs (+21% YoY, +20% MoM) and 5.830 million accounts (+35% YoY). Client equity was \$899.5 billion (+17% YoY), margin loans were \$91.8 billion (+10% YoY), and credit balances were \$175.5 billion. `IBKR Pro` U.S. Reg-NMS all-in execution cost averaged 2.3 bps vs VWAP. `IBKR` fell −3.67% (−4.50% less `SPY`) on `2026-12-01`.

`gdelt` has no historical mention series for `IBKR` yet, so media-emotion statistics are unavailable for Q4 2026.

### Ahead

Interactive Brokers reports December 2026 monthly brokerage metrics in early January 2027. Q4 and full-year 2026 earnings follow in mid-January 2027 (prior year Q4 8-K filed `2026-01-20` after close). Federal Reserve FOMC rate decisions in Q1 2027 remain the primary macro catalyst. Each 25 bps policy-rate cut directly trims net interest spreads on \$175.5 billion of client credit balances and \$91.8 billion of margin loans.

## 8. Ideas

- **Test a Federal Funds rate-slope filter on `IBKR` vs `TLT`.** Source: [Drechsler, Savov and Schnabl (2017)](../literature/deposits-channel-monetary-policy.md). Refutation test: hold `IBKR` when trailing 63-day `DTB3` change is non-negative and `TLT` when policy rates fall, checking whether rate-level conditioning beats static `1/N` Sharpe (+0.470) after costs. `data_through: 2026-12-24`.
- **Test a short-term volatility-spike reversal entry on `IBKR`.** Source: `docs/tickers/IBKR.md` section 4 (`−0.033` lag-1 autocorrelation and `VIXCLS` gate failure). Refutation test: check whether adding `IBKR` exposure after `VIXCLS` peaks and reverts below its 21-day high outperforms buy-and-hold Sharpe (+0.550) out of sample. `data_through: 2026-12-24`.
- **Ingest monthly DARTs and margin-balance releases as a fundamental signal.** Source: [D'Avolio (2002)](../literature/market-for-borrowing-stock.md) and `IBKR` monthly press releases. Refutation test: test whether positive YoY surprises in DARTs and margin loans predict next-month `IBKR` excess returns over `SCHW` with a positive t-statistic after costs. `data_through: 2026-12-24`.
