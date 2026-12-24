# Do Supplier and Customer Industries Still Predict Returns After 2010?

Stocks in related supplier and customer industries predict each other's returns, according to a study that the Journal of Finance printed in August 2010. The authors read this as slow news between separate parts of the market. We test whether the effect lasted. We link the 49 industry portfolios of the French library with eight benchmark input-output tables, and use each table only from the date of the file that we hold. Each month we buy the fifth of industries whose suppliers and customers did best in the last month, and sell the fifth whose did worst. On nearly the same months as the authors' early draft, July 1963 to December 2002, the spread is 4.6% a year before costs, with a 95% interval from 2.0% to 7.3%. From August 2010 to October 2026 it is 1.5%, from −3.0% to +6.3%. It beats 83% of the spreads that randomly relabelled links give, and a cost of 4 basis points for each unit traded removes it. It therefore fails all three parts of a rule that we posted before we read a return, and we do not recommend a strategy. The data do not show that publication caused the fall. Two thirds of the gain came before December 1991, in years when our links look ahead, and the later spans are too noisy to tell a small effect from none.

**Status:** Published 2026-12-24. Changes since are in the addenda at the end.

## Introduction

A steel maker sells to car makers. If car makers have a good month, the news matters for the steel maker too. An efficient market moves both prices at once. If investors specialise in one industry, they can miss the link, and the steel maker's price then follows a month later. A trader who watches the links could buy before it does.

Menzly and Ozbas (2010) report such a delay across US industries. Their sources that we could read leave two questions open. They do not cover the years after publication, when other investors could trade on the finding. They also charge no cost, although the strategy sorts again each month.

This paper makes three contributions:

- It tests the effect out of sample, over 195 months after the article was printed, with links dated by the files that hold them.
- It compares the true links with 2,000 random relabellings, which separates the supply chain from the shape of its weights. The authors' draft reports a check of this kind, on randomly formed portfolios, without its numbers.
- It gives the cost at which the spread earns nothing, and the funds that could stand in for the portfolios.

