# S&P 100 share-count shrink minus asset growth composite

Built for the `SNDK` deep dive to combine Ikenberry, Lakonishok, and Vermaelen's (1995) buyback underreaction with Titman, Wei, and Xie's (2004) capital-investment restraint across point-in-time S&P 100 equities.

## In brief

- **Claim:** Combining net share-count reduction with restrained total asset growth isolates disciplined capital allocators and improves risk-adjusted returns over either signal alone.
- **Rule:** Quarterly, rank point-in-time S&P 100 members by year-over-year net diluted share reduction minus year-over-year total asset growth (`sec-xbrl`), and hold the top 25 names inverse-63-day-volatility weighted (10% cap).
- **Result:** Net Sharpe +0.88 vs. +0.78 for 1/N (2010–2026), +14.1% a year vs. +13.3%, max drawdown −33.4% vs. −38.1%, DSR 0.9999; candidate.

## The claim and mechanism

In capital-intensive cyclical industries like NAND flash (`SNDK` authorized USD 20 billion in buybacks while avoiding greenfield fab expansion), cash return via repurchases predicts positive future returns (Ikenberry et al., 1995) whereas aggressive balance-sheet expansion predicts negative future returns (Titman et al., 2004; Cooper et al., 2008). Ranking on both simultaneously avoids firms funding buybacks with leverage or dilutive asset growth.

## The sources

- Ikenberry, D., Lakonishok, J., and Vermaelen, T. (1995). Market underreaction to open market share repurchases. *Journal of Financial Economics* 39(2–3), 181–208 (`docs/literature/share-repurchase-underreaction.md`).
- Titman, S., Wei, K. C. J., and Xie, F. (2004). Capital investments and stock returns. *Journal of Financial and Quantitative Analysis* 39(4), 677–700 (`docs/literature/capital-investments-stock-returns.md`).

## The result

**Note, 2027-01-01 (#5136): rerun without the values that a company stopped filing, still a candidate.** The rule input `filed` gives no value once a field is more than 456 days older than the company's newest balance sheet. MO and PM gave no diluted share count for some years before 2019. The rule held them on the old number. At the same date, the Sharpe ratio is +0.881, against +0.873 before. The return a year is +14.1%, against +13.9%, and the largest fall is 33.4%, against 34.1%. The DSR is 1.000, against 1.000. The numbers below are from the earlier runs.

`scripts/backtest.py sp100-buyback-capex-discipline` ran from 2010-01-05 to 2026-12-21 (4,267 periods) with one trial.

**Verdict label: candidate.** Net annualized return was +14.0% (total +824.3%, Sharpe +0.88, Sortino +1.25, volatility 16.2%, max drawdown −33.9%, turnover 1.8%, DSR 0.9999) against +13.1% a year (Sharpe +0.77, max drawdown −38.1%) for 1/N buy-and-hold.

**What the result means.** The composite outperformed both standalone `share-count-shrink-sp100` (Sharpe 0.81) and `asset-growth-sp100` (Sharpe 0.69), beating 1/N on return, Sharpe, and maximum drawdown at 1.8% quarterly turnover.
