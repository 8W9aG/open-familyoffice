# Good Volatility, Bad Volatility, and the Cross Section of Stock Returns

## Citation

Tim Bollerslev, Sophia Zhengzi Li and Bingzhi Zhao. Journal of Financial and Quantitative Analysis 55(3), 751–781, May 2020. Online 30 January 2019. [Good Volatility, Bad Volatility, and the Cross Section of Stock Returns](https://public.econ.duke.edu/~boller/Papers/JFQA_2020.pdf#page=1).

## Status

**used**. The project draws on this work in the application below.

## Read

An AI assistant read the journal PDF measure, sample and portfolio tests including the reversal and skewness controls on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** Stocks with more downside than upside variation subsequently earn higher average returns.

**Method.** Sum squared positive and negative five-minute returns separately over the week. Subtract downside from upside and divide by their sum. Rank stocks in quintiles for the next week.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| 4 January 1993 through 31 December 2013 | 19,896 securities before filtering. Common shares on NYSE, AMEX and Nasdaq with prices from $5 to $1,000 |
| Value weighted lowest minus highest quintile | 29.35 basis points weekly, adjusted t statistic 5.83 |
| After sorting on realized skewness | 36.45 basis points weekly |
| Reported turnover for signed variation / skewness / reversal | 63.22% / 64.12% / 71.76% |

## Where the claims go beyond the evidence

**Trading costs.** Controls for recent reversal and skewness leave a relation. Turnover and stronger effects among illiquid shares make the gross spread an unreliable net return estimate.

## Use in this repo

**Connection.** `registry/strategies/gold-upside-variance-hourly.md` changes both sampling frequency and asset universe. A cross-sectional stock result cannot determine the time-series sign for gold.

**Test.** Check the normalized measure against hand calculations, including flat periods. Compare the gold rule with recent returns, total volatility and skewness using only completed bars. Deduct spreads on every switch.
