# Does trading ahead of balanced funds' rebalancing add a source? (2026-12-28)

With the harness's record of the closed-end fund rule, the headline portfolio P18 has a monthly Sharpe ratio of +1.76 from 2018. This page tests one more source. It was committed before any return below was computed.

## The idea

Large balanced funds hold about 60% in stocks and 40% in bonds. When stocks beat bonds, the funds must sell stocks and buy bonds. Harvey, Mazzoleni and Melone ("The Unintended Consequences of Rebalancing", version of January 14, 2026) find that these trades move prices for a few days. Their rule trades first. It has a Sharpe ratio of 1.11 before costs, on daily returns from September 1997 to March 17, 2023.

## B1, fixed before it runs

The rule is that of the paper's Section 4 and Appendix B. The funds SPY and IEF stand in for its futures.

- **Threshold signal:** a 60/40 portfolio drifts with the daily total returns. It goes back to 60/40 at the close on which its stock weight is δ or more from 60%. The signal is the weight's distance from 60% before that reset. It is the mean over 26 values of δ, from 0% to 2.5% in steps of 0.1%.
- **Calendar signal:** the same distance for a portfolio that goes back to 60/40 at the last close of each month.
- **Position:** the mean of two parts. The first is minus the threshold signal over 1.5%. The second is minus the sign of the calendar signal on the last five trading days of the month. On the first trading day of the month, it is plus the sign that the calendar signal had on the fourth-last day. On other days it is 0.
- **Trade:** long SPY and short IEF by the position, or the reverse when it is negative.
- **Timing:** the signal uses closes up to day t. The trade is at the open of day t + 1, and the position is held to the next open. The harness can do this. The paper trades at the close of day t itself, so that version is shown only for comparison.
- **Costs:** at a book of USD 100,000, 1 bp a trade on SPY and 1.5 bp on IEF. The broker's fee is USD 0.005 a share, with a minimum of USD 1 an order. A short position pays 0.25% a year to borrow. Double costs are the stress.
- **Capital:** half of the long and short sides together, as for the closed-end funds.
- **Out of sample:** from March 20, 2023, the first trading day after the paper's main sample. The authors say in a footnote that their results get stronger through 2025. So only 2026 is unseen by them.
- **Pass:** all three of these, at the next open and with costs: a monthly Sharpe ratio of +0.4 or more from 2018, a return above 0 by two standard errors from 2002, and a return above 0 out of sample.
- **P19, the headline:** P18 with B1, if B1 passes. P18 has the harness's record of the closed-end fund rule.

## Limits known before the test

- **Lost hours:** the price can move between the close and the next open. The paper finds the largest effect on the first day.
- **Crises:** the paper's gains are largest in 2008 and March 2020. The result without September 2008 to March 2009 and without March 2020 is shown too.
- **The years are not new:** the authors chose the rule on data up to 2023.

## Result: fails

These are monthly Sharpe ratios. The first row is B1 as fixed above.

| Version | From 2002 | t | From 2018 | t | Out of sample | Without the crises |
| --- | --- | --- | --- | --- | --- | --- |
| **Next open, with costs** | **+0.32** | **1.6** | **+0.10** | **0.3** | **+0.41** | **+0.11** |
| Next open, no costs | +0.55 | 2.7 | +0.36 | 1.1 | +0.71 | +0.38 |
| Next open, double costs | +0.09 | 0.4 | -0.17 | -0.5 | +0.11 | -0.15 |
| Paper's timing, with costs | +0.50 | 2.5 | +0.31 | 0.9 | +0.08 | +0.37 |
| Paper's timing, no costs | +0.66 | 3.2 | +0.42 | 1.3 | +0.47 | +0.63 |

- **Two of the three conditions fail.** The ratio from 2018 is +0.10, and the pass needs +0.4. The return since 2002 is 1.6 standard errors above 0, and the pass needs 2. The return out of sample is above 0, but by only 0.8 standard errors.
- **One year makes most of the gain.** The sum of the returns is about 62 points since 2002, and 2008 gives 46 of them. In 2026, the year that the authors had not seen, B1 lost 6.2%.
- **Costs take a large part.** The position changes on most days, so costs lower the ratio from +0.55 to +0.32.
- **The code agrees with the paper.** At the paper's timing, with no costs and to March 2023, the daily ratio is 0.94, the volatility is 9.0% and the signals have a correlation of 0.60. The paper gives 1.11, 9.2% and 0.605, from 1997 and on futures.
- **A daily ratio is kinder here.** The same version has a monthly ratio of +0.66 over all years.

The script's first run gave no number, because the price records leave the dividend field blank on days with no payout. The repair changed no part of the rule.

P19 is not built, and P18 stands at +1.76.
