# Gold held except in the 15 days after an extreme stock fall

Draw `draw-1204070609`: a revise draw for a daily strategy in the commodities market, of `gold-vix-safe-haven`. This thesis is committed before any test.

## The claim

Gold earns less than its usual return in the 15 trading days after an extreme fall in US stocks. So holding `GLD` every day except in the 15 trading days after a day when SPY's one-day return is in its extreme lower tail, and holding three-month Treasury bills in those windows, earns a higher Sharpe ratio than holding `GLD` all the time.

## Why this revision

Both earlier trials of the family were rejected. `gold-vix-safe-haven` held `GLD` on days when the VIX z-score was above 1, and `gold-vix-safe-haven-hold15` held it for 15 days after such a day. Both read Baur and Lucey's 15-day finding as a reason to buy gold after stress. Their write-ups name two failures:

- **The trigger.** The paper conditions on extreme negative stock returns, not on implied volatility. This trial uses the stock return.
- **The drift.** A rule that holds gold a third of the time or less gives up most of gold's drift of about +9.5% a year. This trial holds gold most of the time.

The full working paper, read for this trial, says the opposite of what the earlier trials assumed. Gold is a safe haven only on the day of the shock. An investor who buys gold after the shock loses money, and gold's cumulated return after the shock turns negative after about 15 trading days. So the rule that follows from the paper is to step out of gold after a shock, not to buy it.

## The mechanism

On the day of an extreme stock fall, investors who must cut equity risk move capital to gold, and gold rises while stocks fall. That flight is over by the next day. Stocks then rise after a large fall, and gold is a hedge against stocks on average (it falls when stocks rise), so gold gives back its gain over the following weeks. Those who lose to the rule are the investors who buy gold late in the panic and hold it while stocks recover.

## The sources

- Baur, D. G. and Lucey, B. M. (2010). Is gold a hedge or a safe haven? An analysis of stocks, bonds and gold. *The Financial Review* 45(2), 217–229, May 2010. <https://doi.org/10.1111/j.1540-6288.2010.00244.x>. The Wiley page refused the fetch (HTTP 403). The working paper, IIIS Discussion Paper No. 198, dated December 2006, was read in full.
  - Its data: "daily prices of MSCI price return stock and bond indices and US closing spot gold … from November, 30 1995 until November 30, 2005." The sample end is 2005-11-30. The published version's sample was not read, so this date is the working paper's.
  - Its shocks: stock returns below "the 5%, 2.5% and 1% quantile."
  - Section 2.3: "investors that do not already hold gold and only purchase gold the day after an extreme shock either lose money directly due to a falling stock price or lose money relatively due to increasing stock prices right the day after the extreme negative shock."
  - Conclusions: "In the long-run, gold is no safe haven, that is, investors that hold gold more than 15 trading days after an extreme negative shock loose money."
  - The publication date used is 2010, the published version's year. #1079 asks for a full review.
- The paper's quantile is over its whole sample, so it looks ahead. Here a trailing z-score stands in for it: a one-day return more than 1.645 standard deviations below its 252-day mean, which is the 5% lower quantile of a normal distribution. The grammar has a z-score but no quantile operator. That choice, and the 252-day window, are this thesis's own. They are not tuned.

## The exact rule

- Tickers: `GLD` (SPDR Gold Shares), which is held, and `SPY` (SPDR S&P 500), which is only read. A when-clause that is true only on `GLD` (its price over `GLD`'s price is exactly 1) keeps `SPY` out of the book, as in `copper-gold-treasuries`.
- Horizon: `daily`.
- Parameters: `one: 1`, `window: 252`, `floor: -1.645`, `hold: 15`, `zero: 0`.
- Shock day: `zscore(return(ticker(SPY), one), window) < $floor`, that is, SPY's one-day return is more than 1.645 standard deviations below its mean over the last 252 one-day returns.
- Condition (`when`): the ticker is `GLD`, and none of the last 15 days was a shock day: `mean(shock, hold) <= $zero`.
- Sizing: `weights: equal`, `side: long`. That is 100% `GLD` when the condition holds, and 100% three-month Treasury bills otherwise.
- Timing: the rule acts on day d with the closes up to day d − 1, and fills at day d's close. So after a shock at day d − 1's close, the rule sells gold at day d's close, and it misses the shock day's own gain, as the paper says a buyer would.
- Benchmark: `GLD` bought and held.

## The result expected, and what refutes it

Expected: shock days are about 5% of days and they cluster, so the rule is out of gold about 20% to 30% of the time. `GLD`'s mean daily return in those windows is below its mean on the other days, so the net Sharpe ratio is above `GLD`'s and the maximum drawdown is no larger.

Refuted if the net Sharpe ratio is below `GLD` bought and held, if the deflated Sharpe ratio fails the 0.95 level over the family's trials, or if the mean excess return over `GLD` after costs and tax is at or below zero. The edge is refuted after the source if the mean excess over `GLD` after 2005-11-30 is at or below zero. It is also refuted at its root if `GLD`'s mean daily return in the 15 days after a shock is not below its mean on other days. The paper's effect is small: in its Figure 10, gold bought the day after a US shock is down only about 0.3% at day 20. Gold's drift over 15 trading days is about 0.6%. So a rejection is likely unless the effect is larger in 2005 to 2026 than in 1995 to 2005.
