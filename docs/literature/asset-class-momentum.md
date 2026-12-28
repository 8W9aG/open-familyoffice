# Asset Class Momentum: Kessler and Scherer, Faber, and Quantpedia's Rotational System

**Citation.** This page covers one trading rule and three sources.

- **The strategy page.** Quantpedia, "Momentum Asset Allocation Strategy", [quantpedia.com](https://quantpedia.com/strategies/asset-class-momentum-rotational-system), with no date. It names Faber's paper as its source, and lists Kessler and Scherer under other papers.
- **Kessler and Scherer.** Stephan Kessler (University of St. Gallen) and Bernd Scherer (FTC Capital, Vienna). "Momentum and macroeconomic state variables". *Financial Markets and Portfolio Management* 27(4), 2013, pp. 335–363. [doi.org/10.1007/s11408-013-0215-8](https://doi.org/10.1007/s11408-013-0215-8). Quantpedia links an earlier paper by the two authors, "Macro Momentum and the Economy". The two abstracts share most of their argument, so this page treats the second as the working paper of the first. No source read here says so.
- **Faber.** Mebane T. Faber (Cambria Investment Management). "Relative Strength Strategies for Investing". "First Draft", April 2010, SSRN 1585517. The author's copy is at [mebfaber.com](https://mebfaber.com/wp-content/uploads/2016/05/SSRN-id1585517.pdf). It has no venue. Faber manages money at the firm that published it.

The issue names the first author as Martin Kessler, and gives the year 2011. The journal's record says Stephan Kessler and 2013. A fourth source gives results after the sample: Jiang Du's robustness test on Quantpedia's blog, [20 February 2024](https://quantpedia.com/robustness-testing-of-country-and-asset-etf-momentum-strategies/).

**Status.** **Planned.** #4707 would test the rule on five asset classes, ranked by return and by return over volatility.

**Read.** Read on 2026-12-28.

- **Kessler and Scherer:** only the two abstracts. The journal's text is closed, and the link to the working paper no longer answers. So this page can't give their sample, their state variables, their costs or any of their numbers.
- **Faber:** all 22 pages of text from the PDF. The exhibits are images, and I read exhibits 8, 10.1 to 10.6 and 12 from them. The US sector tests belong to #4692.
- **Quantpedia:** a subagent read the strategy page, and I checked its rule, its numbers and the abstract against the page's text. The free page shows no result from its own backtest.
- **Du:** a subagent read the post. I read two of its tables from their images, those for the more liquid asset funds.

## Summary

**Claim.** Asset classes that did best over the last months keep the lead for the next month. Faber claims this for five asset classes from 1973. Kessler and Scherer link the effect to the state of the economy.

**Kessler and Scherer, from the abstracts.** They rank currencies, bonds, real estate, commodities and equities against each other. The published abstract says that this momentum "is driven by macroeconomic state variables". The strategy "performs particularly well in times of economic distress". They read the return as "a payoff for rational investors hedging against predictable changes in the investment opportunity set".

The working paper's abstract made one more claim. It said that the outperformance "survives both transaction costs as well as various stability tests". The published abstract does not repeat it.

**Faber's method.**

- **Universe:** the S&P 500, MSCI EAFE, US 10-year government bonds, the GSCI and NAREIT, as total return indices, 1973 to 2009.
- **Signal:** the total return over 1, 3, 6, 9 or 12 months, or the average of the five.
- **Rule:** each month end, hold the top one, two, three or four in equal shares. The trade is at the close that gives the signal.
- **Filter, in one variant:** hold a class only above its 10-month moving average, else Treasury bills.
- **Benchmark:** the five classes in equal shares, rebalanced monthly.
- **Costs:** "Taxes, commissions, and slippage are excluded".

**Findings, as the sources report them.** Faber's Sharpe ratios use a fixed 5.9% rate.

| Setting | Return a year | Volatility | Sharpe | Max drawdown |
| --- | --- | --- | --- | --- |
| Faber, equal weights | 10.02% | 10.15% | 0.41 | −46.02% |
| Faber, 12 months, top 1 | 15.41% | 18.89% | 0.50 | −48.74% |
| Faber, 12 months, top 3 | 13.32% | 11.05% | 0.67 | −43.56% |
| Faber, average of five periods, top 1 | 16.30% | 18.58% | 0.56 | −30.87% |
| Faber, average of five periods, top 2 | 16.47% | 12.62% | 0.84 | −33.38% |
| Faber, average of five periods, top 3 | 14.49% | 11.00% | 0.78 | −39.84% |
| The same, top 3, with the 10-month filter | 15.00% | 9.60% | 0.95 | −12.95% |

By decade, the average-period, top-three rule beat equal weights by 5.94% a year in the 1970s and 3.04% in the 1980s. It beat them by 5.00% in the 1990s and 4.29% in the 2000s.

**Quantpedia's rule.** Hold the three of SPY, EFA, BND, VNQ and GSG with the best 12-month momentum, in equal shares, for one month. The page rates its confidence in the effect as "Strong".

**Du's test after 2007.** It ranks SPY, EEM, EFA, VNQ, AGG, GLD, DBC and IWM each month, from 31 December 2007 to 3 November 2023. The table gives the return over the eight funds in equal shares, with no fees.

| Setting | Return a year | Sharpe | Max drawdown |
| --- | --- | --- | --- |
| 12 months, top 1 | −3.8% | −0.21 | −61.7% |
| 12 months, top 2 | −1.3% | −0.09 | −50.7% |
| 12 months, top 3 | 0.5% | 0.05 | −27.9% |
| 12 months, top 5 | 1.2% | 0.21 | −17.2% |
| 3 months, top 3 | 1.8% | 0.19 | −26.2% |
| 6 months, top 3 | 1.7% | 0.18 | −24.3% |

## Where the claims go beyond the evidence

**Quantpedia's numbers are not for its rule.** Its return, volatility and Sharpe ratio come from the average of five ranking periods. Its rule uses 12 months alone, and Faber's Sharpe ratio for that rule is 0.67, not 0.78. The numbers also come from indices, not from the five funds.

**Quantpedia's drawdown does not match its source.** The page gives −47.77% for the top three and cites Exhibit 10.6. That exhibit gives −39.84%. The number appears in none of the asset-class exhibits read here.

**The economic explanation is unchecked here.** The abstracts give no coefficient, no sample and no test. A hedging premium should pay less in good times. The abstracts say that the strategy did well in distress, and that alone does not separate a risk premium from mispricing.

**No cost is charged in any of the results.** Faber says that a round trip of 1% would leave a profit, but he shows no net result. He puts the extra tax at 50 to 150 basis points a year, and says to use a tax-deferred account.

**No test statistic.** Faber tests six ranking measures and four holding counts, or 24 rules, with no interval and no correction. In his favour, all 24 beat equal weights on return, and he calls the paper a set of simple methods.

**The trade uses the close that makes the signal.** A real order can't know the close that it trades at. For a monthly rule on broad indices the error is probably small, but Faber does not measure it.

**The end of the sample helps the rule.** 2008 is the largest loss for equal weights, and the bond index gave the rule somewhere to go. The sample also starts before a long fall in bond yields.

**Du's post reports no test either.** It calls one result "significant" with no statistic. Its funds were chosen in 2023, so the list favours funds that survived.

## Use in this repo

**The closest unit already trails its benchmark.** `etf-momentum` holds the top two of SPY, QQQ, IWM, EEM and TLT by 252-day return, each month. Its record runs from 1994 to 2026, after costs and UK tax. Its Sharpe ratio is 0.38 against 0.52 for buy and hold, and its drawdown is 60% against 58%. The verdict is candidate, but it fails the StepM check and the check on excess return after costs and tax.

**After 2010 it still trails.** I split the recorded returns at the end of 2009, with monthly returns in excess of bills. This runs no new trial.

| `etf-momentum`, net | Sharpe, rule | Sharpe, buy and hold |
| --- | --- | --- |
| February 1994 to December 2009 | 0.36 | 0.46 |
| January 2010 to December 2026 | 0.46 | 0.65 |

My whole-sample figures are 0.40 and 0.54, so they differ a little from the record's. In 2022 the rule lost 26.0% and buy and hold lost 26.1%, so the rotation gave no shelter when stocks and bonds fell together.

**That unit does not test this rule.** Four of its five funds hold stocks, and it has no commodities or real estate. So the repo has no result for the five-class rule after 2010. Du's test is the nearest evidence, and it finds almost no gain for the 12-month, top-three rule before fees.

**The ranking bias is visible in Faber's own tables.** With 12-month ranks, the top class alone has a volatility of 18.89%, against 10.15% for equal weights. It earns more than the top three, but with a lower Sharpe ratio. That fits a rank on raw returns that picks the most volatile class. None of the three texts tests a rank on return over volatility, or inverse-volatility weights.

**One volatility-adjusted rank here has already failed.** `bond-etf-risk-adj-rotation` ranks four bond funds by six-month return over volatility. Its Sharpe ratio is 0.20 against 0.21 for buy and hold, and it is rejected. The volatilities of bonds, stocks and commodities differ more, so that result does not settle the question.

**Cross-asset rotation overlaps with trend.** `us-intl-dual-momentum-daily` adds an absolute filter to a rank of two stock funds. Its Sharpe ratio is 0.50 against 0.47 for IVV, but since the end of 2014 it is 0.53 against 0.84. Faber's filter gives his best drawdown, and that part is a trend rule, not a rotation. `time-series-momentum-is-it-there.md` says how to test such a rule: against the sign of each asset's long-run mean. A rotation needs the same care, because it can earn a return by holding the classes that rose on average.

**The macro link is not new to the repo's reviews.** `value-momentum-everywhere.md` also explains momentum across asset classes by a common risk, funding liquidity, and only in part. #1541 reviews macro momentum, which trades on the economic data directly.

**One follow-up trial, at low priority.** #4707 fixes two rules in advance: the top three of five classes by return, and by return over volatility. It needs a broad commodity fund, because neither GSG nor DBC is registered. The prior is weak, so the trial is a check on a well-known rule, not a likely strategy.

**What stays with other issues.** #4692 covers Faber's sector tests. #1185 covers his moving-average paper, and #1927 covers Antonacci's dual momentum.
