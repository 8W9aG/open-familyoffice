# S&P 100 stocks whose breadth of 13F ownership rose the most, weekly

Draw `draw-1219055244`: a revise draw for a weekly strategy in the equities market. It revises `fund-copy-skilled`, and it is the ninth trial of that family. This thesis was written before any test of this rule.

## In brief

- **Claim:** the S&P 100 stocks that gain the most 13F filers as holders earn more than the universe does.
- **Rule:** Each week, hold the 20 S&P 100 members with the largest net gain of holders over the last 63 days, else bills.
- **Result:** Sharpe +0.67 against the universe's +1.00 from 2008 to 2026, with a drawdown of 31% against 36%; candidate.

## The claim

Among the members of the S&P 100, the 20 stocks with the largest net gain in the number of 13F filers that hold them earn more than the universe does over the next weeks. So a book of those 20 stocks earns a higher Sharpe ratio than the universe bought and held.

## What failed in the family, and what this trial changes

`fund-copy-skilled` copies the positions that the most skilled filers open. [The paper on the family](../../papers/fund-copy/README.md) gives three reasons why it trailed its benchmark, with a Sharpe ratio of 0.58 against 0.99:

1. **Skill does not persist.** The top fifth of filers by skill trailed the bottom fifth by 0.32 points over the next 63 days (t = −1.5). Filers that a hash chose did as well. So the choice of filers adds only noise, and it throws away four fifths of the reports.
2. **The test is too weak.** The rule holds each stock that more filers opened than closed. That is about 66 stocks on an average day, or half of the universe. Such a book can differ little from 1/N.
3. **Equal weights are reset each week.** Buy-and-hold lets its winners grow, and the rule sells them.

This trial changes the first two. It counts every eligible filer, and it ranks the stocks by the count and holds the top 20, which is a fifth of the index. It does not change the third, so one test has one idea.

## The mechanism

The number of institutions that hold a stock is its *breadth of ownership*. Chen, Hong and Stein (2002) test whether the change of breadth from one quarter to the next predicts returns when short sales are constrained. A 13F filer reports long positions only. A manager who thinks that a stock is too dear, and who cannot or may not sell short, holds none of it. So when breadth falls, more bad opinions are outside the price, and the stock is dear. When breadth rises, the price holds more of the opinions, and the stock is less likely to be dear. The people who lose are the optimists who hold the narrowly owned stocks.

The counter-arguments are strong:

- S&P 100 stocks are the easiest in the world to borrow and sell short. The mechanism needs a constraint that hardly binds here. The constraint that remains is the mandate of the many managers who may only hold long.
- A report is public up to 45 days after the quarter ends, so the change is old when the rule reads it.
- The count is not scaled by the number of filers that could still open the stock. Almost every filer holds the largest stocks already, so these have little room to gain.
- The paper found that funds open positions in stocks with recent gains, so the ranking may be momentum under another name.
- The paper's mean gain after an opened position was +0.19% over 63 days (t = 0.9), over every filer. That is weak support.

## The sources

- Chen, J., Hong, H. and Stein, J. C. (2002). Breadth of ownership and stock returns. *Journal of Financial Economics* 66(2–3), 171–205. The open issue #1008 asks for its review. The paper was not read for this unit: its question and its mechanism are as that issue and `registry/datasets/sec-13f.yaml` give them. So this thesis gives its year of publication, 2002, and no sample end. The whole backtest is after that year.
- [The paper on the family](../../papers/fund-copy/README.md), published on 2026-12-18, whose data end in December 2026. **This thesis carries hindsight from it.** The decision to drop the skill ranking comes from results on the same stocks and the same years as this test. So the harness's check after the source's date says nothing about that decision.
- Unattended run: no web search was made.

## What the dependency graph says

The graph has no series of 13F positions, so it has no edge for or against this rule. The thesis uses no edge.

## The exact rule

- Universe: the 140 tickers of `fund-copy-skilled`. Only the members of the S&P 100, as known then, can be held.
- Horizon: weekly.
- Signal: `sum(followed(hash, least, hold, share), window)` with `share: 1`. With a share of 1, the hash chooses every eligible filer. So the signal is the number of eligible filers that opened a position in the stock, less the number that closed one, in the reports made public in the last `window: 63` daily bars, which is one quarter of reports.
- Eligible filer: one with at least `least: 5` earlier opened or closed positions whose `hold: 63` bars have ended, as in the family.
- Gate: the stock is a member, and its signal is above 0. The second part keeps the book in bills before the first reports of 2013.
- Sizing: equal shares of the 20 stocks with the highest signal (`top: 20`), long only. With fewer than 20 stocks, equal shares of those. With none, three-month Treasury bills.
- Benchmark: the universe bought and held, as for the family.
- The values of `least`, `hold` and `window` are the family's. `top` is a fifth of the index, the usual sort of the literature. None was tuned, and no other value will be tried in this unit.

