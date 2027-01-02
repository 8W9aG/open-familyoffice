# Does classic statistical arbitrage still pay after costs? (2026-12-31)

Avellaneda and Lee (2010) split each share's return into 15 common factors and a rest. They buy a share whose rest fell too far, and sell one whose rest rose too far. They report a mean yearly Sharpe ratio of 1.44 from 1997 to 2007, and 0.9 from 2003 (`docs/literature/avellaneda-lee-stat-arb.md`). Our stock rules never tested it. This page fixes the rule before any result. The numbers are those of the paper, so nothing is tuned.

## The rule SA1

- **Shares:** the cheapest third to trade, by our estimate of the spread, of the US shares with a price of USD 3 or more and a middle traded value of USD 1 million a day. The list is new each month.
- **Factors:** 15 principal components of 252 days of standardised returns, new every 5 sessions. The returns are already net of the market and of small companies.
- **The rest:** a regression of 60 days on the factors, and a fit of its return to the mean. A share counts only if the fit returns in half of 60 days or less (a speed above 252/30).
- **Trade:** buy when the score falls below −1.25, and close above −0.50. Sell short above +1.25, and close below +0.75. The scores are centred.
- **Size:** 1% of the capital for each open share. The factor hedge is made in the same shares, so opposite trades cancel. The gross size is at most 200%.
- **Delay:** the signal uses the close of one day, and the trade is at the close of the next.
- **Costs:** the estimated half spread with 5 basis points of commission, on each net change. The borrow is 0.5% a year.

## A pass

- a monthly Sharpe ratio of +0.6 or more from 2018, after costs, and a t-statistic of 2 or more over all years. This is one published idea.
- a ratio above 0 before 2018, and above 0 from 2023.

The result before costs, and the result with no delay, are reported to show what fails. They can't make a pass.

## Result: SA1 fails, on its costs alone

The test runs from January 2008 to December 2026, with 293 open shares on average.

| | All years | To 2017 | From 2018 | From 2023 | A year |
| --- | --- | --- | --- | --- | --- |
| **SA1 after costs** | **−2.77 (t −12.1)** | −2.79 | −2.77 | −2.41 | −11.8% |
| SA1 before costs | +0.83 (t +3.6) | +0.88 | +0.77 | +0.86 | +3.3% |
| No delay, before costs | +1.04 (t +4.6) | +1.12 | +0.96 | +0.99 | +4.5% |
| No delay, after costs | −2.47 (t −10.8) | −2.63 | −2.29 | −1.93 | −10.7% |

- **The effect is real and steady.** Before costs it holds in each period, 16 years after the paper.
- **It is far too small for us.** Each dollar traded earns 1.95 basis points and costs 8.63. About 5 of those are the commission, and the rest is the spread.
- **Without any spread it still fails.** The commission alone is more than twice the gain. The rule trades 68% of the capital each day.
- **Its use is as an input.** A forecast that costs nothing to hold can choose the better time for a trade that another signal wants.
