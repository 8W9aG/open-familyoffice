# Statistical Arbitrage in the U.S. Equities Market

**Citation.** Marco Avellaneda (Courant Institute of Mathematical Sciences, New York University, and Finance Concepts, Paris) and Jeong-Hyun Lee (Courant Institute). "Statistical arbitrage in the US equities market". *Quantitative Finance* 10(7), 2010, pp. 761–782. [doi.org/10.1080/14697680903124632](https://doi.org/10.1080/14697680903124632). The journal details come from Crossref, which lists no correction or retraction. The authors' preprint is open: [first draft 11 July 2008, this version 15 June 2009](https://math.nyu.edu/~avellane/AvellanedaLeeStatArb20090616.pdf). The preprint names no funding and no data vendor. It shares no code and no data.

**Status.** **Planned.** #2998 would add principal-component residuals to the rule grammar, and this paper gives that operator its rule and its parameters. No code in the repo uses the paper yet.

**Read.** Read on 2026-12-14 from the authors' preprint of 15 June 2009, 47 pages. I downloaded the PDF, extracted its text with `pdftotext`, and read all of it in the source's own text: Sections 1 to 8 and the appendix. The tables of Sharpe ratios are images, so I read Tables 4, 5, 6, 8 and 9 from the page images. I looked at Figures 16 and 18 only, so I did not see the other PNL charts and the figures of 2007. I did not read the journal version, so its numbers may differ from the preprint's.

## Summary

**Claim.** A stock's return, less the part that sector funds or principal components explain, behaves as a mean-reverting process. A market-neutral book can trade that residual against its factors. After 10 bp a round trip, the principal-component version earned an average Sharpe ratio of 1.44 a year from 1997 to 2007. Most of that came before 2003.

**Method.**

- **Universe:** every US stock with a market capitalisation above \$1 billion on the trade date, about 1,417 stocks on 1 May 2007. The authors say that the cap filter on the trade date "avoids survivorship bias". They don't say whether the data keep delisting returns.
- **Factors, three kinds:**
  - **Principal components:** the eigenvectors of the correlation matrix of standardised daily returns over the last 252 days. Each factor is an "eigenportfolio" whose weight in each stock is the eigenvector's entry divided by the stock's volatility. The strategy keeps either 15 factors, or as many as explain a set share of the variance: 45%, 55%, 65% or 75%.
  - **Actual sector ETFs:** 15 of them, each stock against one ETF, from 2002.
  - **Synthetic sector ETFs:** cap-weighted sector indices of the universe's stocks, so that a test can start in 1996.
- **Residual:** each day, regress the stock's last 60 daily returns on its factors. Sum the 60 residuals into a path, and fit an AR(1) to it, read as an Ornstein-Uhlenbeck process. The fit gives the speed κ, the mean m and the equilibrium deviation σ_eq. The authors chose 60 days because it is "roughly one earnings cycle".
- **Filter:** trade a stock only when κ > 252/30, that is, a mean-reversion time under 30 days. When κ falls below that, close the trade.
- **The s-score:** (X − m) / σ_eq, which the appendix reduces to −m / σ_eq. The authors centre each stock's m on the cross-sectional mean of m, because "we obtained consistently better results in back-testing".
- **Trades:** open long at s < −1.25, and open short at s > +1.25. Close a short at s < +0.75, and close a long at s > −0.50. Each trade is \$1 of the stock against β dollars of its factors. The book is "bang-bang": the full amount goes in when a signal opens, and nothing changes until it closes.
- **Hedge:** the actual-ETF book hedges each sector with its ETF. The principal-component and synthetic books hedge only their total beta, with SPY.
- **Sizing and costs:** 2+2 leverage, \$2 long and \$2 short for each dollar of equity, chosen to give about 10% volatility in 2002–2004. Fills are at the same day's close as the signal. Costs are 5 bp a trade, 10 bp a round trip, with no borrow fee.
- **Trading time:** a variant scales each day's return by the 10-day average volume over that day's volume. So a move on high volume counts for less.
- **Metric:** the Sharpe ratio (μ − r)/σ of each calendar year. The "since inception" figure is the mean of the yearly ratios, not the ratio of the whole series.

**Findings, as the source reports them.**

| Setting | Measure | Number | From |
| --- | --- | --- | --- |
| 15 principal components, 1997–2007 | mean of yearly Sharpe ratios | 1.44 | Abstract, Table 6 |
| The same, 2003–2007 | mean of yearly Sharpe ratios | 0.9 | Abstract, and Table 8 |
| The same, by year 1997–2002 | yearly Sharpe ratios | 1.4, 1.4, 0.2, 2.2, 2.6, 3.4 | Table 6 |
| The same, by year 2003–2007 | yearly Sharpe ratios | 0.9, 2.2, 1.2, 1.0, −0.7 | Table 6 |
| Factors for 45%, 55%, 65% of variance, 2003–2007 | mean of yearly Sharpe ratios | 0.6, 0.7, 0.4 | Table 8 |
| One factor, 2003–2007 | mean of yearly Sharpe ratios | 0.7 | Table 8 |
| Factors for 75% of variance | result | "steady losses" | Section 5.4, text only |
| Synthetic ETFs, 1996–2007 | mean of yearly Sharpe ratios | 1.1 | Table 4 |
| Actual ETFs, 2002–2007 | mean of yearly Sharpe ratios | 0.9 | Table 5 |
| Actual ETFs, 2003–2007 | mean of yearly Sharpe ratios | 0.6 | Table 5 caption |
| Actual ETFs in trading time, 2003–2007 | mean of yearly Sharpe ratios | 1.51 | Abstract, Table 9 |
| August 2007 | drawdown | 5% for principal components, 10% for ETFs | Section 7 |
| Typical residual | drift, reversion time, equilibrium volatility | about 15 bp, 7 days, 300 bp | Section 4.2 |
| Factors for about 50% of variance | count | between 10 and 30, inversely with the VIX | Section 8 |

## Where the claims go beyond the evidence

**"Always out-of-sample" covers the estimates, not the rules.** The betas and the residual fits use only the past 60 days. But the authors chose the entry and exit levels on 2000–2004 and the leverage on 2002–2004. They also kept the centring of m because it gave better backtests. Those periods lie inside the reported results, so the rule was chosen on its own test data.

**The trades fill at the close that made the signal.** The s-score uses today's close, and the trade fills at that same close. A residual that is far from its mean today is partly the bid-ask bounce, which a fill at that close captures. The authors charge 5 bp a side for slippage, but they report no variant that waits one day.

**The abstract's ETF number is the synthetic one.** The abstract says that strategies "based on ETFs achieved a Sharpe ratio of 1.1 from 1997 to 2007". Table 4 gives 1.1 for the synthetic indices from 1996. The actual ETFs start in 2002, and Table 5 gives them 0.9 for 2002–2007 and 0.6 for 2003–2007.

**Two exit rules.** Section 1 says that trades exit at 0.5 standard deviations "uniformly across all stocks". Section 4.1 closes shorts at 0.75 and longs at 0.50. It gives the training period for that choice as 2000–2002, but two lines before it says 2000–2004.

**No intervals, and a mean of yearly ratios.** The paper gives no standard error, no test against zero and no count of configurations tried. Its "since inception" Sharpe ratio is the mean of yearly ratios, which differs from the ratio of the whole series. The authors say that they experimented with other residual models, but they don't count those trials.

**Costs leave out the short side.** Every trade shorts a stock or its factors. The PNL equation charges the bill rate on the net cash, with "no spread between lending and borrowing rates", and no borrow fee. With 2+2 leverage, a borrow fee would fall on two dollars for each dollar of equity.

**One market, one decade, and a decay.** All results are US stocks from 1996 to 2007. The authors report the decay themselves: synthetic ETFs earn nothing after 2004, and every principal-component variant loses money in 2007. They also state that "more studies, particularly after 2007, may be required".

**Credit.** The authors fix the 60-day window for every stock, report the variants that lose, such as 75% of the variance, and show the year-by-year tables. They say that the 10-day volume window "was chosen as an educated first guess" and was not optimised.

## Use in this repo

**The parameters that #2998's operator needs (point 1).** The paper fixes eight numbers:

- the correlation window, 252 days.
- the factor count, 15, or the share of variance, 55%.
- the residual window, 60 days.
- the speed filter, κ > 252/30.
- the entry level, 1.25.
- the exit levels, 0.75 for shorts and 0.50 for longs.
- the centring of m across stocks, on or off.
- in trading time, the volume window, 10 days.

#2998 estimates 3 to 4 parameters, which is too few for the paper's rule. The grammar's `band` operator (`open_familyoffice/sizing/band.py`) already opens at one line and closes at another. So the entry and exit could be a `band` over the s-score, if #2998's operator returns it. `band` has one close line, so the paper's asymmetric exit would need two bands, or the symmetric 0.5 of Section 1. Every one of these choices is a trial (#7), so fix the paper's values before the first run.

**The decay, for a test after 2007 (point 2).** Table 6 gives a mean of 1.87 for 1997–2002 and 0.92 for 2003–2007, with −0.7 in 2007. The paper's evidence ends in 2007, so the registry's history from 2008 is all after the source. `papers/strategy-families/` already reports a median fall of 0.21 to 0.32 in the Sharpe ratio after a source's date. `post-publication-decay.md` gives 58% across 97 predictors. From 0.9, either rule leaves a Sharpe ratio near 0.4 to 0.7 before the repo's costs. The repo's own short-term reversal on the S&P 100, `sp100-weekly-reversal`, lost 45% a year from 2008, and the harness rejected it. That rule has no factors and holds every member, so it is not this rule. But it shows how much a cost on every fill can take from a reversal book.

**The universe (point 3).** The issue calls the S&P 100 survivor-biased and names #663, but #663 is about crypto. The S&P 100 universe has had its departed members since #865, #890 and #1352. `sp100-weekly-reversal` lists 39 former members on Yahoo and 17 delisted ones from Alpha Vantage. Sixteen former members still have no prices, and those are the worst cases for a book that buys losers. So the bias is smaller than the issue says, but it has the same sign. The larger difference is size. The paper's universe has about 1,400 stocks, and the S&P 100 about 100. With 100 stocks, 15 factors take out much more of each stock's variance. The paper's own conclusion expects the rule to work best with "many stocks" and few factors. An S&P 100 test should therefore keep fewer factors, chosen before the run, or use the 55% share of variance.

**The costs.** From 2013 S&P 100 stocks pay the SEC's quoted spread of about 2.5 bp (#2302), about 1.25 bp a fill. That is less than the paper's 5 bp. Before 2013 the range estimate charges more. The harness also charges a borrow fee on the short half, which the paper leaves out. The harness fills at the next bar, not at the signal's close, so a test here removes the bounce that the paper's fills keep.

**Sector ETFs and trading time.** The best result after 2002 is the ETF rule in trading time, 1.51 for 2003–2007. It needs only each stock, its sector ETF and the stock's volume. The registry has SPY but none of the Select Sector SPDRs. #3006 registers them and tests that variant once #2998's operator exists.

**The number of factors and the market's state.** The paper finds that fewer factors explain half the variance when the VIX is high. `papers/graph-pcmci-discovery-counts/` finds the same effect in 2008, when the members' volatilities rose together and the graph's tests rejected too often. A factor count fixed in advance therefore removes less of the market in a crisis. A share of variance adapts to it.
