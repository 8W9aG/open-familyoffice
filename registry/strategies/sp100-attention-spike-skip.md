# S&P 100 stocks held each week, less the ones with an attention spike

Draw `draw-1212133117`: a revise draw for a weekly strategy in the equities market, on `sp100-attention`. This is a new trial in that unit's family. This thesis was written before any test.

## In brief

- **Claim:** S&P 100 stocks whose Wikipedia views jump do worse the next week, so a book that leaves them out beats the universe.
- **Rule:** Each week, hold in equal shares every S&P 100 member whose 5-day mean views are at most 1.5 times its 252-day mean.
- **Result:** Sharpe +0.68 against buy-and-hold's +0.94 from 2016 to 2026, with a drawdown of 36% against 36%; candidate.

## The claim

A stock whose Wikipedia article draws abnormally many views this week does worse than the other S&P 100 members over the next week. So hold every S&P 100 member in equal shares each week, but leave out each member whose last 5 days' mean views are more than 1.5 times its mean over the last 252 days. The book beats the universe's buy-and-hold.

## What failed in sp100-attention

`sp100-attention` held the ten members with the highest ratio of 5-day to 252-day mean views. It expected a small gain from the price pressure that Da, Engelberg and Gao (2011) find. After the rerun with quoted spreads it is a candidate, with a Sharpe ratio of +0.72 against buy-and-hold's +0.81 from 2016 to 2026. So it earned less than its benchmark, from about 9.4 times its capital traded a year. Two things failed: the sign of the signal among the largest stocks, and the turnover of a ten-stock book.

This revision changes both. It turns the signal around, and it reads it only to leave out stocks, not to choose them. A book of about ninety stocks changes a few names each week, so it trades much less.

## The mechanism

Retail investors buy the stocks that catch their attention, and they seldom sell short. So a jump in attention brings buyers who pay a high price, and the price falls back when the attention goes. Barber, Huang, Odean and Schwarz (2022) find that the stocks that Robinhood users herded into each day lost 4.7% over the next 20 days. Da, Engelberg and Gao (2011) find a rise in the first two weeks and a reversal within the year. The losers are the attentive buyers who pay the high price. A long-only book can't short the herded stocks, but it can avoid them.

## The sources

- Barber, B. M., Huang, X., Odean, T. and Schwarz, C. (2022). Attention-induced trading and returns: evidence from Robinhood users. *Journal of Finance* 77(6). Reviewed in `docs/literature/robinhood-attention-trading.md`. Its sample ends on 13 August 2020, the last day of Robinhood's user counts. The page doesn't state a day of publication. So the spec gives only `sample_end: 2020-08-13`, and the span after it is out of sample. The paper finds the effect only in stocks under $1 billion; above $1 billion the five-day effect is −0.05% to +0.14% and not significant. These are the largest US stocks, so the source predicts a null result here.
- Da, Z., Engelberg, J. and Gao, P. (2011). In search of attention. *Journal of Finance* 66(5). Only summaries were read for `sp100-attention` (issue #1355): a rise in search volume predicts higher prices for two weeks and a reversal within the year.
- `sp100-attention`, the unit that this revises: the top ten by attention earned less than buy-and-hold.
- Wikipedia page views stand in for Robinhood's user counts and Google's search volume.

## What the dependency graph says

The rule uses no edge of the dependency graph. The graph doesn't hold the Wikipedia view series (`registry/graphs/all.json` names no `wikipedia` series), so it says nothing about this signal.

## The exact rule

- Universe: `sp100-attention`'s 140 tickers, the S&P 100 of 2026-11-29 and the 39 former members still trading. A ticker is held only while `member(sp100)` is 1 as known then. A ticker with no `wikipedia` article has no value and isn't held.
- Horizon: weekly.
- Condition: `member(sp100) > $zero and ratio(mean(views, recent), mean(views, year)) <= $spike`, with `recent: 5`, `year: 252` and `spike: 1.5`. The windows are `sp100-attention`'s. The threshold 1.5 is this unit's own, and no other is tried.
- Sizing: every ticker that passes, long, in equal shares.
- Benchmark: the default, buy-and-hold of the universe.
- Source: `cite: Barber, Huang, Odean and Schwarz (2022)`, `sample_end: 2020-08-13`.

## The result expected, and what refutes it

Expected: a mean excess over buy-and-hold near zero, maybe slightly positive. The book is mostly the members held in equal shares, so its return is mostly theirs. The source finds no effect above $1 billion, so a null result is likely.

Refuted if the mean excess over the benchmark after costs and tax is at or below zero, or the deflated Sharpe ratio over the family's trials is below the harness's level. The `after the source` check also refutes it if the excess after 2020-08-13 is at or below zero.

## The result

The test: `scripts/backtest.py sp100-attention-spike-skip --family`, on Yahoo's daily prices for the 140 tickers and Wikipedia's daily page views, with idle cash at the three-month bill rate, quoted spreads from 2013 and UK tax. The run starts on 2016-07-06, when the 252-day mean of views is first known, and ends on 2026-12-11 (2,625 periods).

**Verdict label: candidate.** The DSR is 0.979 over the family's 2 trials, above the level of 0.95. But the label doesn't mean that the rule beat its benchmark. The check of excess after costs and tax fails, and StepM does not reject a zero alpha.

| Metric | This unit | `sp100-attention` | Buy and hold | 1/N, reset weekly |
| --- | --- | --- | --- | --- |
| A year | +11.8% | +15.6% | +18.6% | +13.7% |
| Sharpe ratio | +0.68 | +0.79 | +0.94 | +0.76 |
| Largest drawdown | −36.2% | −36.0% | −36.3% | −38.0% |

- The mean excess over buy-and-hold is −0.0257% a period, about −6.5% a year.
- Turnover is 1.3% a period, against 18.1% for `sp100-attention`. Costs take 10% of the Sharpe ratio before costs.
- **After the source.** In the 1,590 periods after Barber and others' sample end, 2020-08-13, the Sharpe ratio is +0.90 against the benchmark's +1.06, and the mean excess is −0.026% a period. So the edge did not hold after the source's date either.

**The thesis did not hold.** It named a mean excess over the benchmark at or below zero as a refutation, and the excess is below zero over the whole run and after the source's date. Leaving out the members with an attention spike also earned less than 1/N of the universe reset weekly. So the spiking stocks did not do worse than the others. If anything, they did better, which fits `sp100-attention`'s higher return. This agrees with Barber and others' own finding that the effect is absent among stocks above $1 billion.

Most of the gap to buy-and-hold is not the signal. Buy-and-hold lets the winners grow, and this book sets each member back to an equal share every week. The weekly 1/N column shows that cost of rebalancing. The rule's own part is the gap from 1/N, about −1.9% a year.

The family rerun left `sp100-attention` a candidate, now with a DSR of 0.992 over 2 trials, so its write-up needs no note.

## What it did without

- **Robinhood's user counts and Google search volume.** Wikipedia page views stand in for them.
- **Smaller stocks.** Barber and others find the effect only below $1 billion. These are the largest US stocks.
- **Delisted members.** The universe is today's members and 39 former ones still trading, so it is survivor-biased. On 2016-08-17 only 91 of the S&P 100's members had a price here.
- **One threshold.** The value 1.5 was chosen before the test, and no other was tried.

## Literature issues opened

None. `docs/literature/robinhood-attention-trading.md` covers Barber and others (2022), and issue #1355 covers Da, Engelberg and Gao (2011).
