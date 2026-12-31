# Sell calls on stocks only while their dividend yield is below its ten-year norm

Draw `draw-1231181829`: an explore draw for a quarterly strategy in the options market. This thesis is committed before any test.

## In brief

- **Claim:** A call sold on the S&P 500 is too dear when stocks yield little, so selling calls only then beats selling them on half the position.
- **Rule:** Each quarter, hold `CBOE-BXMD` while `SPY`'s dividend yield is below its ten-year norm, and `SPY` otherwise.
- **Result:** Sharpe +0.60 against +0.62 for the two held in equal shares, from 2003 to 2026, with a drawdown of 55.4% against 51.4%; candidate.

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

## The test

`uv run python scripts/backtest.py sell-calls-when-stocks-yield-little`, on 2027-01-01. It ran on daily bars from 2003-04-02 to 2026-12-30 (5,975 periods), and charged costs and the monthly roll cost. It is the first trial of its family. The spec ran once, as the thesis gives it.

## The result

**Verdict: `candidate`.** The label gives the rule little credit. The deflated Sharpe ratio passes, at 0.998 over 1 trial, because it tests against zero and the rule always holds US stocks. These checks fail:

- **StepM** does not reject a zero alpha at a family-wise error of 10%.
- **Excess after costs and tax:** the rule's monthly Sharpe ratio is 0.050 below the benchmark's (one-sided p = 0.98).
- **Maximum drawdown:** 55.4%, over the cap of 50%.
- **Pool candidate:** it does not qualify for the shared pool.

The table is net of costs and before UK tax. The benchmark is the two tickers in equal shares, reset each quarter.

| | The rule | Equal shares |
| --- | --- | --- |
| Total | +881.6% | +899.3% |
| Return a year | +10.1% | +10.2% |
| Volatility | 17.5% | 17.0% |
| Sharpe ratio | +0.604 | +0.620 |
| Max drawdown | −55.4% | −51.4% |

**Did the thesis hold?** No. The first of the two refutation clauses is met, and the second is missed by an amount too small to tell from chance:

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above the benchmark's | **No**, +0.604 against +0.620 |
| `CBOE-BXMD` less `SPY` better in the quarters with calls sold | Yes, by 0.07 points a quarter (t = 0.13) |

**After the source's sample.** From 2006 the Sharpe ratio is +0.66 against the benchmark's +0.68. In the 694 days before that it is +1.47 against +1.54. These split figures don't subtract the bill rate. So the rule was behind in both spans.

**Factors.** The alpha after the Fama–French five factors and momentum is −1.2% a year, with a standard error of 0.7%.

### The quarters

I computed these after the backtest, from daily closes with dividends and before costs. Each quarter counts from its first close to the next quarter's. The last quarter is not complete.

| Quarters | Number | `SPY` | `CBOE-BXMD` | Gap, points | Standard error | `CBOE-BXMD` won |
| --- | --- | --- | --- | --- | --- | --- |
| Yield below the norm, calls sold | 49 | +2.53% | +1.98% | −0.55 | 0.33 | 25 |
| Yield at or above the norm, no call sold | 46 | +3.64% | +3.02% | −0.62 | 0.43 | 22 |

- **The sign of the yield was right, and the size was too small.** `SPY` returned 1.1 points a quarter less when the yield was low. The standard errors of the two means are 1.05 and 1.30, so this is not a finding. The calls sold then still lost to `SPY`.
- **The norm missed the crash of 2008.** The yield was at or above its norm in each quarter from the second of 2004 to the first of 2011. So the rule sold no calls in the crash, and its drawdown is the full one of `SPY`. The norm came from the 1990s, when yields were very low, so stocks looked cheap in 2007.
- **It is nearly one bet.** Calls were sold in each of the 26 quarters from the third of 2020 to the end. That is more than half of all such quarters. There are only 7 separate spells with calls sold, and 3 of them are a single quarter.
- **One quarter carries the other side.** In the second quarter of 2020, the rule held `SPY` and gained 12.4 points over `CBOE-BXMD`. Without it, the mean gap with no call sold is −0.36 points, and the signal has the wrong sign.

No other window, norm or strike was tried. None should be picked from this table: that would be a split found after the test.

## What it had to do without

- **Dividends before 1993.** `SPY` starts in 1993, so the rule starts in 2003. `CBOE-BXMD` has values from 1986. The spec lists the longer series under `wanted`.
- **Buybacks.** The dividend yield leaves out the cash that firms return by buying shares. The ten-year norm allows for a slow change only.
- **Costs before 2008.** `roll_bps` is a mean of 2008 to 2026, so the cost in 2003 to 2007 may be too low.
- **A hedged short call.** Both tickers hold the same stocks, so the test sees the option's return only through a small gap.

## Literature

The two sources have their reviews in `docs/literature/`, so this draw opens no literature issue. No new source was read: this was an unattended run.
