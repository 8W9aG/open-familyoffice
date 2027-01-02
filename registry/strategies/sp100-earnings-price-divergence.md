# S&P 100 earnings-price confirmation filter on doubling EPS

Built for the `SNDK` deep dive to test whether requiring positive post-earnings price confirmation among S&P 100 stocks with doubling annual diluted EPS avoids peak-cycle sell-the-news traps like `SNDK`'s August and October 2026 earnings drops.

## In brief

- **Claim:** Requiring positive 21-day price confirmation on doubling-EPS S&P 100 firms avoids peak-cycle sell-the-news traps.
- **Rule:** Monthly, hold S&P 100 members within 60 days of an earnings 8-K whose annual diluted EPS doubled and whose 21-day return is positive, inverse-63-day-volatility weighted (20% cap). Idle cash earns bills.
- **Result:** Net Sharpe +0.39 vs. +0.81 for 1/N (2009–2026), +5.1%/yr, DD −27.6%, DSR 0.947; rejected.

## The claim and mechanism

Bernard and Thomas (1989) show prices drift in the direction of earnings surprises. In deep cyclicals like `SNDK`, however, the stock fell −6.81% and −13.47% after record earnings releases. Filtering for doubling annual EPS plus positive 21-day price confirmation tests whether conditioning on price confirmation separates secular earnings breakouts from cyclical peaks.

## The sources

- Bernard, V. L., and Thomas, J. K. (1989). Post-earnings-announcement drift: Delayed price response or risk premium? *Journal of Accounting Research* 27, 1–36 (`docs/literature/post-earnings-drift.md`).

## The result

`scripts/backtest.py sp100-earnings-price-divergence` ran from 2010-03-02 to 2026-12-21 (4,229 periods) with one trial.

**Verdict label: rejected.** Net annualized return was +2.7% (total +56.3%, Sharpe +0.18, Sortino +0.25, volatility 8.1%, max drawdown −25.7%, turnover 1.6%, DSR 0.77) against +13.4% a year (Sharpe +0.78, max drawdown −38.1%) for 1/N buy-and-hold.

**What the result means.** Doubling annual EPS occurs rarely among mature S&P 100 companies, leaving the portfolio mostly in Treasury bills (8.1% volatility) and failing both DSR (0.77 vs. 0.95) and excess return after costs.

## Note, 2026-12-30: rerun after a fix to the dates of the earnings surprises (#4916)

Before, a release could take the quarter before the one that it reports, when the new 10-Q was not filed yet. `since(earnings)` then counted from the 8-K, not from the filing of its own quarter's EPS. This run is as of the same time as the earlier record, on the same data. With the old pairing, the same run gives the earlier record's returns. So the fix alone changes the return on 284 of 4,233 shared periods. The higher Sharpe ratio is still far below 1/N's, and the DSR is still below 0.95. So the filter still doesn't pay.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.73% | +3.78% |
| Sharpe ratio, net | +0.182 | +0.306 |
| Maximum drawdown | −25.7% | −26.4% |
| Deflated Sharpe ratio | 0.772 | 0.895 |

## Note, 2027-01-02: rerun with the older earnings releases, now a candidate (#2762)

Before, `sec-edgar` held only the releases in EDGAR's list of recent filings. For many members, those start years after the test does. Now it holds each release since 2004. This run is as of the same time as the earlier record. On the old releases, the same run gives the earlier record's returns, so the older releases alone change the return on 2,192 of 4,233 shared periods. The test starts on 2009-10-02, not 2010-03-02.

| | Before | After |
|---|---|---|
| Verdict | rejected | candidate |
| Periods | 4,233 | 4,335 |
| Return a year, net | +3.78% | +5.20% |
| Sharpe ratio, net | +0.306 | +0.402 |
| Sharpe ratio, buy and hold | +0.963 | +0.984 |
| Maximum drawdown | −26.4% | −27.6% |
| Deflated Sharpe ratio | 0.895 | 0.952 |

The rule now finds doubled earnings at companies whose releases were missing. It is in the market on 3,253 of 4,335 periods, against 2,000 of 4,233. The DSR passes 0.95 by a very small margin, and that changes the verdict to `candidate`. The Sharpe ratio is still half of 1/N's (+0.809), and the check of the excess after costs and tax still fails. So the filter still doesn't pay, and a small change in the data can turn the verdict back.

## Note, 2027-01-03: rerun with each surprise as it was first known, now rejected (#5189)

Before, a later restatement of a quarter's EPS moved an older earnings surprise to another date, or changed its value. Now each surprise uses each quarter's EPS as it was known then. This run is as of the same time as the earlier record, on the same data. With the old code, the same run gives the earlier record's returns. So the fix alone changes the return on 43 of 4,335 days by more than 0.001%. All of them are from 2 March to 2 May 2017.

| | Before | After |
|---|---|---|
| Verdict | candidate | rejected |
| Periods | 4,335 | 4,335 |
| Return a year, net | +5.20% | +5.06% |
| Sharpe ratio, net | +0.402 | +0.389 |
| Sharpe ratio, buy and hold | +0.984 | +0.984 |
| Maximum drawdown | −27.6% | −27.6% |
| Deflated Sharpe ratio | 0.952 | 0.947 |

The DSR falls just under the level of 0.95, and that changes the verdict to `rejected`. The note above said that a small change in the data can turn the verdict back, and this is one. The Sharpe ratio is still half of 1/N's (+0.809). So the filter still doesn't pay.

The rule also reads each company's total assets, to see whether its EPS is out of date (#5136). The store of the earlier run had no such series. This run has them, and they change no return.
