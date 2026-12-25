# S&P 100 earnings-price confirmation filter on doubling EPS

Built for the `SNDK` deep dive to test whether requiring positive post-earnings price confirmation among S&P 100 stocks with doubling annual diluted EPS avoids peak-cycle sell-the-news traps like `SNDK`'s August and October 2026 earnings drops.

## In brief

- **Claim:** Requiring positive 21-day price confirmation on doubling-EPS S&P 100 firms avoids peak-cycle sell-the-news traps.
- **Rule:** Monthly, hold S&P 100 members within 60 days of an earnings 8-K whose annual diluted EPS doubled and whose 21-day return is positive, inverse-63-day-volatility weighted (20% cap). Idle cash earns bills.
- **Result:** Net Sharpe +0.17 vs. +0.78 for 1/N (2010–2026), +2.7%/yr, DD −25.7%, DSR 0.76; rejected.

## The claim and mechanism

Bernard and Thomas (1989) show prices drift in the direction of earnings surprises. In deep cyclicals like `SNDK`, however, the stock fell −6.81% and −13.47% after record earnings releases. Filtering for doubling annual EPS plus positive 21-day price confirmation tests whether conditioning on price confirmation separates secular earnings breakouts from cyclical peaks.

## The sources

- Bernard, V. L., and Thomas, J. K. (1989). Post-earnings-announcement drift: Delayed price response or risk premium? *Journal of Accounting Research* 27, 1–36 (`docs/literature/post-earnings-drift.md`).

## The result

`scripts/backtest.py sp100-earnings-price-divergence` ran from 2010-03-02 to 2026-12-21 (4,229 periods) with one trial.

**Verdict label: rejected.** Net annualized return was +2.7% (total +56.3%, Sharpe +0.18, Sortino +0.25, volatility 8.1%, max drawdown −25.7%, turnover 1.6%, DSR 0.77) against +13.4% a year (Sharpe +0.78, max drawdown −38.1%) for 1/N buy-and-hold.

**What the result means.** Doubling annual EPS occurs rarely among mature S&P 100 companies, leaving the portfolio mostly in Treasury bills (8.1% volatility) and failing both DSR (0.77 vs. 0.95) and excess return after costs.
