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
