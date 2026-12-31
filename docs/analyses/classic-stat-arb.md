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
