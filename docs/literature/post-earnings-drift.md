# Post-Earnings-Announcement Drift: Delayed Price Response or Risk Premium?

**Citation.** Victor L. Bernard (University of Michigan) and Jacob K. Thomas (Columbia University). "Post-Earnings-Announcement Drift: Delayed Price Response or Risk Premium?" *Journal of Accounting Research* 27 (Supplement: Current Studies on the Information Content of Accounting Earnings), 1989, pp. 1–36, [doi.org/10.2307/2491062](https://doi.org/10.2307/2491062). The University of Michigan and Dow Corning funded the work. The data are Compustat earnings and CRSP daily returns, which need a licence. No code.

**Status.** **Planned.** #11 tests strategies, and must tell a risk premium from an anomaly. This paper's tests do that, and its drift sits within round-trip costs, which bears on #9. No code in the repo uses it yet.

**Read.** Read on 2026-11-27 from the published JSTOR copy, 37 pages, which the maintainer supplied. JSTOR sells it to subscribers only. I read all of it in the authors' own words, with Tables 1 to 5. I saw Figures 1 to 6 as charts, and took only the numbers that the text states. I recomputed the annualised drifts, the shares of drift, the beta arithmetic, the Table 5 fractions and the cost arithmetic.

## Summary

**Claim.** After an earnings announcement, prices keep moving in the direction of the surprise for about 60 trading days. The drift is a delayed response to the news, not pay for risk. Much of it comes at the next quarter's announcement.

**Method.**

- **The data.** 84,792 firm-quarters of NYSE and AMEX firms, 1974 to 1986, and 15,457 NASDAQ firm-quarters. The firms come from Compustat files of 1982 to 1987.
- **The surprise.** Standardised unexpected earnings (SUE) come from Foster's model, a first-order autoregression in seasonal differences. The model divides the forecast error by its standard deviation.
- **The deciles.** Each firm-quarter goes into a SUE decile by the cut-offs of the prior quarter's distribution. So the rank uses no data from after the announcement.
- **The returns.** Abnormal returns are the firm's return less its size decile's return, summed over the window. A second, "continuously balanced" strategy uses SUE quintiles, three size groups and buy-and-hold returns.
- **The risk tests.** Betas before and after the announcement, Jensen's alpha, the Chen–Roll–Ross factors, performance in down markets, and the frequency of losses.
- **The costs.** Stoll and Whaley's round-trip estimates by size.
- **The next announcement.** Returns in the window [−4, 0] around the next quarter's announcement, by the present quarter's SUE.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Top less bottom SUE decile, days 1 to 60 | summed abnormal return | 4.2% (about 18% a year) |
| Foster, Olsen and Shevlin's earlier figure | the same | 6.31% (about 25% a year) |
| Small, medium and large firms, days 1 to 60 | top less bottom decile | 5.32%, 4.51% and 2.74% |
| The same, days 1 to 480 | top less bottom decile | 9.99%, 7.72% and 3.61% |
| The same | share of the 480-day drift within 60 days | 0.53, 0.58 and 0.76 |
| The same, days 1 to 5 | share of the 60-day drift | 13%, 18% and 20% (8% if even) |
| Table 2, days 1 to 60 | beta of top and bottom deciles | 1.38 and 1.17 |
| The same | beta gap needed to explain the drift | about 2.6 |
| Table 3, factor model | intercept per quarter, and its t-statistic | about 4%, t = 8.63 and 8.70 |
| 50 quarters | quarters with a profit, two strategies | 46 and 44 |
| 16 quarters with a falling market | quarters with a profit, two strategies | 13 and 11 |
| Bad-news firms, days 1 to 40 | raw return against Treasury bills | 10.4% against 8.5% |
| Stoll–Whaley costs, doubled, 78% turnover | cost per quarter, small and large firms | about 6% and 3% |
| Table 5, next announcement [−4, 0] | top less bottom decile, small, medium and large | 2.14%, 1.33% and 0.68% |
| The same | share of the 60-day drift | 40%, 29% and 25% |

My checks agree with the text. 4.2% over 60 days is 17.6% over 252 days, and 6.31% is 26.5%. The beta gap of 0.21 is 8% of the 2.6 needed (4.3/1.65). Profits of about 200% against losses under 7% are a ratio of about 28.

## Where the claims go beyond the evidence

**The drift fits inside the costs.** The authors' own estimate of round-trip costs, doubled for both legs, is about 6% a quarter for small firms and 3% for large. The drift is about 5% and 3%. So the paper shows mispricing, not a profit that a trader could take. The authors state this.

**One period, one market.** The sample is US equities from 1974 to 1986. The paper has no test after its own publication, so it can't say whether the drift lasts. `post-publication-decay.md` and `strategy-decay.md` cover that question for anomalies in general.

**The firms may be survivors.** The firms come from Compustat files of 1982 to 1987. Firms that left before then may be missing. The paper doesn't measure the effect.

**Summed returns and overlapping windows.** The main tests sum daily abnormal returns, which differs from a buy-and-hold return. The quarters' windows overlap, and firms share announcement dates. The authors state that this understates the standard errors (Table 2's note, footnote 23).

**Risk isn't ruled out in every form.** The tests reject the risk models that the authors try. A risk that none of them measures could still explain the drift. The consistency of the profits makes that unlikely, but doesn't prove it.

**Inconsistencies in the text.**

- Table 2's header gives the window "(−119, 60)". From the context it is (−119, −60).
- Section 4.3.2 refers to "section 3.2.2" for the noise in summed returns. That discussion is in section 3.2.1.

**Credit.** The authors rank each quarter by the prior quarter's cut-offs, so that the strategy uses no hindsight. They test many risk explanations, not one. They state the cost problem, and that their standard errors are too small.

## Use in this repo

**#11 can use these tests of risk against anomaly.** A strategy's edge may be pay for risk. The paper's tests are cheap: betas, a factor-model intercept, the share of profitable periods, and the profit in falling markets. #11 should report them for any equity strategy that claims an anomaly.

**Costs first.** An edge of 3% to 5% a quarter fails against doubled round-trip costs of 3% to 6%. #9's cost model must charge both legs, by the size of the firm. A paper's gross anomaly is no evidence of a net one.

**Rank against the past.** Sorting by the prior period's cut-offs avoids a look-ahead that a sort on the same period's data adds. A backtest that ranks assets into groups should use the same rule.

**Shared event dates correlate the returns.** Many firms report in the same weeks. A test that pools their returns as independent overstates its significance. `event-study-cross-correlation.md` gives the correction.

**Fewer holding days.** A quarter to two-fifths of the drift comes in the five days around the next announcement. A strategy can hold for those days only, and pay less in carry and short-sale costs. That is a hypothesis for a test, not a result.

**Nothing on overfitting or paper trading.** The paper tests one rule on one period. It says nothing on trials or forward tests.

**A question for the maintainer.** Should #11 reject a strategy whose gross edge sits within its round-trip costs, before any other test runs?
