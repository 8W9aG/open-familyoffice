# Sell calls on stocks only while their dividend yield is below its ten-year norm

Draw `draw-1231181829`: an explore draw for a quarterly strategy in the options market. This thesis is committed before any test.

## The claim

At the start of each quarter, compare the dividend yield of the S&P 500 with its own average over the last ten years. While the yield is below that average, stocks are expensive. Then hold `CBOE-BXMD`: the S&P 500 with a one-month 30-delta call sold against it each month. Otherwise hold `SPY` with no call sold. This earns a higher Sharpe ratio after costs than the two tickers held in equal shares.

## The mechanism

A covered call gives up the index's rise above the strike, and gets the option's premium in return. The trade is good when stocks drift little, and poor when they rise fast.

- **The price of an option does not hold the drift.** A call is priced from the volatility and the interest rate. A slow change in the return that stocks can expect is not in it. So if a low yield means a low return ahead, the call sold then is too dear for the rise that follows.
- **Who loses.** The buyer of the call pays for a rise that comes less often when stocks start expensive. After a fall in prices the yield is high. A seller of calls would then give up the rebound, so the rule sells none.
- **Why compare with ten years and not with a fixed level.** Firms have moved from dividends to buybacks, so the normal yield has fallen. A fixed level from the past would call stocks expensive in every year.

The weak points are known before the test:

- The yield moves slowly. In 24 years there are only a few separate spells, so the test has little power.
- A covered call keeps almost all of a crash. If expensive stocks crash and do not only drift, the premium does not pay for it.
- Stocks can stay expensive for years.

## The sources

- **Main source:** Welch, I. and Goyal, A. (2008). A Comprehensive Look at the Empirical Performance of Equity Premium Prediction. *Review of Financial Studies* 21(4). Its review is `docs/literature/welch-goyal-equity-premium.md`. It was published online on 17 March 2007, and the journal version's sample runs to 2005. **It is evidence against this thesis.** It tests dividend ratios among its predictors of the equity premium, and concludes that none would have helped an investor out of sample. The review also covers the reply by Campbell and Thompson: with the sign of the coefficient fixed in advance, most of the predictors that work in sample beat the mean out of sample. This rule fixes the sign and fits no coefficient. So it is a test of the reply's point, on options.
- **Covered calls:** Israelov, R. and Nielsen, L. N. (2015). Covered Calls Uncovered. Its review is `docs/literature/covered-calls-uncovered.md`. It is the source for the parts of a covered call's return.

Neither source tests this switch.

**Hindsight.** I know this from the write-ups of related units and from general knowledge:

- `CBOE-BXMD` held throughout had a Sharpe ratio a little above that of `SPY` from 1994, and all of that gain was before 2010.
- `SPY` rose strongly from 2020 to 2026, and its yield was low then. So the rule probably sold calls in years when it did not pay. I expect that to count against the thesis.
- I have not computed the signal or the rule's return.

## What the dependency graph says

`SPY` and `CBOE-BXMD` have no report in `docs/tickers/`, and the suggested edges hold none onto either one. So the thesis uses no edge, and the spec sets no `edges`.

## The exact rule

- **Tickers:** `CBOE-BXMD` and `SPY`. The benchmark is the default: the two held in equal shares.
- **Rebalance:** quarterly, on daily bars.
- **The yield now:** the sum of `SPY`'s last 4 dividends, over its close.
- **The ten-year norm:** a tenth of the sum of its last 40 dividends, over the mean of its last 2,520 closes.
- **Decision:** when the yield is below the norm, hold all in `CBOE-BXMD`. When it is at or above the norm, hold all in `SPY`.
- **As one ratio:** the last 4 dividends over the last 40, divided by the close over its ten-year mean, is compared with `0.1`.
- **Parameters:** `year_payouts: 4`, `decade_payouts: 40`, `decade: 2520`, `tenth: 0.1`. None is tuned, and this draw will try no other value.
- `SPY` paid a fifth, special dividend in 2004. The rule counts it as one of the 4 or 40, and makes no exception for it.
- `SPY` starts in 1993, so the first decision is in early 2003.

## The result expected, and what refutes it

Expected: a Sharpe ratio within 0.05 of the benchmark's, because both tickers hold the same stocks. The sign is uncertain, and the source says that it is more likely to be a failure.

Refuted if either of these is true:

- The net Sharpe ratio is at or below that of the two held in equal shares.
- `CBOE-BXMD` less `SPY` was no better, on average, in the quarters that the rule sold calls than in the quarters that it did not.
