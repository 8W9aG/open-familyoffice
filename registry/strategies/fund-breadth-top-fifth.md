# S&P 100 stocks whose breadth of 13F ownership rose the most, weekly

Draw `draw-1219055244`: a revise draw for a weekly strategy in the equities market. It revises `fund-copy-skilled`, and it is the ninth trial of that family. This thesis was written before any test of this rule.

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
