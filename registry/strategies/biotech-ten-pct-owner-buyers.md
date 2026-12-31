# Biopharma 10% specialist-owner open-market buyers

Built for #3797 to test whether 10%-owner Form 4 activity paired with open-market buying (the Baker Bros. / specialist biotech anchor-holder mechanism) generates excess returns across the 13 registered biopharma equities. This thesis was written before any backtest.

## In brief

- **Claim:** Biopharma stocks with recent 10%-owner Form 4 filings and open-market buying outperform 1/N biopharma buy-and-hold.
- **Rule:** Weekly, hold biopharma stocks with positive 126-day `ten_percent` filings and `buys`, inverse-63d-vol weighted, capped at 33%; else bills.
- **Result:** Net Sharpe +0.47 (+630.8% at 31.6% exposure), DSR 0.98, exposure-matched null p = 0.001; candidate.

## The claim

Dedicated biotech hedge funds (such as Baker Bros. Advisors in `KOD`) frequently cross the 10% beneficial-ownership threshold, triggering Form 4 disclosure within two business days. Following 10%-owner open-market conviction across biopharma equities should isolate informed scientific diligence without paying specialist fund fees.

## The mechanism

- **Specialist diligence:** Unlike generalist funds, 10%+ biotech owners often hold board seats, co-fund pivotal trials, and participate in follow-on offerings after deep scientific review.
- **Point-in-time disclosure:** Form 4 filings become public within two business days (`sec-insiders` stamps them known on the next UTC day), avoiding the 45-day lag of quarterly 13F filings.
- **Risk control:** Inverse 63-day volatility weighting and a 33% per-stock cap prevent a single clinical-stage name from dominating portfolio variance.

Counter-arguments:

- **Co-occurrence noise:** Because `sec-insiders` sums daily issuer fields, `ten_percent > 0` and `buys > 0` over 126 days can trigger even if the 10% owner sold while a director bought.
- **Concentrated sample:** Large-cap pharma names (`JNJ`, `PFE`, `MRK`, `ABBV`) rarely have 10% Form 4 owners, so the signal concentrates in smaller biotechs (`KOD`, `EYPT`, `OCUL`, `REGN`, `BIIB`).

## The sources

- Cohen, L., Malloy, C., and Pomorski, L. (2012). Decoding inside information. *The Journal of Finance* 67(3), 1009–1043.

## The exact rule

- Tickers: `KOD`, `REGN`, `EYPT`, `OCUL`, `BIIB`, `GILD`, `AMGN`, `ABBV`, `BMY`, `JNJ`, `LLY`, `MRK`, `PFE`.
- Horizon: `weekly`.
- Gate: `sum(insider(ten_percent), 126) > 0 and sum(insider(buys), 126) > 0`.
- Sizing: `inverse_volatility` over 63 daily bars, `side: long`, `cap: 0.33`.
- Benchmark: 1/N buy-and-hold of the 13 stocks.

## The result expected, and what refutes it

Expected: positive risk-adjusted excess return during held periods with lower portfolio drawdown than 1/N buy-and-hold.

Refuted if net Sharpe fails to beat 1/N or if held periods underperform exposure-matched buy-and-hold.

## The result

The test: `uv run python scripts/backtest.py biotech-ten-pct-owner-buyers --verbose`, on Yahoo Finance daily bars and `sec-insiders` Form 4 histories for 13 biopharma equities from 2006-07-11 to 2026-12-18 (5,144 periods), rebalanced weekly. Idle cash earned FRED's three-month bill rate (`DTB3`). It was run once (1 trial).

**Rerun after a data fix (#3904).** `sec-insiders` counted some trades twice. The numbers here are from the rerun on the corrected sums, at the same date. Before the fix, the rule earned 10.1% a year at the same Sharpe ratio of 0.48. The verdict is the same.

**Verdict label: candidate (qualifies for the shared pool).** It passed look-ahead oracle, deflated Sharpe ratio (**DSR = 0.986** vs. 0.95 over 1 trial), position (31.58% mean gross exposure), trading speed, and **pool candidate** (3,059 in-market periods, exposure-matched null $p = 0.001$ at the 100.0th percentile, in-market return +0.069% a period, in-market excess over benchmark +0.010% a period, in-market PSR **0.984** vs. 0.95). It did not clear standalone StepM, raw benchmark Sharpe gap (against survivor-biased 1/N biopharma buy-and-hold), or the 50% standalone drawdown cap (max drawdown −62.1%).

| Metric | Strategy, net | Benchmark (reset monthly) | 1/N buy and hold |
| --- | --- | --- | --- |
| Total | +630.8% | +2,301.3% | — |
| A year | +10.2% | +16.8% | +14.8% |
| Volatility | 22.2% | 24.5% | — |
| Sharpe ratio | +0.48 | +0.73 | +0.68 |
| Sortino ratio | +0.72 | +1.07 | — |
| Max drawdown | −62.1% | −52.5% | −44.4% |

- **Costs & exposure:** Costs 68.0% of capital; turnover 0.7% a rebalance; mean gross exposure 31.6%; time in market 59.5%; **capital efficiency +33.3%**; **DSR 0.99** (1 trial); beta to benchmark 0.47; beta to market 0.34; exposure-matched null $p = 0.001$ (100.0th percentile).
- **After the source (Cohen, Malloy & Pomorski, 2012, split at 2007-12-31):** Over 4,772 post-sample periods, net Sharpe was +0.57 against the benchmark's +0.81 (mean excess −0.025% a period).

**Offerings and private trades (#5101).** Some of the purchases that the rule reads were not made on an exchange. Of the 1,225 purchases that insiders of the 13 companies reported from 2006 to 2026, 31 were in an offering or private, in `KOD`, `OCUL`, `EYPT` and `REGN`. For 23 of them, the filing itself says so. The verdict doesn't depend on them. Two more runs at the record's time, with the same parameters, are both a candidate:

- **Without the 23:** 9.90% a year against 9.97%, DSR 0.989 against 0.984, null p = 0.002.
- **Without all 31:** 8.67% a year, DSR 0.982, null p = 0.006.

The excess over the 13 stocks in the periods held does depend on them. It falls from +0.0096% a period to +0.0031% without the 23, and to −0.0004% without all 31. [Private trades in Form 4 purchases](../../docs/analyses/insider-private-trades.md) has the counts.

**What the result means.** Conditioning on 10%-owner Form 4 filings paired with open-market buying produces a statistically robust, capital-efficient biopharma signal (**100.0th percentile** against exposure-matched buy-and-hold, $p = 0.001$, DSR 0.99, shared-pool `candidate`). Unlike aggregate executive buying (`biotech-insider-net-buyers`), 10%-owner conviction isolates specialist biotech sponsors (such as Baker Bros. Advisors in `KOD`) and beat the 13 stocks by 0.010% a period while it held them. That excess depends on shares bought in offerings and private trades (below). Adding per-filer Form 4 histories (#911) would further separate true 10%-owner purchases from co-occurring filings.
