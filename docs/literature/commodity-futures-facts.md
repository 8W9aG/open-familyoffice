# Facts and Fantasies about Commodity Futures

**Citation.** Gary Gorton (The Wharton School, University of Pennsylvania, and NBER) and K. Geert Rouwenhorst (Yale School of Management). "Facts and fantasies about commodity futures". *Financial Analysts Journal* 62(2), 2006, pp. 47–68. [doi.org/10.2469/faj.v62.n2.4083](https://doi.org/10.2469/faj.v62.n2.4083). The journal details come from Crossref. The open version is [NBER working paper w10595](https://www.nber.org/papers/w10595), June 2004, revised March 2006. The working paper thanks AIG Financial Products "for financial support". AIG sponsored the Dow Jones-AIG Commodity Index, which the paper names. The authors' follow-up says that Gorton consulted for AIG Financial Products from 1996 to 2008. Futures prices come from the Commodities Research Bureau and the London Metals Exchange. No code or data is shared.

**Status.** **Planned.** A long commodity index needs a futures venue with roll costs (#391), and continuous futures built point in time (#464). No code in the repo uses the paper yet.

**Read.** Read on 2026-11-29 from the NBER working paper, revised March 2006, 43 pages. The published article is paywalled, so its text may differ. I extracted the text and read Sections 1 to 6, and Tables 2, 3 and 4 in the source's own figures. I didn't read Section 7 on the business cycle or the appendices closely, and didn't see the figures. For the record since publication, I also read the abstract, introduction and Tables 1, 3 and 6 of the authors' follow-up. That is Bhardwaj, Gorton and Rouwenhorst, ["Facts and fantasies about commodity futures ten years later"](https://www.nber.org/papers/w21243), NBER w21243, June 2015. This page doesn't review the follow-up in full. Bhardwaj is at SummerHaven Investment Management, a commodity manager.

## Summary

**Claim.** An equal-weighted, fully collateralised index of commodity futures earned about the same risk premium and Sharpe ratio as US stocks from 1959 to 2004. It was negatively correlated with stocks and bonds at long horizons, and positively correlated with inflation.

**Method.**

- **Data.** Daily futures prices from the Commodities Research Bureau since 1959, with the London Metals Exchange added. One exchange per commodity, chosen by liquidity.
- **The index.** At each month's start, one dollar in each available commodity's nearest contract that doesn't expire that month, and one dollar of T-bills for each. So it is fully collateralised. It is rebalanced to equal weights monthly.
- **Comparisons.** The S&P 500 total return and Ibbotson's corporate bond index, deflated by the CPI. Correlations over monthly, quarterly, 1-year and 5-year overlapping returns, with Newey–West errors.
- **Costs.** None are charged.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| The index, July 1959 to 2004 (Table 2) | risk premium a year, t-statistic | 5.23%, 2.92 |
| The index | volatility, Sharpe ratio | 12.10%, 0.43 |
| Stocks, the same period | risk premium, Sharpe ratio | 5.65%, 0.38 |
| Monthly returns (Table 3) | skewness, index and stocks | 0.71 and −0.34 |
| Correlation with stocks (Table 4) | monthly, 5-year | 0.05, −0.42 |
| Correlation with inflation | monthly, 5-year | 0.01, 0.45 |
| The worst 5% of months for stocks | index and stocks, mean a month | 1.03% and −8.98% |
| Follow-up, out of sample, 2005 to 2014 | risk premium, t-statistic, Sharpe ratio | 3.67%, 0.76, 0.24 |
| Follow-up, in against out of sample | t-statistic for the difference in means | −0.35 |
| Follow-up, 2005 to 2014 | monthly correlation with stocks | 0.52 |
| Follow-up, 2005 to 2014 | futures and spot returns a year | 5.09% and 9.42% |

## Where the claims go beyond the evidence

**The data have survivors and chosen contracts.** The authors say so: the CRB data "mostly" hold contracts that survived, and the one contract per commodity was chosen by liquidity. They argue that the direction of the bias isn't clear for futures, unlike stocks.

**No costs and no roll timing.** The index trades every contract each month at the settlement price, with no spreads. It rolls at the month's start, not on an index's published roll days. A fund that tracks a real index pays spreads and its roll is known in advance (`goldman-roll.md`).

**The diversification claim rests on long horizons.** The negative correlation with stocks is significant only at 5 years, from overlapping data. Monthly, it is 0.05, and not significant. In the follow-up's out-of-sample decade, the monthly correlation with stocks was 0.52, and 0.60 at one year. The follow-up reads this as a temporary rise in the crisis.

**The premium since publication isn't significant.** Out of sample, the follow-up finds 3.67% a year with a t-statistic of 0.76, and a Sharpe ratio of 0.24. The authors stress that this isn't significantly different from 5.23%. That is true, but ten years can't show that it is significantly above zero either.

**The authors had ties to the industry.** AIG Financial Products funded the original paper and sponsored a commodity index. The follow-up's first author works for a commodity manager. The results may still be right, but the reader should know this.

**Credit.** The authors state the selection and survivor biases, test their rebalancing rule, and give their own out-of-sample check ten years later. The follow-up reports the weak decade in full.

## Use in this repo

**The index's return and correlations (point 1).** The paper's headline is a premium near 5% with a Sharpe ratio near stocks', and diversification at long horizons. For the pool, the short-horizon correlation counts most. The pool score uses a strategy's returns at its own frequency, monthly or finer (`docs/soundness.md`, S1 to S7). Monthly, the paper's correlation with stocks is 0.05, which is near independence, and 0.52 after 2004. The crash tests (`crash.py`) would measure the index in the pool's worst months.

**The premium since 2004 (point 2).** The authors' own out-of-sample decade gives 3.67% a year, with a t-statistic of 0.76. Spot prices rose 9.42% a year while futures returned 5.09%, so the futures curve already priced in much of the rise. That is the roll yield turning negative, which the follow-up describes for oil after 2008. `carry.md` defines commodity carry as the slope from the nearest to the next contract. A long-only index earns positive carry only when that slope is backwardated.

**Front-running the roll (point 3).** `goldman-roll.md` found that traders ahead of the index roll earned 3.71% a year on a calendar spread from 2000 to 2010. Part of that comes out of the index's return, because the index sells its near contract at a worse price on known days. The paper's index rolls at the month's start, before the S&P GSCI's fifth to ninth business days. So its returns don't include that cost. A backtest here should roll on the tracked index's published days, and pay the spread on each roll (#391).

**Commodity ETFs and Yahoo's futures (point 4).** The registry has four of Yahoo's continuous futures (CL, GC, HG, SI) and FRED's WTI spot price. Yahoo's continuous series splice contracts on an unstated day (#464). So a 1-month return across a roll includes the gap between two contracts, not a return an investor earns. An ETF that holds futures is the tradable stand-in. Its return already includes its own roll and its fee. Each fund's prospectus gives its fee and roll schedule, which a strategy unit should take from there, not from this page. Four commodities from Yahoo are far from the paper's equal-weighted basket, so they can't reproduce its diversification.

**No new issue.** #391 (the futures venue and roll costs) and #464 (continuous futures, point in time) already hold the work that a commodity index needs. A long index is a single trial once those land.
