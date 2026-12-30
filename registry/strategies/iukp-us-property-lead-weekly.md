# UK property shares after a good month for US property shares, weekly

Draw `draw-1230085102`: an explore draw for a weekly strategy in the real estate market. This unit revises no other unit and has no `family`. This thesis was committed before any test.

## In brief

- **Claim:** News on property reaches US prices first, so UK property shares do better after a month in which US property shares rose.
- **Rule:** Each week, hold `IUKP.L` when `VNQ`'s price rose over the last 21 daily bars, else three-month Treasury bills.
- **Result:** Sharpe -0.22 against `IUKP.L`'s +0.12 from 2013 to 2026, with a drawdown of 53.8% against 52.2%; rejected.

## The claim

UK property shares do better in the weeks after US property shares rose over the last month than in the weeks after they fell. So a rule that holds `IUKP.L` (iShares UK Property UCITS ETF) only after a month in which `VNQ` (US REITs) rose beats holding `IUKP.L` all the time.

## The mechanism

- **Why it should pay.** The price of property depends on real interest rates, credit and the demand for space, and much of the news on these is made in the US first. US property shares are a much larger and more traded market, so the news reaches their prices first. Investors in the UK who watch mostly their own market take it in late.
- **Who loses.** The holder of UK property shares who sells late after bad US news, and the one who buys late after good US news.
- **What could break it.** Large investors hold property shares in both countries, so the news may cross within a day. Then the signal is only a noisy trend filter. UK shocks, such as the referendum of June 2016 and the gilt crisis of September 2022, don't start in the US, so the rule can't see them.

## The sources

- **Main source:** Rapach, Strauss and Zhou (2013), "International Stock Return Predictability: What Is the Role of the United States?", *Journal of Finance* 68(4), 1633–1662. Its sample is monthly, from February 1980 to December 2010 (`sample_end: 2010-12-31`, `published: 2013`). It covers the broad markets of 11 countries.
  - The US return of one month predicts the UK's return of the next month, with a slope of 0.23 (t = 2.26), after the UK's own return, bill rate and dividend yield (Table III).
  - Out of sample, from 1985 to 2010, the UK is the weakest case but one. The R² is 0.28% and isn't significant (Table VII).
  - The paper leaves out the last US day of each month, because New York closes after London. This rule leaves out more than that, as *The rule* says.
- **The step from the paper to this rule is ours.** The paper tests broad markets by month. It doesn't test property shares or weekly trading.
- **In this repo:** Hong, Torous and Valkanov (2007) ([`do-industries-lead-stock-markets.md`](../../docs/literature/do-industries-lead-stock-markets.md)) also find slow news, from US property shares to the US market. `reits-lead-sp500-weekly` tested that and was rejected.

## The dependency graph

The latest graph records no usable edge for `VNQ` ([its report](../../docs/tickers/VNQ.md), section 4), and earlier write-ups found none for `IUKP.L`. So the thesis uses no edge, and the graph gives it no support.

## The rule

- **Each week,** read `VNQ`'s change in price over the last 21 daily bars. When it is above zero, hold `IUKP.L` with the whole book. Otherwise hold three-month Treasury bills.
- **The window** is the paper's one month, 21 bars. It isn't tuned, and it is the only value tried.
- **The timing.** A bar of London is stamped before the bar of New York of the same date. So the rule reads `VNQ` to the day before the last closed London bar, and it fills at the next London close. It can't use the gap between the two closing times.
- **The currency.** The harness converts `IUKP.L` to dollars, so the result also holds the moves of the pound.
- **The benchmark** is `IUKP.L` bought and held.

## The expected result, and what refutes it

- **Expected:** a net Sharpe ratio above the benchmark's, a smaller drawdown, and a higher mean return in the weeks held than in the weeks out.
- **Refuted if:** the net Sharpe ratio isn't above the benchmark's, or `IUKP.L` earns as much in the weeks out as in the weeks held. If the edge is there before costs but not after them, the lead exists and can't be traded this way.
- **Our prior is low.** The paper's result for the UK is weak out of sample, and the signal changes often.

## The result

The verdict is **rejected**, and the thesis is refuted. The run covers 5 February 2013 to 29 December 2026, 3,511 days, in dollars and after costs.

| Metric | Strategy, net | `IUKP.L` bought and held |
| --- | ---: | ---: |
| Return a year | -3.2% | +2.1% |
| Volatility | 16.4% | 23.4% |
| Sharpe ratio | -0.22 | +0.12 |
| Maximum drawdown | -53.8% | -52.2% |

- **The checks.** It fails the deflated Sharpe ratio (0.211 against 0.95, over 1 trial), StepM, the excess after costs and tax (p = 0.95), the drawdown cap of 50%, and the pool's test. The exposure-matched null test gives p = 0.957. So its timing did worse than most random timing with the same exposure.
- **There is no lead, even before costs.** In pounds and before costs, `IUKP.L` earned about 1.3 bp a day in the weeks held and 3.4 bp in the weeks out (t = -0.48 for the difference). The thesis expected the opposite order. Without February to June 2020, the figures are 2.0 bp and 4.3 bp.
- **A regression says the same.** We regressed `IUKP.L`'s return over the next five days on `VNQ`'s last month and its own last month, over 724 weeks. The slope on `VNQ` is -0.03 (t = -1.2), and the thesis needs a positive one.
- **Costs make it worse.** The rule made 84 round trips, and its costs add up to 60% of capital. That is about 36 bp for each purchase or sale. It rests on the harness's estimate of the spread from daily ranges, because `IUKP.L` has no quoted spread in the registry.
- **The pound isn't the cause.** The same run in pounds gives a Sharpe ratio of -0.19 against +0.18.
- **After the source.** Every day of the test is after the source's sample, which ends on 31 December 2010. Before tax, the Sharpe ratio is -0.11 against the benchmark's +0.19.

**Why it most likely failed.** `VNQ`'s last month and `IUKP.L`'s last month have a correlation of 0.68, so most of the news reaches both in the same month. What the rule then trades is close to a one-month trend filter on `IUKP.L`, with no trend to follow. That agrees with the source, whose UK result was not significant out of sample. We didn't test this explanation on its own.

The means, the regression and the correlation come from a separate check of the same stored prices, made after the backtest. They explain the result, and they are not new trials.

## Limits

- **A short history.** `IUKP.L`'s prices start in January 2013. So the test has no day inside the source's sample, and it can't say whether property shares followed the lead before 2011.
- **The signal is old when it trades.** The fill comes at the London close at least one full session after the last New York close that the rule reads. A lead of a few hours would not show. The source also leaves out the last day, so the test is a fair one of its claim.
- **What we would want.** A quoted spread would lower the costs, and an index of UK property shares from before 2013 would lengthen the test. Both are in the spec. Neither would turn a difference with the wrong sign into an edge.

## Literature issues

- Opened #4964 for Rapach, Strauss and Zhou (2013).
- Hong, Torous and Valkanov (2007) has a page already.
