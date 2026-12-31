# Trading Volume and Serial Correlation in Stock Returns

## Citation

John Y. Campbell, Sanford J. Grossman and Jiang Wang, Quarterly Journal of Economics, 1993. [Trading Volume and Serial Correlation in Stock Returns](https://dash.harvard.edu/entities/publication/73120378-8365-6bd4-e053-0100007fdf3b).

## Status

**Used.** The XBI rule explicitly takes its motivation from the model.

## Read

On 2026-12-31, AI read the Harvard abstract and [paper](https://www.mit.edu/~wangj/pap/CampbellGrossmanWang93.pdf), including turnover construction and sample comparisons.

## Summary

**Claim.** High turnover can mark price pressure that liquidity suppliers expect to reverse.

**Method.** The authors divide shares traded by shares outstanding and detrend log turnover. They relate daily return autocorrelation to aggregate volume and model how risk-averse intermediaries absorb sales.

| Setting | Finding |
| --- | --- |
| 1962–87 main sample and extension through 1988 | First-order autocorrelation generally falls as volume rises |

## Where the claims go beyond the evidence

**Limits.** A decrease need not cross zero. The stock sample supplies no evidence on biotech funds or next-day transaction costs.

## Use in this repo

**Application.** `registry/strategies/xbi-high-volume-reversal.yaml` buys after a loss with volume above its 252-bar mean. Compare with loss days of ordinary volume. Raw shares cannot separate redemptions from news.
