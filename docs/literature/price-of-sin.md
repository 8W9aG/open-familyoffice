# The Price of Sin: The Effects of Social Norms on Markets

**Citation.** Harrison Hong (Princeton University and NBER) and Marcin Kacperczyk (New York University and NBER). "The price of sin: The effects of social norms on markets". *Journal of Financial Economics* 93(1), July 2009, pp. 15–36. [doi.org/10.1016/j.jfineco.2008.09.001](https://doi.org/10.1016/j.jfineco.2008.09.001). Received March 2007, accepted September 2008, online April 2009. [Author's copy](https://w4.stern.nyu.edu/sternfin/mkacperc/public_html/sin.pdf). Kacperczyk had support from the Social Sciences and Humanities Research Council of Canada. The authors offer their list of sin stocks on their websites, and release no code. The data come from CRSP, Compustat, CDA Spectrum, IBES and Datastream, which aren't free. The issue's citation is correct.

**Status.** **Planned.** #3672 tests the premium after the paper's sample, with the French library's alcohol and tobacco portfolios. No code in the repo uses the paper.

**Read.** Read on 2026-12-20 from the published article, 22 pages, on the second author's page at NYU Stern. A language model read all of the text layer, with the appendix and Tables 1 to 6. The text layer drops minus signs, so the model also read Tables 3A, 3B, 4 and 6 as page images. The signs of Tables 3D and 5 follow the article's text. The paper has no figures. Two later papers appear below from their abstracts and one author's summary only.

## Summary

**Claim.** Some institutions avoid alcohol, tobacco and gaming stocks because of a social norm. So these "sin" stocks are cheaper than comparable stocks, and earn more.

**Method.**

- **Sin stocks.** Fama-French industry groups 4 (beer and liquor) and 5 (tobacco), and seven NAICS codes for gaming. From 1985 to 2006, a company also counts if any one of its segments has such a code. The label then applies to its whole history. The sample has 193 companies from 1926 to 2006: 36 tobacco, 62 alcohol and 95 gaming. It has 26 in 1965, 116 in 1997 and 56 in 2006.
- **Comparables.** Fama-French groups 2 (food), 3 (soda), 7 (fun) and 43 (meals and hotels).
- **Time-series test.** Each month, long an equal-weighted portfolio of sin stocks and short an equal-weighted portfolio of comparables. The first model is the CAPM. The others add size, value and momentum in turn. The regressions use 36-month windows, and the paper averages their coefficients. The main span is 1965 to 2006.
- **Cross-section test.** Monthly Fama-MacBeth regressions of each stock's excess return on a sin dummy, with controls for the comparables, size, market-to-book, past return, beta, turnover and age. Errors are Newey-West.
- **Ownership.** The share of each company held by 13F institutions at each year's end, 1980 to 2006. The errors allow for clusters by industry. The vendor gives five types of institution, and its types are reliable only to 1997.
- **Other tests.** Analyst coverage (1976 to 2006), valuation ratios, capital structure, and eight markets outside the US (1985 to 2006).

**Findings, as the source reports them.** Standard errors are in brackets.

| Setting | Number | Value |
| --- | --- | --- |
| Table 2, 1965–2006 | sin less comparables, mean and standard deviation a month | 0.25% and 2.57% |
| Table 2, 1965–2006 | sin less the risk-free rate, the same | 0.96% and 5.62% |
| Table 2, 1965–2006 | market less the risk-free rate, the same | 0.46% and 4.45% |
| Table 4A, 1965–2006 | CAPM alpha a month | 0.25% (0.14) |
| The same | four-factor alpha a month | 0.26% (0.13) |
| Table 4A, 1926–2006 | four-factor alpha a month | 0.31% (0.14) |
| Table 4B, column 1, size control only | sin dummy a month | 0.21% (0.16) |
| Table 4B, column 3, with market-to-book and past return | sin dummy a month | 0.18% (0.14) |
| Table 4B, column 6, all controls | sin dummy a month | 0.29% (0.13) |
| Table 4D, without tobacco and food | sin dummy a month | 0.21% (0.13) |
| Table 4C | log market-to-book, sin dummy | −0.154 (0.014) |
| Table 4C | log price-to-EBITDA, sin dummy | −0.204 (0.045) |
| Table 6B, eight markets outside the US, 1985–2006 | sin dummy a month, all controls | 0.21% (0.13) |
| Table 3A, column 6, 1980–2006 | share held by institutions, sin dummy | −0.045 (0.025) |
| Table 3B, 1980–1997, banks, insurers and others | the same | −0.027 (0.012) |
| Table 3B, 1980–1997, mutual funds and advisers | the same | −0.011 (0.013) |
| Table 3D, 2000–2006 | share held by institutions, sin dummy | −0.064 (0.061) |
| Table 5 | market leverage, sin dummy | 0.052 (0.024) |

The mean institutional share is 28%, so the authors read the ownership result as a holding 16% to 18% lower. They also report that tobacco trailed the market by 3% a year from 1947 to 1965, as its norm changed. The paper gives no table for that.

## Where the claims go beyond the evidence

**The main result is near the edge of significance.** The four-factor alpha is 0.26% with a standard error of 0.13%, a t-statistic of about 2. That is below the hurdle of 2.78 to 3 that [Replicating Anomalies](replicating-anomalies.md) applies to a published anomaly. The text calls the cross-section result "very statistically significant", but its t-statistic is about 2.2.

**The result needs the right controls.** The sin dummy isn't significant in the first three columns of Table 4B. It becomes significant when the dummy for the comparables enters. So the claim is that sin stocks beat food, soda, entertainment, restaurants and hotels. It isn't that they beat the market.

**Without tobacco, the evidence is weak.** The estimate falls to 0.21%, about 1.6 standard errors. The introduction still calls it "significant". The authors say themselves that tobacco and gaming may have had good luck. They add that it is "difficult to eliminate both gaming and tobacco industries and still get statistical significance".

**The equal weights favour small companies.** The paper gives no value-weighted portfolio. Gaming went from 2 companies in 1965 to 68 in 1995, so the mix changes over the sample. [Replicating Anomalies](replicating-anomalies.md) finds that equal weights drive many anomalies.

**The sin label looks ahead.** A company with a sin segment after 1985 counts as a sin stock in every earlier year. A company that left the market before 1985 could get the label only from its main code. So the label favours diversified companies that survived.

**No costs, and no test by period.** An equal-weighted long-short portfolio needs regular trades to keep its weights, and the paper charges nothing for them. It splits the ownership result by period, but not the return.

**The test outside the US isn't out of sample in time.** It covers 1985 to 2006, inside the US sample. The authors call it "strong out-of-sample support", at a 10% level.

**The ownership link is suggestive.** The total result is significant only at 10% once the comparables enter. The paper doesn't show that the stocks with the fewest institutions earn the most.

**Two factors are missing.** The models have no factor for profitability or investment, which came later. If sin companies are more profitable than their comparables or invest less, these factors could explain the alpha.

**Inconsistencies.** Section 2 gives SIC codes 2100 to 2199 to beer and 2080 to 2085 to tobacco. The French library's definitions have them the other way round. The fall in analyst coverage is 21% in the introduction and 23% in Section 4.2.

**Credit.** The authors use comparables to separate sin from its industry, and test the same idea on prices, returns, ownership and leverage. They state the tobacco and gaming caveats themselves.

## Use in this repo

**Does it hold after the sample?** The paper can't say, and later papers disagree. I read none of them in full:

- **Han, Li and Onishchenko (2022)** say in their [abstract](https://econpapers.repec.org/RePEc:taf:eurjfi:v:28:y:2022:i:7:p:705-717) that "the price of sin stocks is alive and well" over 2009 to 2018 (#3674).
- **Blitz and Fabozzi (2017)** say in their [abstract](https://climateinstitute.edhec.edu/publications/sin-stocks-revisited-resolving-sin-stock-anomaly) that profitability and investment explain the return fully (#3673). One author's [summary](https://www.robeco.com/en-sg/insights/2017/09/research-reveals-why-sin-stocks-outperform) says that their data run to the end of 2016.

Both can be true: sin stocks can go on earning more, as a holding of profitable companies that invest little. [Post-publication decay](post-publication-decay.md) gives the usual expectation. It finds that published predictors earn 58% less after publication.

**The test that the repo can run (#3672).** `french-library` reads only factor files today (`open_familyoffice/data/markets/french_library.py`). The same site has a file of 49 industry portfolios, daily from 1926, with both weightings. Its `Beer` and `Smoke` columns are the paper's alcohol and tobacco groups, from CRSP. `open_familyoffice/evaluation/factors.py` already fits the five factors and momentum. So one fit tests the premium after 2006 and the challenge of Blitz and Fabozzi together. Gaming has no column: casinos fall in `Fun` and `Meals`.

**That test has little power.** The paper's spread has a volatility of 2.57% a month. From January 2007 to October 2026 there are 238 months, so the standard error is about 0.17% a month. A true premium of 0.26% would give a t-statistic of about 1.6. A null result wouldn't show that the premium is gone. The result to report is the interval.

**A basket of registered stocks is too small.** A search of the registry's names finds two sin companies: Altria (`MO`) and Philip Morris International (`PM`, also `SPINCO-1413329`). The search finds no brewer, distiller or casino. Both were one company until March 2008. `index-history` has both in the S&P 100 since December 2008. Two tobacco stocks can't separate a sin premium from the luck of one industry.

**So the idea in the PMI report should change.** The report on `SPINCO-1413329` (PR #3669, section 8) proposes the S&P 100's tobacco and alcohol members against the rest of the basket. That has three faults:

- It holds two companies.
- It compares with the whole basket, where the paper finds its result only against similar industries.
- It equal-weights names chosen today.

The better first test is #3672. A stock-level test needs a point-in-time list of sin companies, delisted ones included.

**The ownership channel can be tested in part.** `sec-13f` gives the shares that all 13F managers hold in a security, and `sec-xbrl` gives the shares outstanding. Their ratio is the paper's ownership variable. Three limits apply:

- The data start in 2013 Q2, so they can't repeat the paper's sample.
- The paper's sharper result is by type of institution. `sec-13f-filers` names each filer by its CIK, but not its type. Someone would have to label the pension funds, banks and insurers.
- The test compares sin stocks with many others, and the registry has two sin stocks.

I opened no issue for it. It is worth doing only if #3672 finds a premium to explain.

**Qualitative forms (#751).** The paper needs none of them: an industry code is a rule. One part is a judgement, which is what counts as sin. The authors test weapons as a fourth group and say that the results are similar. A norm can also change, as it did for tobacco, so a list made today looks ahead.

**Every choice is a trial.** The groups, the comparables, the weighting, the factor model and the start date all count in the ledger (#7). The plan in #3672 sets them before the run.
