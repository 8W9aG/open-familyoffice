# S&P 100 stocks held each week, less the ones with an attention spike

Draw `draw-1212133117`: a revise draw for a weekly strategy in the equities market, on `sp100-attention`. This is a new trial in that unit's family. This thesis was written before any test.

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
