# S&P 100 stocks by traded value, without those that 13F filers leave, weekly

Draw `draw-1226161824`: a revise draw for a weekly strategy in the equities market. It revises `fund-copy-hashed`, in the family of `fund-copy-skilled`. This thesis was written before any test of this rule or of its control.

## In brief

- **Claim:** a book of the S&P 100 does better when it leaves out the stocks that 13F filers are leaving.
- **Rule:** Each week, hold S&P 100 members by traded value, without those that more filers closed than opened over the last 63 days.
- **Result:** Sharpe +0.83 against the universe's +1.00 from 2008 to 2026, with a drawdown of 33% against 36%; candidate.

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

## The result

The test: `scripts/backtest.py`, from 2008-12-09 to 2026-12-24 (4,539 periods), rebalanced weekly. Both units were run once, with the rules above and no other values. The nine earlier trials were rerun at their own recorded times, so that each one's deflated Sharpe ratio counts eleven trials. That changed two of their verdicts from candidate to rejected: `fund-copy-resized-hashed`, now at 0.937, and `fund-copy-resized-skilled`, now at 0.948. [The family's paper](../../papers/fund-copy/README.md) has a dated note on it. The returns, the Sharpe ratios and the drawdowns are net of costs and before UK tax.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.997 against the level 0.95, over the eleven trials of the family. The drawdown is under the cap of 50%. But StepM does not reject a zero alpha at a family-wise error of 10%. After costs and UK tax, the monthly Sharpe ratio is 0.07 below the benchmark's. The deflated Sharpe ratio measures the rule against bills, so its high value says only that the rule earned more than bills.

| Metric | Strategy, net | Control, net | Universe bought and held | 1/N |
| --- | --- | --- | --- | --- |
| Total | +1,726.7% | +1,423.9% | +2,181.1% | |
| A year | +17.5% | +16.3% | +18.9% | +14.9% |
| Volatility | 22.8% | 21.7% | 19.4% | |
| Sharpe ratio | 0.83 | 0.81 | 1.00 | 0.83 |
| Max drawdown | −33.3% | −35.4% | −36.3% | −37.9% |

**The claim passed its own test, but the data do not support it.** The line was a Sharpe ratio above the control's, and 0.83 is above 0.81. That line was too easy, because it asked for no margin. From the first report that mattered, on 2013-10-22, the rule earned 1.7 points a year more than the control (t = 0.85, Newey-West errors with 21 lags). Chance gives a gap of that size often.

**The rule fails as a strategy.** Its Sharpe ratio is below the benchmark's. All of the backtest is after the source's year, 2002, so the check after the source gives the same answer: a mean excess of −0.002% a period.

These readings were made after the test, from the recorded series and the cached simulation. None of them is a trial or changes the verdict:

- **The weights did most of the work.** The control reads no 13F report, and it already has a higher Sharpe ratio than each of the nine earlier trials, whose best is 0.67. The thesis expected this, and said that it carries hindsight.
- **The benchmark's lead comes from the early years.** Until 2013-10-21 there was no report to read, so the rule and the control were one book. That book grew 1 to 2.07, against 2.78 for the benchmark. From then on, the rule grew 1 to 8.82, against 8.22. But it took more risk: its Sharpe ratio over bills for those years was 0.76 against 0.84.
- **The gate cuts far more than the thesis pictured.** It held 55 stocks on an average day, against the control's 96. It left out 39% of the control's weight on average, and 94% on the worst day. The net count of filers falls below 0 for many stocks at once.
- **So the book can be very concentrated.** With no cap, Tesla was 43% of the book in July 2022. The five largest holdings were 44% of it on average. No one should trade the rule in this form.
- **The gap over the control is not steady.** The rule was ahead by 15.5 points in 2020 and 5.7 points in 2022. It was behind by 8.5 points in 2016, 7.6 in 2019 and 7.2 in 2025.
- **The factors leave nothing.** On the Fama-French five factors and momentum, the alpha is +2.4% a year, with a standard error of 2.0 points. The market loading is 1.12, and the profitability loading is −0.26. So the book leans to volatile stocks with low profits. It lost 25.6% in 2022, against 5.4% for the benchmark.

So the family's rules trailed mostly because of how they set weights. What the 13F reports add to a better-weighted book is too small to tell from zero.

## What it did without

- **Reports before 2013.** The SEC's data sets start in the second quarter of 2013. The rule held every member until then, so the gate has 13 years of evidence and not 18.
- **Market values.** Traded value stands in for them. It gives more weight to stocks that trade much for their size, such as Tesla.
- **The former members that were delisted.** The universe is survivor-biased, as the harness warns. This flatters the benchmark too.
- **The source's own text.** It was not read, so this test is of the idea and not a replication.

## Literature issues opened

None. The open issue #1008 covers Chen, Hong and Stein (2002). No web search was made in this unattended run.
