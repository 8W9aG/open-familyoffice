# Trend Following and Momentum Strategies for Global REITs

## Citation

A. Moss, A. Clare, S. Thomas and J. Seaton. Journal of Real Estate Portfolio Management 21(1), 21–31, 2015. [Trend Following and Momentum Strategies for Global REITs](https://openaccess.city.ac.uk/17845/1/global%20reits.pdf#page=1).

## Status

**planned**. #5061 would isolate the effect of the financial crisis on real estate trend filters.

## Read

An AI assistant read the accepted City manuscript, including the data, moving average rule and portfolio comparisons on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** Combining global real estate momentum with an absolute trend filter can reduce portfolio losses.

**Method.** At month end hold an asset above its ten-month moving average. Sell below the average and invest in US Treasury bills. The authors forbid short sales and omit transaction costs.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| Monthly observations | 1991–2014 |
| Combined portfolio comparisons | Volatility around 8–9%, Sharpe gains of 0.1 to 0.5 |
| Maximum drawdown | Below 30% versus 43% using the broad index |

## Where the claims go beyond the evidence

**Episode sensitivity.** Peak loss depends heavily on a single decline. The comparison does not show the same gain when excluding 2008. The full strategy includes international selection.

## Use in this repo

**Connection.** `registry/strategies/vnq-real-yield-unpaid-rise.md` adds a real yield condition to one US fund. The international portfolio cannot validate this extra filter.

**Test.** Use `registry/datasets/yahoo-finance.yaml` for VNQ after inception. Compare buy and hold, the moving average alone and the combined rule after spreads. Repeat without 2007–09 and report every exit.
