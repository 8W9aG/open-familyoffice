# UK property shares after a good month for US property shares, weekly

Draw `draw-1230085102`: an explore draw for a weekly strategy in the real estate market. This unit revises no other unit and has no `family`. This thesis was committed before any test.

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
