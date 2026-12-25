# Gold held except in the 15 days after an extreme stock fall

Draw `draw-1204070609`: a revise draw for a daily strategy in the commodities market, of `gold-vix-safe-haven`. This thesis is committed before any test.

## In brief

- **Claim:** Gold earns less than usual in the 15 trading days after an extreme fall in US stocks.
- **Rule:** Hold GLD each day unless SPY fell more than 1.645 standard deviations in a day in the last 15 days, else bills.
- **Result:** Sharpe +0.16 against GLD's +0.50 from 2004 to 2026, with a drawdown of 37% against 46%; rejected.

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

## The result

The test: `scripts/backtest.py gold-out-after-stock-shock`, on Yahoo Finance daily `GLD` and `SPY` bars from 2004-11-22 to 2026-12-03 (5,543 periods). Idle cash earns FRED's three-month bill rate (`DTB3`). Fills pay IBKR US stock costs. The returns are before UK tax. Then `--family` reran `gold-vix-safe-haven` and `gold-vix-safe-haven-hold15`, so that their records count the family's three trials. Both stay rejected.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.642 against the level 0.95, over 3 trials. StepM does not reject zero alpha at a 10% family-wise error rate. The mean excess return over `GLD` bought and held after costs and tax is −0.000297 a period.

| Metric | This trial, net | `gold-vix-safe-haven-hold15`, net | Buy and hold (`GLD`) |
| --- | --- | --- | --- |
| Total | +94.9% | +76.6% | +665.5% |
| A year | +3.1% | +2.6% | +9.7% |
| Volatility | 12.3% | 12.4% | 18.3% |
| Sharpe ratio | +0.16 | +0.12 | +0.50 |
| Max drawdown | −36.6% | −37.1% | −45.6% |

The hold15 column is its record after this family rerun.

Mean gross exposure was 53.7%, and turnover was 3.0% a rebalance. Costs, summed over the run as a share of capital, were 33.4%. They take 29% of the Sharpe ratio before costs, within Carver's limit of a third.

**The rule was out of gold far more than expected.** `ticker(SPY)` is read on `GLD`'s bars, so the z-score needs 252 + 15 `GLD` bars before it has a value: the rule first held gold on 2005-12-12. From then on, it was out of gold on 42% of days, not the 20% to 30% that the thesis expected. Against a trailing 252-day standard deviation, a day below −1.645 comes much more often than 5% of days. Falls cluster after calm spells, when the trailing deviation is small, and each one starts a 15-day window.

**The root claim is refuted.** From 2005-12-12, `GLD` averaged +7.09 bps a day in the windows after a shock (n = 2,218, standard deviation 130.8 bps, t = +2.55, hit rate 53.8%), against +2.19 bps a day on the other days (n = 3,059, standard deviation 106.4 bps, t = +1.14, hit rate 52.3%). Gold earned more after extreme stock falls in 2005 to 2026, not less. So the rule sold gold in the windows when it earned the most.

**After the source.** Over the 5,284 periods after the sample end, 2005-11-30, the Sharpe ratio was +0.30 against `GLD`'s +0.59, and the mean excess was −0.028% a period. The 259 periods before it are almost all the rule's warm-up in bills, so their Sharpe ratio, +25.2, is a ratio of bill returns with almost no variance, and says nothing. The edge was absent after the source.

**The thesis did not hold.** Each refutation holds: the net Sharpe ratio is far below `GLD`'s, the deflated Sharpe ratio fails, the mean excess over `GLD` is below zero, and `GLD` earned more, not less, in the windows. Only the comparison with the earlier trials is in this trial's favour: the net Sharpe ratio, +0.16, is above `gold-vix-safe-haven-hold15`'s +0.12, and the drawdown is about the same. Read with that trial, the result is that the 15 days after equity stress were good days for gold in 2005 to 2026, whichever trigger marks them. The paper's sample, 1995 to 2005, held a gold bear market to 2000 and the start of a bull market. This one held gold's long rise through 2008, 2011, 2020 and 2025, when stock crises came with rate cuts and money printing that lifted gold for weeks. Neither a rule that buys gold in those windows (the earlier trials) nor one that sells it in them beats holding gold through them.

## What it did without

- **The published paper.** The Wiley page refused the fetch. The full working paper, IIIS Discussion Paper No. 198 (December 2006), was read in its place. Its sample end, 2005-11-30, is the one used. The published version may differ.
- **A true quantile.** The paper marks shocks by the 5% quantile of the whole sample, which looks ahead. A trailing z-score below −1.645 stood in for it, and it fired far more than on 5% of days.
- **The paper's markets.** The paper uses MSCI price indices for the US, the UK and Germany. This trial reads SPY alone, as the US market.
- **A short history.** `GLD` starts in November 2004, so the paper's own sample is not covered. The `wanted` entry from `gold-vix-safe-haven-hold15`, the LBMA gold price from 1968, would test the rule over 1995 to 2005 too.

## Literature issues opened

None. #1079 already asks for a full review of Baur and Lucey (2010). This trial read the working paper, and its findings above can seed that review.