## The result expected, and what refutes it

Expected: a small gain over the family's other trials, from the stronger signal and the smaller book, and still a Sharpe ratio below the benchmark's. The rule holds bills until 2013, while the benchmark holds stocks from 2008, so the full span is hard to win.

Refuted if the Sharpe ratio after costs is not above the benchmark's. The weaker claim, that breadth is better than the choice of filers, is refuted if the Sharpe ratio is not above that of each of the family's eight earlier trials.

## The result

The test: `scripts/backtest.py`, then `scripts/rejudge.py` to count the family's trials, from 2008-12-09 to 2026-12-18 (4,535 periods), rebalanced weekly. Idle cash earned the three-month bill rate. It was run with the rule above and no other values. The eight earlier trials were rerun at their own recorded times, so that each one's deflated Sharpe ratio counts nine trials.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.995 against the level 0.95, over the nine trials of the family. The drawdown of 31.3% is under the cap of 50%. But StepM does not reject a zero alpha at a family-wise error of 10%, and the Sharpe ratio after costs and tax is below the benchmark's. The deflated Sharpe ratio measures the rule against bills, so a high value says only that the rule earned more than bills.

| Metric | Strategy, net | Universe bought and held | 1/N |
| --- | --- | --- | --- |
| Total | +543.6% | +2,159.7% | |
| A year | +10.9% | +18.9% | +14.7% |
| Volatility | 16.9% | 19.4% | |
| Sharpe ratio | 0.67 | 1.00 | 0.82 |
| Max drawdown | −31.3% | −36.3% | −37.9% |

**The thesis is refuted.** The Sharpe ratio is not above the benchmark's. All of the backtest is after the source's year, 2002, so the check after the source gives the same answer: a mean excess of −0.030% a period.

**The weaker claim held.** The Sharpe ratio of 0.67 is above that of each of the eight earlier trials, which run from 0.53 to 0.63. Costs took 4% of the Sharpe ratio, against 9% for `fund-copy-skilled`.

These readings were made after the test, from the recorded series. None of them is a trial or changes the verdict:

- **From the first holding.** The rule held bills until 2013-10-29. From then, it grew 1 to 6.40, against 8.10 for the benchmark. Its Sharpe ratio over bills was 0.72 against 0.84. So the years in bills explain only part of the gap. The mean shortfall of 1.6 points a year is within chance (t = −0.7).
- **Against the family.** From the same day, it earned 3.8 points a year more than `fund-copy-skilled` (t = 2.0), and 2.8 points more than the best sibling, `fund-copy-weighted-hashed` (t = 1.2). These t-statistics are not corrected for the choice of this comparison, and the family's paper suggested the change. So they are weak evidence.
- **Momentum is a large part of it.** On the Fama-French five factors and momentum, the rule loads +0.25 on momentum (standard error 0.02), against +0.10 for `fund-copy-skilled`. Its alpha is +0.6% a year, with a standard error of 2.4 points. So the factors leave nothing that the data separate from zero. Funds open positions in stocks that have risen, as the thesis warned.
- **The years differ much.** The rule gained 35.7% in 2023 and 34.3% in 2024, against 15.8% and 22.1% for the benchmark. It lost 15.2% in 2022, against 5.4%. In 2026 so far it has lost 0.1%, while the benchmark gained 24.0%.

So the count of all filers is a better way to read these reports than the choice of a few, but it is not a reason to leave the universe. What it adds looks like momentum, which `sp100-momentum-12-1` reads from prices with no wait of 45 days.

## What it did without

- **Reports before 2013.** The SEC's data sets start in the second quarter of 2013, so the rule held bills for the first five years of the test. The 2008 crisis is in the test only as a time in bills.
- **A measure of the constraint.** The mechanism needs stocks that are hard to sell short. No registered dataset gives the cost to borrow a stock, and S&P 100 stocks are cheap to borrow. A test in small stocks would be fairer to the source.
- **The former members that were delisted.** The universe is survivor-biased, as the harness warns. This flatters the benchmark too.
- **The paper's own text.** It was not read, so this test is of the idea and not a replication.

## Literature issues opened

None. The open issue #1008 covers Chen, Hong and Stein (2002). No web search was made in this unattended run.
