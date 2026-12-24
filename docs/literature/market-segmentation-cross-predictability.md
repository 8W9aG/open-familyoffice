# Market Segmentation and Cross-predictability of Returns

**Citation.** Lior Menzly (Nomura Asset Management) and Oguzhan Ozbas (University of Southern California). "Market Segmentation and Cross-predictability of Returns". *Journal of Finance* 65(4), 2010, pp. 1555–1580. [doi.org/10.1111/j.1540-6261.2010.01578.x](https://doi.org/10.1111/j.1540-6261.2010.01578.x). The [Internet Appendix](https://afajof.org/wp-content/uploads/files/supplements/Internet_Appendix_to_Market_.pdf) is open. An earlier version is "Cross-Industry Momentum", first drafted in February 2004. Its draft of February 2006 is [archived from Ozbas's page](https://web.archive.org/web/20070108070948/http://www-rcf.usc.edu:80/~ozbas/CrIndMom.pdf). The draft names the Marshall General Research Fund as a source of funding. Crossref shows no retraction (checked 2026-12-23).

**Status.** **Used.** [Our replication](../../papers/industry-links-after-publication/README.md) finds no reliable effect after publication (#3887). [The spillover paper](../../papers/event-spillovers-sp100/README.md) also cites the work for its result on analyst coverage.

**Read.** Read on 2026-12-23 by Claude Opus 5.6, from the text of the PDFs. We have these in the authors' own words: the published abstract, the Internet Appendix, and the 2006 draft with its tables. In the appendix, the text extraction lost many symbols of the model's proofs. We did not see the published article itself, because the publisher and SSRN refuse automated reads. The draft has no test of analyst coverage or institutional ownership. Those numbers below come from the appendix, which belongs to the article. We did not view the figures.

## Summary

**Claim.** Investors specialise, so news spreads slowly from one part of the market to another. Stocks in related supplier and customer industries therefore predict each other's returns. The effect is weaker where more informed investors are present.

**Method.**

- **Links.** The benchmark input-output surveys of the Bureau of Economic Analysis (BEA) give the flow of goods between industries. An industry's supplier return is the mean return of the industries it buys from, weighted by those flows. Its customer return is built the same way. The composite return is the average of the two.
- **Sample.** The draft uses monthly returns of US stocks on NYSE, Amex and Nasdaq from January 1963 to December 2002, in 65 industries.
- **Regressions.** Next month's return is regressed on last month's supplier and customer returns. The controls are the industry's own past return, and in the regressions on stocks also the stock's own.
- **Portfolios.** Each month, industries are sorted into five groups by last month's related return. The strategy buys the top group and sells the bottom group.
- **Informed investors.** Stocks are ranked into five groups by analyst coverage or by institutional ownership. The composite return then has its own coefficient in each group.
- **Model.** In the appendix, some investors receive a signal about one market only. Prices then absorb the signal in part, and the rest predicts the related market.

**Findings, as the sources report them.** The returns are annualised and before costs.

| Source | Setting | Result |
| --- | --- | --- |
| Appendix, Table IA.V | Supplier strategy, value-weighted, no small stocks | 6.6% a year, Sharpe ratio 0.587 |
| Appendix, Table IA.V | Customer strategy, value-weighted, no small stocks | 6.5% a year, Sharpe ratio 0.480 |
| Appendix, Table IA.V | Composite strategy, value-weighted, no small stocks | 7.8% a year, Sharpe ratio 0.592 |
| Appendix, Table IA.VI | Composite strategy, formed on 1 month, held 1, 3, 6 and 12 months | 8.7%, 4.1%, 2.0% and 2.1% a year (t = 4.26, 3.23, 2.04 and 2.89) |
| Appendix, Table IA.II, panel A | Composite coefficient, lowest to highest analyst coverage (forecasts in the last 12 months) | 0.287, 0.246, 0.167, 0.083 and −0.003 (standard errors 0.119 to 0.135) |
| Appendix, Table IA.II, panel A | Composite coefficient, lowest to highest institutional ownership | 0.329, 0.283, 0.206, 0.128 and 0.048 (standard errors 0.106 to 0.115) |
| Appendix, Table IA.III | The same without small stocks, lowest and highest coverage | 0.250 (t = 4.22) and 0.100 (t = 1.62) |
| Draft, Table IV | Supplier strategy, industries weighted equally | 6.8% a year, Sharpe ratio 0.852 |
| Draft, Table IV | Customer strategy, industries weighted equally | 5.6% a year, Sharpe ratio 0.696 |
| Draft, Table VI | Monthly alpha over market, size, value and momentum | 0.48% for suppliers (t = 4.25), 0.41% for customers (t = 3.61) |
| Draft, Table III, panel C | Return of a company's own named customers over 3 months, 1999 to 2002 | coefficient 0.0363 (t = 2.30) |

The draft also reports that randomly formed portfolios of industries do not predict returns. It gives no numbers for that test.

## Where the claims go beyond the evidence

- **No costs in the text we read.** Neither the draft nor the appendix charges a cost. The strategies sort again each month, and most of the gain comes in the first month. If both sides were replaced in full each month, 48 units of notional would trade a year. The composite's 7.8% would then vanish at about 16 basis points a trade. That bound is ours, and the sources give no turnover.
- **The links use later data.** The draft applies the 1987 survey to returns from 1963. The authors say so, and they had no choice, because the first survey they could use came out in 1982. They find correlations of 0.94 to 0.96 between the weights of different surveys, so the bias is probably small.
- **The highest coverage group is imprecise.** Its coefficient is near zero, but its standard error is 0.135. A 95% interval runs from about −0.27 to +0.26, which holds most of the other groups' values. The appendix tables show a steady fall across groups, but no test of the lowest against the highest.
- **Small stocks carry part of the decline.** Without them the coefficient falls from 0.250 to 0.100 across the coverage groups. With them it falls to about zero. The authors report that the spread is smaller.
- **Coverage is not information alone.** Companies with many analysts are also larger and trade more. The model reads the decline as informed investors at work. Liquidity could give the same pattern.
- **The test of single customers is short.** The draft links companies to their named customers for four years only. The authors call that evidence limited. The strategy's volatility there was 34% a year.
- **The final sample is unknown to us.** The draft stops in 2002, and the appendix does not give the last month of its returns. Neither can show what happened after 2010.

## Use in this repo

- **It supports the reading of the spillover paper.** [That paper](../../papers/event-spillovers-sp100/README.md) finds no drift in S&P 100 companies after a linked company's earnings news. The article's own test ranks single stocks by their coverage, so it applies to such companies directly. The paper had only the abstract, and it was unsure of this. We added a dated addendum to it. The wide interval of the highest group also means that the article does not prove a zero effect there.
- **The signals differ.** The article uses the return of a whole related industry over a month. The spillover paper uses one company's earnings surprise over five sessions. The draft finds that industry returns predict even beside the returns of named customers. So a null for single links does not settle the industry signal.
- **It bears on the wider supplier test (#3884).** [That study](../../papers/supplier-spillovers-wide/README.md) moves to 1,000 stocks a year, where coverage is lower. The article predicts a larger effect in the companies with the least coverage. The study's mean after unusual news is not larger than on the S&P 100, but both intervals are wide. It has no measure of coverage, so it does not test the prediction directly.
- **It agrees with [Cohen and Frazzini](economic-links-predictable-returns.md) on customers.** The draft finds that the returns of named customers predict a supplier's return. It also tries the reverse list, from suppliers to customers, and finds no significant prediction. The spillover paper's customer link also shows no effect.
- **We tested it on new years (#3887).** [The paper](../../papers/industry-links-after-publication/README.md) links the 49 industries of the French library with eight tables of the BEA. On nearly the draft's months the composite spread is 4.6% a year before costs. From August 2010 to October 2026 it is 1.5%, with a 95% interval from −3.0% to +6.3%. [McLean and Pontiff](post-publication-decay.md) gave a reason to expect less in these years.
- **No strategy.** The spread after publication breaks even at 4 basis points for each unit traded, and funds exist for only about half of the industries.