The question belongs to [which series help to predict which](../../docs/research-questions.md#8-which-series-help-to-predict-which).

## Related work

Menzly and Ozbas (2010) sort industries by last month's return of their suppliers, of their customers, or of both. Their Internet Appendix reports 7.8% a year for both together, with value weights and without small stocks. Their draft of 2006 reports 6.8% for suppliers and 5.6% for customers from 1963 to 2002, at equal weights over 65 industries. Cohen and Frazzini (2008) find the same delay between single companies, from customers to the suppliers that name them in their filings.

Two results suggest that less should remain. McLean and Pontiff (2016) find that predictors of stock returns earn 58% less after publication, and already 26% less in the years between the study's sample and its publication. Menzly and Ozbas (2010) themselves find a weaker effect where more analysts follow a stock. The project's own [study of earnings news](../event-spillovers-sp100/README.md) found no drift in the linked companies of the S&P 100. That study uses single companies and days, whereas this one uses whole industries and months.

An industry's own past return is a rival explanation. Moskowitz and Grinblatt (1999) report that industries with high past returns go on to earn more. Related industries move together, so a sort on the suppliers' return is partly a sort on the industry's own. We therefore control for it, as the authors' draft does. Hou (2007) reports that big companies lead small ones mainly within an industry. The French portfolios weight by value, so they would show little of that delay.

Costs are the other reason for doubt. Novy-Marx and Velikov (2016) find that trading costs remove most of the excess return of anomalies that turn over more than about half of their portfolio in a month. A sort on last month's return turns over more than that.

## Method

**The industries.** We use the daily value-weighted returns of the 49 industry portfolios of the Kenneth R. French Data Library, and compound them into months. The file is the version of the October 2026 stock database. The library rebuilds its history, so the returns are not those that a trader saw at the time.

**The links.** The Use tables of the Bureau of Economic Analysis (BEA) give what each industry buys of each commodity. We take the most detailed table, before redefinitions, for the benchmark years 1982, 1987, 1992, 1997, 2002, 2007, 2012 and 2017. Each has between 377 and 525 industries that we can place. The BEA's own lists give an industry's SIC codes. From 1997 they give NAICS codes, which the concordances of the Census Bureau take back to SIC. An industry goes to the portfolio that holds most of its codes. For 41 industries this count goes wrong, because the lists include small shared pieces, and there we use the code that the industry's title names. We hold no list of codes for the table of 1982. Its industries take the codes that the lists of 1987 and 1992 give to the same numbers, and we placed 48 others by hand from their titles. We [posted the map](https://github.com/8W9aG/open-familyoffice/issues/3887#issuecomment-8030778429) before we read a return.

**When a link is known.** A table counts from the first month-end on or after the date of the file that we hold. This is 5 to 9 years after the table's own year (Table 1). The BEA revises some files after their first release, so this rule is stricter than the first release.

**Table 1.** The month-end from which each table counts.

| Table | First released | Counts from the end of |
|---|---|---|
| 1982 | July 1991 | November 1991 |
| 1987 | April 1994 | June 1994 |
| 1992 | November 1997 | November 1997 |
| 1997 | December 2002 | February 2003 |
| 2002 | September 2007 | April 2008 |
| 2007 | December 2013 | November 2014 |
| 2012 | November 2018 | September 2021 |
| 2017 | September 2023 | September 2024 |

The first releases come from the BEA's own pages: the [2002 account](https://apps.bea.gov/scb/pdf/2007/10%20October/1007_benchmark_io.pdf), the [2007 account](https://www.bea.gov/news/2013/2007-benchmark-input-output-account), the [update of 2018](https://www.bea.gov/news/blog/2018-11-30/comprehensive-update-industry-accounts-now-available) and the [update of 2023](https://www.bea.gov/node/20871). For 1982 to 1997 they are the months in which the Survey of Current Business printed the accounts.

**The signals.** Let $F_{ji}$ be the flow from portfolio $j$ to portfolio $i$ in the table that counts, and $r_{j,t}$ the return of $j$ in month $t$. The supplier and customer signals of $i$ are

$$
s_{i,t} = \frac{\sum_{j \ne i} F_{ji} \, r_{j,t}}{\sum_{j \ne i} F_{ji}}, \qquad
c_{i,t} = \frac{\sum_{j \ne i} F_{ij} \, r_{j,t}}{\sum_{j \ne i} F_{ij}},
$$

and the composite signal is their mean. This is the construction of the draft. Flows within a portfolio are left out. They are 23% to 27% of all flows between industries. Gold has no links, because the BEA joins gold to other ores. Software has none before the table of 1997, and tobacco has no customer industry in most tables. An industry is ranked only when it has the signal and a return. The draft leaves out wholesale and retail trade. Our main version keeps them, and Table 4 shows the result without them.

**The strategy.** At each month-end we rank the industries by a signal, buy the top fifth, sell the bottom fifth at equal weights, and hold for one month. The spread is the return on one unit bought and one unit sold.

**The spans.** The replication covers July 1963 to December 2002. The draft starts five months earlier, in February 1963. The replication applies the 1982 table before November 1991, so it looks ahead. The draft did the same with the table of 1987. The span before publication runs from December 1991 to July 2010, and the span after it from August 2010 to October 2026. Both use only tables that count. The span before publication is not all new: 133 of its 224 months lie in the draft's sample, and the draft was in circulation from February 2004.

**The tests.** Intervals are 95% percentile intervals of a circular block bootstrap (Politis & Romano, 1992), with blocks of 6 months and 10,000 draws. The t-statistics allow for autocorrelation up to 6 months (Newey & West, 1987). A step-down method adjusts the p-values of the three sorts in each span (Holm, 1979). The detectable effect is 2.8 standard errors, the size that a test at the 5% level finds 80% of the time.

**The rule.** We [posted it](https://github.com/8W9aG/open-familyoffice/issues/3887#issuecomment-8030689053) before we read a return. A tradable version is worth a strategy only if three things hold for the composite after publication. Its interval lies above zero. It beats 95% of the relabelled links. Its break-even cost is above 10 basis points for each unit traded.

**Costs.** The spreads are before costs. The units traded count every purchase and sale on both sides, after the weights have drifted. The break-even cost is the mean monthly spread divided by the mean units traded in a month.

## Does the effect appear in the original years?

The replication finds the effect, although it is smaller than in the sources. The composite earns 4.6% a year from 1963 to 2002, with t = 3.5, and all three sorts stay significant after Holm's correction (Table 2). The draft reports 6.8% for suppliers and 5.6% for customers, against our 2.4% and 4.6%.

![Three lines that add up the monthly spreads from 1963 to 2026. All three rise until December 1991. The customer line rises until 2010 and slowly after it. The composite line rises more slowly after 1991. The supplier line peaks in 2001 and then falls.](media/gain.svg)

**Figure 1.** The sum of the monthly spreads of the three sorts since July 1963, in percent, before costs. The two vertical lines mark the month from which the first table counts and the month in which the article was printed. The animation adds four years at a time.

Our industries are a likely reason for the gap. The 49 portfolios are broader than the authors' 65 industries, so they hide links inside a portfolio. The French library also uses its own rules for which stocks count. The direction and the significance agree with the draft for customers, which suggests that the method can find the effect where it exists. For suppliers the agreement is weaker. The draft's supplier sort earns more than its customer sort, and ours earns less. The alpha of our supplier sort over the market, size, value and momentum factors is only 0.9% a year, with t = 0.7. The draft reports 0.48% a month, which is about 6% a year.

## Did the effect last after publication?

After publication no sort earns a spread that we can tell from zero (Figure 2). The composite earns 1.5% a year, with an interval from −3.0% to +6.3% and t = 0.7. The supplier sort loses 1.4%, and the customer sort gains 0.9%.

![Three panels of three intervals. In the replication from 1963 to 2002, all three lie above zero. From December 1991 to July 2010 only the customer interval does. From August 2010 none does.](media/spreads.svg)

**Figure 2.** The yearly spread of each sort in the three spans, in percent, before costs, with its 95% interval.

**Table 2.** The spread of each sort. Returns are in percent a year before costs. The alpha is over the market, size, value and momentum factors. The own sort ranks industries by their own past month, and is there for context.

| Span | Sort | Mean | 95% interval | t | Holm p | Alpha | Detectable | Break-even, bp |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1963–2002, looks ahead | Supplier | 2.4 | 0.1 to 4.7 | 2.1 | 0.035 | 0.9 | 3.2 | 7 |
| 1963–2002, looks ahead | Customer | 4.6 | 1.9 to 7.4 | 3.2 | 0.003 | 4.3 | 4.0 | 14 |
| 1963–2002, looks ahead | Composite | 4.6 | 2.0 to 7.3 | 3.5 | 0.001 | 3.1 | 3.7 | 13 |
| 1963–2002, looks ahead | Own | 9.4 | 5.7 to 13.2 | 5.0 | – | 7.2 | 5.3 | 26 |
| Dec 1991–Jul 2010 | Supplier | 0.2 | −3.6 to 4.0 | 0.1 | 0.92 | −0.5 | 5.3 | 1 |
| Dec 1991–Jul 2010 | Customer | 5.8 | 0.7 to 11.0 | 2.1 | 0.096 | 6.5 | 7.6 | 16 |
| Dec 1991–Jul 2010 | Composite | 2.6 | −2.1 to 7.1 | 1.1 | 0.55 | 1.5 | 6.6 | 7 |
| Dec 1991–Jul 2010 | Own | 4.0 | −2.4 to 10.6 | 1.2 | – | 4.3 | 9.2 | 11 |
| Aug 2010–Oct 2026 | Supplier | −1.4 | −5.3 to 2.7 | −0.7 | 1.00 | −0.6 | 5.6 | −4 |
| Aug 2010–Oct 2026 | Customer | 0.9 | −3.6 to 5.5 | 0.4 | 1.00 | 0.8 | 6.2 | 3 |
| Aug 2010–Oct 2026 | Composite | 1.5 | −3.0 to 6.3 | 0.7 | 1.00 | 2.1 | 6.4 | 4 |
| Aug 2010–Oct 2026 | Own | 3.8 | −2.7 to 10.5 | 1.1 | – | 4.7 | 9.3 | 10 |

This is an absence of evidence, and only partly evidence of absence. With 195 months, the test would find an effect of 6.4% a year in 80% of cases. The interval excludes the 7.8% of the authors' appendix. It does not exclude the 4.6% of our own replication.

Nor can we date the fall to the publication. The composite earns 1.1 percentage points less after publication than in the span before it, with an interval from −7.6 to +5.4. Most of the gain is much older. From July 1963 to November 1991 the composite earns 5.4% a year, with an interval from 2.5% to 8.4%. That span holds 68% of the whole gain (Figure 1). We added it after we had read the results, so it describes the data and tests nothing. It also lies wholly in the years in which the links look ahead. The sort on an industry's own past month falls in the same way, from 12.6% a year to 4.0% and 3.8%. The loss may therefore not be special to links between industries, although the two sorts overlap.

## Do the true links matter?

A sort on related returns could earn a spread for reasons other than the supply chain. A few industries, such as wholesale trade and business services, dominate the weights of many others. We therefore give each industry the links of another, by one random order in all months, and repeat the test 2,000 times. This keeps the shape of the weights and breaks the links.

![Two histograms of the spreads that random relabellings give, both centred just below zero. The line of the true links lies in the right tail before publication and nearer to the middle after it.](media/null.svg)

**Figure 3.** The composite spread of 2,000 random relabellings of the links, in percent a year, and the spread with the true links.

The true links beat 93% of the random ones before publication, and 83% after it (Figure 3). Neither reaches the 95% of the rule. The random links lose 0.3% to 0.4% a year on average, so the test itself does not favour a gain.

In the replication, the own past return does not explain the effect. Table 3 regresses each month's returns on last month's signals across the industries. The composite keeps its slope beside the own return, with t = 3.4. After publication its slope is about half as large, with t = 1.1.

**Table 3.** The mean slope of monthly regressions across industries, in percent a year for one standard deviation of the signal, with its t-statistic. The two signals enter together.

| Span | Composite | t | Own past return | t |
|---|---:|---:|---:|---:|
| 1963–2002, looks ahead | 1.4 | 3.4 | 3.1 | 5.2 |
| Dec 1991–Jul 2010 | 1.0 | 1.5 | 1.4 | 1.3 |
| Aug 2010–Oct 2026 | 0.8 | 1.1 | 0.7 | 0.7 |

## Does the result depend on our choices?

Five checks change one choice each (Table 4). None of them gives an interval above zero in either of the later spans. Weights by size turn the spread after publication negative. A delay of one trading day before the entry leaves 0.4% a year. Part of the spread in the last month may thus come from prices that lag by a day, or from an entry at a closing price that a trader could not get.

**Table 4.** The composite spread under each check, in percent a year before costs, with its 95% interval.

| Check | 1963–2002 | Dec 1991–Jul 2010 | Aug 2010–Oct 2026 |
|---|---:|---:|---:|
| Main version | 4.6 (2.0 to 7.3) | 2.6 (−2.1 to 7.1) | 1.5 (−3.0 to 6.3) |
| Weights by size | 3.9 (0.1 to 7.7) | 1.5 (−5.7 to 8.5) | −1.2 (−7.2 to 4.7) |
| No wholesale or retail | 5.0 (2.2 to 7.7) | 2.7 (−2.3 to 7.5) | 1.5 (−3.1 to 6.4) |
| One trading day skipped | 4.0 (1.4 to 6.6) | 1.4 (−3.0 to 5.6) | 0.4 (−3.9 to 4.8) |
| Tables from their first release | 4.6 (2.0 to 7.3) | 2.8 (−1.8 to 7.3) | 2.0 (−2.7 to 7.0) |
| Own past return removed | 4.2 (1.7 to 6.9) | 3.2 (−1.2 to 7.6) | 1.4 (−2.5 to 5.6) |

## Could anyone trade it?

The strategy replaces most of its positions each month. It trades 37 units a year after publication, of a possible 48 for a full replacement of both sides. That is about 77% a month, above the half at which Novy-Marx and Velikov (2016) find that costs remove most of the gain. The composite spread therefore pays for a cost of at most 4.1 basis points for each unit traded. Even the replication, which looks ahead, breaks even at 13. Those figures leave out the fee to borrow the funds that are sold.

The French portfolios themselves cannot be bought. For 22 of the 49 we found a US-listed fund that follows the same industry, and its monthly return since August 2010 correlates with the portfolio's at 0.69 to 0.99 (Table 5). Eleven of them reach 0.89. For the other 27, such as textiles, boxes, printing or restaurants, we did not name a fund. One of the 22, the gold fund, would never be used, because gold has no links. A tradable version would thus rank 21 industries instead of 47, and would hold four funds on each side instead of nine.

**Table 5.** The funds that could stand in for a portfolio, and the correlation of their monthly returns from August 2010, or from June 2011 for CARZ, to October 2026.

| Portfolio | Fund | Correlation | Portfolio | Fund | Correlation |
|---|---|---:|---|---|---:|
| Oil | XLE | 0.99 | Chips | SMH | 0.87 |
| Medical equipment | IHI | 0.98 | Insurance | KIE | 0.87 |
| Transport | IYT | 0.98 | Steel | SLX | 0.86 |
| Trading and finance | IAI | 0.97 | Mines | XME | 0.84 |
| Chemicals | XLB | 0.96 | Food | PBJ | 0.83 |
| Utilities | XLU | 0.96 | Health services | IHF | 0.82 |
| Aircraft | ITA | 0.95 | Telecoms | IYZ | 0.76 |
| Banks | KBE | 0.93 | Drugs | XPH | 0.75 |
| Construction | ITB | 0.93 | Retail | XRT | 0.72 |
| Gold | GDX | 0.92 | Cars | CARZ | 0.71 |
| Software | IGV | 0.89 | Entertainment | PEJ | 0.69 |

## Discussion

The rule gives a clear answer for a trader. After publication the composite's interval includes zero, it beats 83% of the relabelled links instead of 95%, and it breaks even at 4 basis points instead of 10. It fails each part, so we open no strategy.

The answer for the theory is less clear. The estimate after publication is about a third of the replication's. That is close to the fall that McLean and Pontiff (2016) report on average, but our interval is too wide to test it. Most of the fall in Figure 1 comes at December 1991, long before publication. Faster news and cheaper trading could have removed much of the delay by then. But our links also stop looking ahead in that same month, so we cannot separate the two. The weights speak against a large bias, because they hardly move. Between two tables next to each other, the supplier weights correlate at 0.91 or more and the customer weights at 0.88 or more.

The customer sort is the strongest of the three before publication, at 5.8% a year. This agrees with Cohen and Frazzini (2008), whose link also runs from customers to suppliers. It does not survive Holm's correction in that span, and it earns 0.9% after it. We therefore do not single it out.

The result bears on the project's plan to test the supplier link on 1,000 companies ([#3884](https://github.com/8W9aG/open-familyoffice/issues/3884)). Whole industries hold mostly large and closely watched stocks by value. Our null does not exclude a delay in companies that few analysts follow, which is where the authors find the strongest effect.

## Limitations

- **The industries are broad.** About a quarter of the flows run inside a portfolio, and the test cannot see them.
- **The map is ours.** The BEA changed its industry codes in 1997. A map through two or more concordances is not exact. We named the code of 41 industries, and we placed 48 industries of the 1982 table by hand.
- **The power is low.** The later spans can find an effect of about 6% a year, not one of 2%.
- **The replication looks ahead** before November 1991, as the draft does, and its returns come from today's version of the library.
- **We did not read the article itself.** Its publisher refuses automated reads. The numbers cited here come from its open Internet Appendix and from the draft of 2006. We read only the abstract of Hou (2007).
- **Two incomplete runs came first.** They missed 12 and 16 of the 49 series, and we saw their output. We changed no rule after them, except to leave out an industry that has no return yet. That affects only the replication.
- **The funds were chosen by hand**, by the index that they follow. Another choice could give other correlations.

## Conclusion

Supplier and customer industries predicted returns in the years of the original study, but we find no reliable sign of it since. From August 2010 to October 2026 the composite spread is 1.5% a year before costs, with an interval from −3.0% to +6.3%. A cost of 4 basis points for each unit traded removes it. A tradable version is not worth a strategy.

## References

- Cohen, L., & Frazzini, A. (2008). *Economic links and predictable returns*. Journal of Finance, 63(4), 1977–2011. [doi.org/10.1111/j.1540-6261.2008.01379.x](https://doi.org/10.1111/j.1540-6261.2008.01379.x).
- Holm, S. (1979). *A simple sequentially rejective multiple test procedure*. Scandinavian Journal of Statistics, 6(2), 65–70. [jstor.org/stable/4615733](https://www.jstor.org/stable/4615733).
- Hou, K. (2007). *Industry information diffusion and the lead-lag effect in stock returns*. The Review of Financial Studies, 20(4), 1113–1138. [doi.org/10.1093/rfs/hhm003](https://doi.org/10.1093/rfs/hhm003).
- McLean, R. D., & Pontiff, J. (2016). *Does academic research destroy stock return predictability?* Journal of Finance, 71(1), 5–32. [doi.org/10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365).
- Menzly, L., & Ozbas, O. (2010). *Market segmentation and cross-predictability of returns*. Journal of Finance, 65(4), 1555–1580. [doi.org/10.1111/j.1540-6261.2010.01578.x](https://doi.org/10.1111/j.1540-6261.2010.01578.x).
- Moskowitz, T. J., & Grinblatt, M. (1999). *Do industries explain momentum?* Journal of Finance, 54(4), 1249–1290. [doi.org/10.1111/0022-1082.00146](https://doi.org/10.1111/0022-1082.00146).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Novy-Marx, R., & Velikov, M. (2016). *A taxonomy of anomalies and their trading costs*. The Review of Financial Studies, 29(1), 104–147. [doi.org/10.1093/rfs/hhv063](https://doi.org/10.1093/rfs/hhv063).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).

## Appendices

### Appendix A: Reproduce

The flows between the portfolios and the map are in the paper's folder, in `flows.jsonl` and `map.jsonl`. The BEA states that its statistics are not copyrighted. The daily returns are `ind49.*`, `ff3.*` and `mom.Mom` of the dataset `french-library`. They stay on the project's private Modal Volume, and the [French library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) gives them free of charge. The industries' sizes come from its monthly file of the 49 industries.

```bash
uv run --with openpyxl python scripts/industry_links_map.py <folder of BEA files>
uv run python scripts/industry_links_study.py --store <store> --sizes <monthly file>
uv run python scripts/industry_links_funds.py --store <store> --pull
uv run python scripts/paper_figures.py
```

The random seed is 3887. A separate plain calculation, whose script is not in the repository, uses the library's monthly returns instead of its daily ones. It gives composite spreads of 4.5%, 2.7% and 1.6% a year in the three spans, against 4.6%, 2.6% and 1.5%.

### Appendix B: Who did the work

The maintainer set the question. Claude Opus 5.6, as an agent of the project, wrote the rules and the map, ran the study, and wrote this paper and its figures.
