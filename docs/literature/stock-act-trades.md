# Do Senators and House Members Beat the Stock Market? Evidence from the STOCK Act

**Citation.** William Belmont, Bruce Sacerdote, Ranjan Sehgal and Ian Van Hoek (Dartmouth College. Sacerdote is also at the NBER and J-PAL). "Do senators and house members beat the stock market? Evidence from the STOCK Act." *Journal of Public Economics* 207, March 2022, article 104602. [doi.org/10.1016/j.jpubeco.2022.104602](https://doi.org/10.1016/j.jpubeco.2022.104602). Received 17 November 2021, accepted 15 January 2022. The Russell Sage Foundation supported the work. The authors don't release their hand-collected data or code.

**Status.** **Planned.** #976 tests whether buying what members of Congress disclose beats the market, on `congress-trades` (`open_familyoffice/data/filings/congress.py`, #814). This paper is that test's main prior result for the years since the STOCK Act. No code in the repo depends on it yet.

**Read.** Read on 2026-12-01 from the published PDF, 7 pages, that the maintainer attached to #955. I read its whole text, extracted with `pdftotext`. The extraction drops minus signs. So I read Tables 1 to 3, A1 and the start of A2 on page images, and took each sign from there. I didn't see Figures 1 and 2 beyond their captions and the text that describes them. The rest of Table A2, on page 7, came only as extracted text, so its signs are unknown.

## Summary

**Claim.** From 2012 to 2020, the stocks that senators and House members bought and sold did no better than matched benchmarks. That holds on average, for frequent traders, for the senators investigated in 2020, and in the right tail of returns.

**Method.**

- **Data.** Every Periodic Transaction Report of current and former members, January 2012 to December 2020, hand-collected from the Senate's eFD site and the House Clerk's site. Electronic and paper filings are both included, and stock trades from annual reports are added. Trades of the member, the spouse and dependent children count. The sample keeps listed stocks with CRSP returns: 31,329 House trades and 10,995 Senate trades.
- **Amounts.** Each trade's value comes in one of 11 brackets. Same-day trades of one security by one member are added at each bracket's low end. They are then put in 5 buckets, from $1,000 to over $250,000, for weighting.
- **Returns.** Buy-and-hold abnormal returns (BHARs) from the trade date, at 1, 3, 6 and 12 months. The benchmarks are the CRSP value-weighted index, an industry-size portfolio (4-digit SIC and market-cap quintile), and DGTW portfolios. Cumulative abnormal returns (CARs) against the Fama–French three-factor and Carhart four-factor models come from the WRDS event tool. A stock that leaves CRSP earns its benchmark's return after that.
- **Preferred benchmarks.** The industry-size and DGTW portfolios, as a non-parametric way to remove size, value and industry returns.
- **Further tests.**
  - Trades weighted by value, by party, and by frequent traders (50 or more trades a year).
  - A regression on the four senators investigated in 2020, with a dummy for a committee that oversees the stock's industry.
  - The 95th and 99th percentiles of returns, against random stocks from the same day and the same size, book-to-market and momentum quintiles. The errors are bootstrapped.
  - Market timing: the market's excess return in months of net buying against net selling.

**Findings, as the source reports them.** Means of abnormal returns, from the trade date, before costs. Each sign is from the page images.

| Setting | Measure | Value |
| --- | --- | --- |
| Stocks traded against the CRSP index (Table 1) | NYSE size decile, tech share | 9.1 against 9.3, 19.7% against 23.4% |
| House purchases, N = 15,710 (Table 2) | BHAR, industry-size, at 3, 6, 12 months | −0.0024, −0.0026, −0.0049 |
| Senate purchases, N = 5,878 (Table 2) | BHAR, industry-size, at 1, 3, 6 months | −0.0007, −0.0016, −0.0036 |
| House sales, N = 15,529 (sales panel, printed under Table 3) | BHAR, industry-size, at 3, 6, 12 months | −0.0015, −0.0011, −0.0047 |
| Senate sales, N = 5,117 (same panel) | BHAR, industry-size, at 6 and 12 months | −0.0027, +0.0001 |
| All trades, value-weighted (Fig. 2, text) | one-year BHAR, purchases and sales | −44 bp, −115 bp |
| Frequent traders (text) | one-year BHAR, purchases and sales | −47 bp, −60 bp |
| Purchases, actual against random (Table A1) | 95th percentile at 6 months | 0.400 against 0.411 |
| Purchases, actual against random (Table A1) | 99th percentile at 1 year | 1.199 against 1.221 |
| Investigated senators × 2020 (Table 3) | six-month BHAR on sales | −0.00938 (s.e. 0.0191) |
| Committee oversees the industry (Table 3) | six-month BHAR on buys and sales | +0.00286 (0.00572), +0.00648 (0.00902) |
| Market timing (text) | market excess return, net-buy against net-sell months | 97 bp in 49 months against 150 bp in 59 months, not significant |

The authors state that about 30% of trades appear in transaction reports but not in annual reports, and about 10% the other way.

## Where the claims go beyond the evidence

**Trade date, not disclosure date.** Every return starts on the trade date, up to 45 days before the trade was public. That favours finding an edge, so a null result here is strong. But it says nothing directly about a strategy that trades on the filing, which no outside investor could do earlier.

**No costs.** The authors say they "have not accounted for any transactions costs". They call the significant sales result "modest, and likely similar to the transaction costs needed to trade".

**Benchmarks disagree in places.** The Carhart CARs at one year are large and positive for Senate purchases (+0.0564) and House sales (+0.0993), against the preferred benchmarks. The authors' footnote 6 blames extreme factor loadings, with some six-month CARs of −230% or lower. They then prefer the non-parametric benchmarks, which suits the null they report.

**Many splits, no correction.** The paper tests two chambers, two sides, four horizons and five benchmarks, then party, frequency, value weighting, investigated senators and committees. It reports no family-wise correction. It mostly finds nulls, so this matters less than it would for a claimed edge.

**Means can hide a few informed trades,** as the authors say themselves. The right-tail test against random picks answers part of that. It doesn't answer insider trades that lost money. Nor does it answer tips passed to people outside the disclosure.

**A table out of place.** The sales panel of Table 2 is printed under Table 3's caption, which describes the regression. The text treats it as Table 2's Panel B.

**Data not released.** The hand-collected trades aren't published, so the results can't be checked from the paper alone.

**Credit.** The authors state each main limit. Insider trades may be masked or unprofitable, friends and family outside the disclosure may trade, and the Act may have worked. They test frequent traders and the investigated senators directly. They also report Table A2's one-year return for each frequent trader by name.

## Use in this repo

**#976 should expect a null, and say so before it runs.** This paper finds no edge from the trade date, from 2012 to 2020. `congress.py` dates each trade at the day after its filing, which is later. So #976 is less likely still to find one. Its pre-registered thesis should state that prior, and the result that would refute it.

**The random-pick null fits the harness.** Table A1 compares the right tail of actual picks with stocks picked at random on the same day, matched on size, book-to-market and momentum. #976 can do the same with random tickers from the registry on each filing day, so a tail of big winners isn't read as skill.

**Committees and frequent traders.** The committee-oversight dummy is near zero, and frequent traders slightly underperform. #976's optional split by committee, which needs `unitedstates/congress-legislators`, has little support from this paper. It should still be run as a pre-registered trial if it runs at all.

**A regime change across studies.** Ziobrowski et al. found large edges in 1993–1998 and 1985–2001 (`senate-stock-investments.md`, `ziobrowski-house-2011.md`), from the trade date. Eggers and Hainmueller found none for 2004–2008 (`capitol-losses.md`). This paper finds none for 2012–2020. The repo's dataset starts at the STOCK Act's online filings, so only the later regime applies to it.

**Amounts.** The paper adds same-day trades at each bracket's low end, then weights by 5 buckets. `congress.bars` keeps each bracket's low and high sums. So #976 can weight by either end or the midpoint, and should say which before the run.

**Follow-up.** #1060 reviews Cherry, Heitz and Jens (2017), whom the paper cites for senators' sales avoiding losses. It is the one cited result in this literature that the repo hasn't reviewed.
