# Buffett's Alpha

**Citation.** Andrea Frazzini, David Kabiller and Lasse Heje Pedersen (AQR Capital Management, and Pedersen also Copenhagen Business School). "Buffett's alpha". *Financial Analysts Journal* 74(4), fourth quarter 2018, pp. 35–55. [doi.org/10.2469/faj.v74.n4.3](https://doi.org/10.2469/faj.v74.n4.3). Submitted 24 April 2018, accepted 15 June 2018. OpenAlex lists it as open access under CC BY. An earlier version is NBER Working Paper [w19681](https://www.nber.org/papers/w19681) (November 2013), with data to 2011. The authors are principals at AQR, "which may or may not apply similar investment techniques". The BAB and QMJ factors that explain the record are their own. The issue's citation is correct.

**Status.** **Planned.** #425 builds strategies from these reviews, and the paper says Buffett's record is a value, quality and low-beta screen with leverage. `quality-minus-junk.md` and `betting-against-beta.md` review those factors. #588 and #589 would test them. No code in the repo uses the paper yet.

**Read.** Read on 2026-11-29 from the "Ahead of Print" PDF of 10 September 2018, 21 pages, which the maintainer supplied on the issue. It "has not been through the final proofreading process", so page numbers and small details may differ from the version of record. I read all of it with `pdftotext`, with Tables 1 to 5, Table C1 and Appendices A to C. I saw Figures 1 to 3 only as extracted text, not as images. The copy is not in the repo.

## Summary

**Claim.** Berkshire Hathaway's record is the best of any US stock or fund with 40 years of history. Its alpha becomes insignificant once low-beta (BAB) and quality (QMJ) factors are controlled for. So Buffett's returns come from buying cheap, safe, high-quality stocks, and from leverage of about 1.7 to 1 at a low cost.

**Method.**

- **Data.** Berkshire's monthly returns from CRSP, October 1976 to March 2017. Balance sheets from Compustat, with cash corrected from 10-K filings and annual reports. Public holdings from 13F filings, 1980 to 2017. Insurance float and its cost, hand-collected from the annual reports. Mutual funds from the CRSP database.
- **Leverage.** Total assets at market value, less cash, over the market value of equity.
- **Public and private parts.** The 13F holdings make a mimicking portfolio, refreshed each quarter. The private companies' value is the residual: total assets less public stocks less cash. The authors use the private return from 1984 only, because earlier estimates are noisy.
- **Factor regressions.** Monthly excess returns on the market, size (SMB), value (HML), momentum (UMD), betting against beta (BAB) and quality minus junk (QMJ).
- **A systematic Buffett-style portfolio.** The factor loadings fitted on Berkshire's own returns, scaled to Berkshire's idiosyncratic volatility, plus its market beta. A long-only version holds the top 50 stocks by those tilts, equal-weighted. Appendix C refits the loadings each month on past data only, with at least 60 months.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Berkshire, 1976–2017 | average excess return, volatility | 18.6% and 23.5%, against 7.5% and 15.3% for the market |
| The same | Sharpe ratio, information ratio, beta | 0.79, 0.64, 0.69 |
| Table 1, 1,111 US stocks with 40 years of history | Berkshire's rank by Sharpe ratio | 1st |
| Table 1, all 4,585 equity funds | Berkshire's percentile by Sharpe ratio | 97.0% |
| 30 June 1998 to 29 February 2000 | Berkshire against the market | −44% against +32% |
| Balance sheet, average | leverage | 1.7 to 1 |
| Table 3, insurance float, full sample | average cost, spread to T-bills | 1.72%, −2.97 percentage points |
| Table 2, the 13F public stocks, 1980–2017 | Sharpe ratio | 0.74 |
| Table 2, the private companies, 1984–2017 | Sharpe ratio | 0.45 |
| Table 4, Berkshire stock, market only | annual alpha | 13.4% (*t* = 4.01) |
| Table 4, Berkshire stock, all six factors | annual alpha | 5.4% (*t* = 1.55), BAB 0.33, QMJ 0.47 |
| Table 4, 13F public stocks, all six factors | annual alpha | 0.3% (*t* = 0.16) |
| Table 2, systematic portfolio for Berkshire, in sample | Sharpe ratio, leverage | 1.21 at leverage 5.09 |
| Table 2, long-only top 50 for Berkshire, in sample | excess return, Sharpe ratio | 8.4% and 0.61 |
| Table 5, systematic portfolio against 13F public stocks | correlation | 0.73 |
| Table C1, out of sample, for Berkshire, 1981–2017 | Sharpe ratio, leverage | 1.35 at leverage 6.93 |
| Table C1, out of sample, long-only top 50, 1981–2017 | excess return, Sharpe ratio | 9.6% and 0.72 |

## Where the claims go beyond the evidence

**"Insignificant" is not "explained" for Berkshire itself.** With all six factors, Berkshire's alpha falls from 13.4% to 5.4% a year, with *t* = 1.55. The authors say the point estimate "drops only by about half". The six factors explain 29% of the variance of Berkshire's returns (*R*² 0.29). The clean result is for the 13F public stocks, where the alpha is 0.3%.

**The copy fits on the record it copies.** The main systematic portfolio takes its loadings from Berkshire's whole history. The authors say it benefits "from hindsight". Appendix C refits on past data only, but the factors themselves date from 2014 and 2018. A test that knows which factors to use is still a test with hindsight.

**The systematic portfolio needs leverage that no one could get.** It reaches Berkshire's risk at leverage 5.09 in sample and 6.93 out of sample. The tables have no transaction costs or financing costs. Berkshire's own leverage was 1.7, mostly through insurance float that cost less than T-bills. The long-only version, which needs no leverage, beat the market by about one percentage point a year in sample.

**The factors are the authors' own.** BAB and QMJ are AQR's factors, and the authors work at AQR, which they disclose. That does not make the result wrong. It does mean the test of Buffett is also a showcase for the factors.

**One record, chosen because it succeeded.** Table 1 ranks Berkshire first among stocks alive for 40 years. The paper studies Berkshire because it is famous. The authors note that choosing investors by their results "ex post is subject to biases" (`fooled-by-randomness.md`).

**The private part is a residual.** Its returns come from Berkshire's market value less the public stocks and cash. Any mispricing of Berkshire, or "the value of Buffett himself", lands in it. The authors drop the first years for returns above 100% a month.

**Small inconsistencies.** The body puts float at 35% of liabilities and the conclusion at 36%. The 2013 working paper gave leverage of 1.6 and a Sharpe ratio of 0.76 on data to 2011.

## Use in this repo

**It turns the letters into a factor test.** `buffett-letters.md` read the 2013 working paper for its numbers. This page reads the published version. The letters' rules (understandable businesses, lasting economics, a fair price) map to QMJ and value. The paper adds two parts that the letters say less about: low beta and leverage.

**A Buffett-style strategy for #425 is a value, quality and low-beta screen.** The long-only top-50 version is the form the repo can run: no shorting and no leverage. Its in-sample Sharpe ratio was 0.61, against 0.49 for the market. That is before costs and tax, which the repo must charge (#87). The leveraged versions need financing that the repo can't assume.

**The data.** QMJ needs profitability, growth, safety and payout from filings. `quality-minus-junk.md` finds `sec-xbrl` has five of its items, and #589 adds the rest. BAB needs betas from prices only. #588 asks whether BAB survives financing costs and a large-cap universe, which is the question here too. 13F holdings would let the repo rebuild the public portfolio, and #566 would add them.

**Survivorship applies twice.** Yahoo Finance has no delisted stocks, so a value screen on it sees only survivors, and cheap junk stocks fail more often. The paper used CRSP, which has the delistings. And Berkshire is itself a survivor, so its record can't justify the screen. The screen must earn its place on many stocks and periods.

**Has it lasted?** The paper's subperiods show Berkshire's excess return falling: 41.2% a year in 1976–1980, 3.2% in 2001–2005 and 6.1% in 2006–2010. The authors point to size and capacity. `post-publication-decay.md` gives another reason a factor shrinks once published. A test from 2018 onward on these factors is out of sample for the paper.

**Every choice is a trial.** The factors, the window for the loadings and the number of stocks held (50 here) are trials in the ledger (#7). So are equal or value weights, the rebalancing interval and any leverage.
