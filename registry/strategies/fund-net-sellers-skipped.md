# S&P 100 stocks by traded value, without those that 13F filers leave, weekly

Draw `draw-1226161824`: a revise draw for a weekly strategy in the equities market. It revises `fund-copy-hashed`, in the family of `fund-copy-skilled`. This thesis was written before any test of this rule or of its control.

## The claim

A follower of Form 13F should use the reports to leave stocks out, not to choose a few. A book of the S&P 100, weighted by traded value, earns a higher Sharpe ratio when it leaves out the stocks that more 13F filers closed than opened over the last quarter.

## What failed in the family, and what this trial changes

`fund-copy-hashed` has a Sharpe ratio of 0.58, against 0.99 for the universe bought and held. [The paper on the family](../../papers/fund-copy/README.md) and `fund-breadth-top-fifth` point to four faults:

1. **It reads a fifth of the filers.** The hash throws the other reports away. `fund-breadth-top-fifth` counts every filer, and has the highest Sharpe ratio of the family, 0.67.
2. **It resets equal weights each week.** So it sells the stocks that rose, while buy-and-hold lets them grow. The paper gives this as the plain cause of the gap. No trial has changed it.
3. **It holds bills until October 2013.** The rule reads "no report" as "do not hold". The benchmark holds stocks through those years.
4. **It treats an opened position as a reason to hold.** The mean gain over the universe after an opened position is only +0.19% in 63 days (t = 0.9).

This trial changes all four. It counts every filer, it weights by traded value, and it holds each member unless the reports speak against it. Four changes at once can't be told apart in one run. So a control, `fund-net-sellers-kept`, is set here too: the same book with no 13F reading. The difference between the two is what the reports add.

## The mechanism

**The gate.** Chen, Hong and Stein (2002) ask whether a fall in the breadth of ownership predicts low returns. A 13F filer reports long positions only. A manager who thinks that a stock is too dear, and who may not sell short, holds none of it. So when holders leave, more bad opinions are outside the price, and the stock is dear. The people who lose are the optimists who still hold it.

**The weights.** A stock's traded value rises with its price and its size. So weights in proportion to it grow with the winners, as a value-weighted book does, and need little trading. This part claims no edge. It only removes a cost that the family's rule put on itself.

The counter-arguments are strong:

- S&P 100 stocks are easy to borrow and sell short, so the constraint hardly binds.
- The reports are up to 45 days old when they become public.
- The paper finds that a closed position was right by only +0.08% over 63 days. That is close to nothing.
- Traded value also rises with turnover. So the book leans to stocks that trade much for their size, which are often volatile.

## The sources

- Chen, J., Hong, H. and Stein, J. C. (2002). Breadth of ownership and stock returns. *Journal of Financial Economics* 66(2–3), 171–205. The open issue #1008 asks for its review. The paper was not read for this unit, so this thesis gives its year of publication, 2002, and no sample end. The whole backtest is after that year.
- [The paper on the family](../../papers/fund-copy/README.md), published on 2026-12-18, and the write-up of [`fund-breadth-top-fifth`](fund-breadth-top-fifth.md). **This thesis carries hindsight from both.** Their data are the same stocks and the same years as this test. The choice to let winners grow comes from the knowledge that a few stocks led the index from 2013 to 2026. So a better result than the family's is no evidence for the weights.
- Unattended run: no web search was made.

## What the dependency graph says

The graph has no series of 13F positions, so it has no edge for or against the gate. The thesis uses no edge.

## The exact rule

- Universe: the 140 tickers of the family (`sp100-listed`). Only the members of the S&P 100, as known then, can be held.
- Horizon: weekly.
- Weight: in proportion to the stock's median daily traded value in US dollars over the last `year: 252` bars, long only, with no cap.
- Gate: `sum(followed(hash, least, hold, share), window) >= 0`, with `share: 1`, so that every eligible filer counts. A stock is left out when more eligible filers closed a position in it than opened one, in the reports made public over the last `window: 63` bars. With no reports, the sum is 0 and the stock is held.
- Eligible filer: one with at least `least: 5` earlier events whose `hold: 63` bars have ended, as in the family.
- Benchmark: the universe bought and held, as for the family.
- Control: `fund-net-sellers-kept` has the same weights with no gate. It counts as a trial of the family.
- The values of `least`, `hold` and `window` are the family's, and 252 bars is one year. None was tuned, and no other value will be tried in this unit.

**Why not weight by market value?** The share counts in `sec-xbrl` start in late 2009, and the pulled data have none for Visa or Berkshire Hathaway. Traded value is known for every stock from its prices, and each share class of Alphabet has its own.

## The result expected, and what refutes it

Expected: a Sharpe ratio well above the family's 0.53 to 0.67, almost all of it from the weights and from the years 2008 to 2013. The gate should add little. The benchmark's Sharpe ratio of about 0.99 will be hard to beat, because it bought today's members in 2008.

- **The claim is refuted** if the Sharpe ratio after costs is not above the control's.
- **The rule fails as a strategy** if its Sharpe ratio is not above the benchmark's.
