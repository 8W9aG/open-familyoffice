# Biopharma net open-market insider buyers in an uptrend

Built for #3797 to test Form 4 open-market insider buying across the 13 registered biopharma equities (`KOD`, `REGN`, `EYPT`, `OCUL`, `BIIB`, `GILD`, `AMGN`, `ABBV`, `BMY`, `JNJ`, `LLY`, `MRK`, `PFE`). This thesis was written before any backtest.

## In brief

- **Claim:** Biopharma stocks with net open-market insider buying and positive price trend outperform on a risk-adjusted basis.
- **Rule:** Weekly, hold biopharma stocks where 126-day Form 4 buys exceed sells and price is above its 200-day mean, inverse-63d-vol weighted, capped at 33%; else bills.
- **Result:** Net Sharpe +0.19 vs. +0.73 (2006–2026), max drawdown −52.3% vs. −52.5%; rejected.

## The claim

In biopharmaceutical equities, corporate insiders and specialist 10% owners possess deep visibility into clinical-trial enrollment, regulatory dialogue, and commercial demand. Restricting holdings to biopharma stocks where open-market Form 4 purchases exceed sales over the prior six months—and waiting for the stock to close above its 200-day moving average—should capture information-driven buying while avoiding falling knives after clinical failures.

## The mechanism

- **Information asymmetry in biotech:** Drug development milestones create wider valuation dispersion than standard industrial earnings. Lakonishok and Lee (2001) and Cohen, Malloy and Pomorski (2012) show that open-market insider purchases (especially non-routine ones) predict positive abnormal returns.
- **Trend confirmation:** Insiders often buy into steep drawdowns after clinical setbacks; requiring `price > mean(price, 200)` avoids catching deteriorating franchises while keeping the book in Treasury bills during sector bear markets.
- **Inverse-volatility cap:** Weighting inversely by 63-day volatility and capping each position at 33% limits concentration in high-volatility clinical-stage names (`KOD`, `EYPT`, `OCUL`) when few stocks qualify.

Counter-arguments:

- **Aggregate daily sums:** `sec-insiders` sums daily issuer trades and does not yet separate routine from opportunistic individual filers (#911).
- **Sparse buying:** Senior pharma executives sell far more often than they buy on the open market, so the strategy may spend long stretches in Treasury bills.

## The sources

- Cohen, L., Malloy, C., and Pomorski, L. (2012). Decoding inside information. *The Journal of Finance* 67(3), 1009–1043.
- Lakonishok, J., and Lee, I. (2001). Are insider trades informative? *Review of Financial Studies* 14(1), 79–111.

## The exact rule

- Tickers: `KOD`, `REGN`, `EYPT`, `OCUL`, `BIIB`, `GILD`, `AMGN`, `ABBV`, `BMY`, `JNJ`, `LLY`, `MRK`, `PFE`.
- Horizon: `weekly`.
- Gate: `sum(insider(buys), 126) > sum(insider(sells), 126) and ratio(price, mean(price, 200)) > 1`.
- Sizing: `inverse_volatility` over 63 daily bars, `side: long`, `cap: 0.33`.
- Benchmark: 1/N buy-and-hold of the 13 stocks.

## The result expected, and what refutes it

Expected: higher Sharpe ratio and smaller maximum drawdown than 1/N buy-and-hold of the 13 biopharma stocks, with positive excess return in held periods.

Refuted if net Sharpe fails to beat 1/N or if time in market is too sparse to produce statistically significant alpha.

## The result

**Note, 2026-12-25 (#4329): rerun after a data fix, still rejected.** Before the merger of 2009-11-03, `MRK` read the insiders' trades of Schering-Plough, whose CIK the merged company kept. It now reads Old Merck's. At the same date, the Sharpe ratio is +0.186, against +0.170. The return a year is 3.44%, against 3.17%. The DSR is 0.800, against 0.779.

The test: `uv run python scripts/backtest.py biotech-insider-net-buyers --verbose`, on Yahoo Finance daily bars and `sec-insiders` Form 4 histories for 13 biopharma equities from 2006-07-11 to 2026-12-18 (5,144 periods), rebalanced weekly. Idle cash earned FRED's three-month bill rate (`DTB3`). It was run once (1 trial).

**Rerun after a data fix (#3904).** `sec-insiders` counted some trades twice. The numbers here are from the rerun on the corrected sums, at the same date. Before the fix, the rule earned 4.1% a year at a Sharpe ratio of 0.23. The verdict is the same.

**Verdict label: rejected.** Look-ahead oracle, position (19.79% mean gross exposure), and trading speed (costs 25% of gross Sharpe) passed. It failed deflated Sharpe ratio (0.801 vs. 0.95 over 1 trial), StepM, excess after costs and tax (monthly Sharpe gap −0.1476, one-sided $p = 0.9768$), maximum drawdown (51.6% vs. 50% cap), and pool candidate (`null p = 0.498`, in-market PSR 0.826 vs. 0.95).

| Metric | Strategy, net | Benchmark (reset monthly) | 1/N buy and hold |
| --- | --- | --- | --- |
| Total | +100.7% | +2,301.3% | — |
| A year | +3.5% | +16.8% | +14.8% |
| Volatility | 17.3% | 24.5% | — |
| Sharpe ratio | +0.19 | +0.73 | +0.68 |
| Sortino ratio | +0.29 | +1.07 | — |
| Max drawdown | −51.6% | −52.5% | −44.4% |

- **Costs & exposure:** Costs 43.9% of capital; turnover 1.1% a rebalance; mean gross exposure 19.8%; time in market 46.7%; capital efficiency +16.1%; DSR 0.80 (1 trial); beta to benchmark 0.27; beta to market 0.20; exposure-matched null $p = 0.498$.
- **After the source (Cohen, Malloy & Pomorski, 2012, split at 2007-12-31):** Over 4,772 post-sample periods, net Sharpe was +0.28 against the benchmark's +0.81 (mean excess −0.057% a period).

**Offerings and private trades (#5101).** Of the 1,225 purchases that the rule can read, 31 were in an offering or private. Without them, its condition on insiders changes in 72 of the 208 weeks that it was open for `KOD`, 60 of 373 for `OCUL`, 50 of 302 for `EYPT` and 25 of 212 for `REGN`. The rule was not run again without them, because it is rejected. [Private trades in Form 4 purchases](../../docs/analyses/insider-private-trades.md) has the counts.

**What the result means.** Aggregate net insider buying (`buys > sells`) with a 200-day trend gate is too sparse (19.8% average exposure) and fails to clear statistical significance in biopharma equities, refuting this specification. By contrast, isolating 10%+ specialist-owner activity in `biotech-ten-pct-owner-buyers` delivers substantially stronger exposure-matched performance.
