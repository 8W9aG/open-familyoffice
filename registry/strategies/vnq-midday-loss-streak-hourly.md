# Step out of US property after three midday losses

## In brief

- **Claim:** Repeated midday losses signal another week of selling in US real estate.
- **Rule:** Move from VNQ to bills for 35 hourly bars after three midday losses in 21 bars.
- **Result:** Sharpe +0.21 against VNQ’s +0.31 from 2004 to 2026, with drawdown of 67.4% against 74.8%; rejected.

## Claim

Three successive losses in VNQ between 11:30 and 12:30 New York time warn of selling that will depress returns over the next week. A fund selling a large position may divide its orders across days to limit its effect on prices. With less liquidity around lunch, even a modest slice may move the price. Buyers who absorb those orders too soon bear the next losses. Moving to bills may avoid them, but misses any rebound.

## Evidence and limits

[Heston, Korajczyk and Sadka](https://conference.nber.org/confer/2008/mms08/korajczyk.pdf) compare NYSE stocks in the same half-hour on successive days. The conference version is dated 14 April 2008. The sample runs from January 2001 through December 2005, with no exact last day given. Their finding motivates checking the same time of day. Extending it to one fund and to returns outside that hour is a separate conjecture. The [journal paper](https://doi.org/10.1111/j.1540-6261.2010.01573.x) also warns that spreads can consume the gain.

Section 4 of the VNQ report and the December 15 dependency graph show no usable incoming edge, so there is no sign or lag to apply. The report's negative daily autocorrelation makes a rebound a plausible risk.

## Rule and refutation

At each hourly decision count negative one-bar total returns observed at 12:30 New York time in the last 21 bars. Three hits trigger 35 bars in three-month bills, including the trigger decision. Each fresh hit that meets the threshold resets the wait. Otherwise hold VNQ in full. Seven bars approximate one day, so early closes can change the count. Use the harness execution lag. Three losses require persistence and five sessions allow a seller a week to finish.

Reject the claim unless net Sharpe exceeds buy-and-hold VNQ and maximum drawdown is smaller, both over the full test and after publication.

## Result

The claim failed. Over 38,991 hourly periods from 15 October 2004 through 30 December 2026, the strategy earned 4.15% a year net against 6.59% for VNQ. The smaller drawdown came with lower Sharpe. The deflated Sharpe score was 0.836 for one trial, below 0.95.

Across 32,885 periods after the conference paper, Sharpe was +0.26 against +0.35. Compounding the recorded hourly returns from 15 April 2008 gives approximate drawdowns of 67.3% against 69.3%. Neither period met both requirements.

The test used cached Alpha Vantage bars because no key was available for a refresh. Prices alone cannot identify a persistent seller. The requested NYSE trades and quotes would help check trade direction and costs. The existing literature review of Intraday Patterns in the Cross-Section of Stock Returns covers the paper, so no new literature issue was needed.
