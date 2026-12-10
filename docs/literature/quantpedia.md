# Quantpedia: the Encyclopedia of Quantitative Trading Strategies

**Citation.** Quantpedia, "The Encyclopedia of Algorithmic and Quantitative Trading Strategies", [quantpedia.com](https://quantpedia.com/), read on 2026-12-10. ARIS Technologies s.r.o., of Bratislava, Slovak Republic, runs it ([contact page](https://quantpedia.com/contact/)). Radovan Vojtko is its CEO and Head of Research ([mission page](https://quantpedia.com/quantpedia-mission/)). It is a commercial website, with no venue and no peer review. Its own pages give no founding year. A web search gives 2011, from third-party pages that I did not read. The site shares no data. Its paid plans include code for QuantConnect.

**Status.** **Used.** The `choose-next-experiment` skill names Quantpedia as a place to look for ideas, and says that a source's own backtest isn't evidence. The Kalshi dip strategies (`registry/strategies/kalshi-*.md`) cite one of its posts. This page adds a rule for its strategy pages: build from the cited paper, and take the paper's sample end from the paper.

**Read.** Read on 2026-12-10. A `web-fetch` subagent read only the free pages, with no sign-up and no purchase. The fetch tool returns quotes of at most about 125 characters, and summarises the rest. These pages came back with short quotes: the contact page, the terms of service and the three pricing pages. So did two free strategy pages (#0014 and #0001) and two blog posts on decay. These came back mostly as a summary: the home page, the plan overview, the mission page, *How it works* and the FAQ. So did a third strategy page (#0118) and the screener. The about page returned HTTP 404. I did not see the premium pages, the out-of-sample backtests, the charts or the reports.

## Summary

**Claim.** Quantpedia turns academic papers into short strategy pages, for traders. In its FAQ, it is "primarily a database of ideas for trading strategies derived from academic research". It says that few papers pass its selection, for "implementability, backtest length period and overall soundness".

**Method.** Each strategy page has the same fields. These are the markets, the instruments, the number of instruments, the complexity and the rebalancing period. Next come the confidence in the anomaly, the transaction costs and the robustness checks. A performance block follows, with the backtest period, the return, the volatility, the maximum drawdown and the Sharpe ratio. Then come the rule, the economic rationale and the source paper. The FAQ says the numbers come from the papers: they "are extracted out of source financial research papers". For a subset, Quantpedia runs its own backtest in QuantConnect, which it calls out-of-sample. Only paid plans show the results of those backtests.

**Free and paid.** The home page says "1200+ quantified trading strategies" and "~70 free strategies". The public screener lists 82 strategies, with IDs from #0001 to #0753. The FAQ says "Free strategies are our trial." Three paid plans exist:

| Plan | What the pricing page says it gives | 3 months | 12 months | 36 months |
|---|---|---|---|---|
| Prime | "100+" strategies, mostly asset allocation, timing and seasonality | $299 | $399 | $699 |
| Premium | "900+" strategies and the source papers, 10 to 15 new strategies a month | $449 | $599 | $1,199 |
| Pro | Premium, and out-of-sample screening of about 800 strategies | $599 | $799 | $1,599 |

**The free strategies by market and horizon.** The subagent counted the 82 free strategies from the screener. The site doesn't give these counts, and it gives none for the paid catalogue.

| Market (tags overlap) | Free strategies | Rebalancing | Free strategies |
|---|---|---|---|
| Equities only | 63 | Monthly | 43 |
| Any equity tag | 70 | Daily | 16 |
| Commodities | 9 | Yearly | 11 |
| Bonds | 7 | Quarterly | 5 |
| Currencies | 6 | Weekly | 3 |
| REITs | 4 | Every 6 months | 2 |
| Crypto | 2 | Every 3 years, or intraday | 1 each |

**Findings, as the source reports them.** Three free strategy pages, with the numbers that each page gives:

| Strategy | Source paper | Period | Return a year | Volatility | Max drawdown | Sharpe | Costs |
|---|---|---|---|---|---|---|---|
| #0014 Momentum factor in stocks | Asness, Frazzini, Israel and Moskowitz, "Fact, fiction and momentum investing" | 1927–2013 | 8.3% | 16.6% | −87.41% | 0.5 | "Excluded" |
| #0118 Time-series momentum | Moskowitz, Ooi and Pedersen, "Time series momentum" | 1965–2009 | 20.7% (unverified) | 15.74% | −33.87% | 1.31 | "Excluded" |
| #0001 Asset-class trend-following | Faber, "A quantitative approach to tactical asset allocation" | 1973–2008 | 11.27% | 6.87% | −29.43% | 1.06 | "Excluded" |

For #0014, the page footnotes the return to the paper's Table 1. Its volatility note reads "volatility is calculated from UMD return and UMD Sharpe ratio". For the drawdown, its note is "not stated". The summary of #0118 says that its 20.7% is the paper's alpha, and that Quantpedia solved the volatility back from a t-statistic. On #0001, the note says that the results "exclude taxes, commissions, and slippage".

**Its own test of decay.** A blog post by Cyril Dujava, 2 June 2023, uses Quantpedia's own QuantConnect backtests ([post](https://quantpedia.com/in-sample-vs-out-of-sample-analysis-of-trading-strategies/)). It compares each Sharpe ratio before and after the paper's sample end. It had 868 strategies, 671 backtests and 417 backtests with monthly updates. Of those 417, it removed 62 whose backtest started after the paper's sample ended, and kept 355.

| Sharpe ratio | In sample | Out of sample | Change |
|---|---|---|---|
| Mean | 1.574 | 1.049 | −33.37% |
| Median | 1.180 | 0.662 | −43.90% |

Its conclusion: "it is reasonable to expect a Sharpe ratio degradation by 1/3 or by 1/2 against the in-sample period."

**Its terms.** The terms of service forbid copies of the site without consent. The site "and its content may not be copied, imitated, reproduced, republished, uploaded, posted, transmitted," and the clause goes on. It ends: "modified, mirrored or distributed in any way, in whole or in part, without the express prior written consent". They have no clause on quotations. They also say that "Hypothetical performance results have many inherent limitations".

## Where the claims go beyond the evidence

**The numbers on a strategy page are the paper's, in sample and before costs.** All three pages read give "Excluded" for costs. Each number comes from the paper's own period. So the Sharpe ratio on a page is the number most likely to be too high. The site does say where each number comes from, and that it excludes costs. It deserves credit for this.

**Some numbers are not in the paper.** The drawdown of #0014 is "not stated" in the paper, and the page gives no method for it. Quantpedia solved the volatility of #0014 and #0118 back from other statistics. The #0118 return is an alpha, not a return. One field can hold numbers of different kinds.

**The catalogue is a search, and its selection makes it larger.** Quantpedia keeps only the papers that pass its screen, from thousands that it reads. Its screen rewards a long backtest and good risk numbers. So the catalogue is a selection of the best in-sample results, from a search that no one counts.

**The decay test has no costs and no intervals.** The 2023 post gives no costs, no data source and no interval on the change. It counts its own backtests, which only paid users can see. It doesn't say how its own rules differ from the papers' rules. Its out-of-sample periods have different lengths, so a mean of Sharpe ratios mixes estimates of very different precision.

**The out-of-sample backtests are behind a paywall.** On the free pages, the QuantConnect section shows no statistics. So the free pages show no evidence after the sample.

## Use in this repo

**The rule the repo already has.** `choose-next-experiment` names Quantpedia as a source of ideas. It asks `web-fetch` only for the rule, the sample end and the publication dates. A source's own backtest isn't evidence, and only the harness's result is. This review supports that rule. A strategy page gives a summary of a paper, and its numbers are the paper's in-sample numbers before costs.

**Build from the paper, not the page.** The issue asked if the page is enough to build a strategy. It is not. #0118 says to use historical volatility, not the paper's GARCH. So the page's rule can differ from the paper's rule. A strategy that comes from a Quantpedia page cites the source paper, with the paper's sample end and date of publication. It can also cite the page's ID and URL as where the idea came from.

**What to expect after the sample.** Quantpedia's own decay test gives a Sharpe ratio one third to one half lower after the sample. That agrees with the repo's other decay reviews. `post-publication-decay.md` gives 58% less return after publication. `strategy-decay.md` and `peer-review-vs-data-mining.md` give about half. So Quantpedia's number gives no new rule. It is a fourth source for the same rule: halve a published in-sample result before it is an expectation.

**Every idea is a trial.** The catalogue is a search across more than 1200 strategies, so a pick from it is a selection. The trial ledger (#7) counts each strategy that the repo runs. It cannot count the search that made the catalogue. The deflated Sharpe ratio in the harness counts only the repo's own trials. This is the same gap as for any literature source, and #491's review says the same.

**Many free strategies are already here.** #0001, Faber's ten-month moving average, is the rule of `crypto-faber-10m` and of `commodity-etf-trend-filter`. Time-series momentum has its own review, `time-series-momentum.md`. The free list is mostly monthly US equity rules. Some need data that this repo has no free source for, such as CRSP-style stock histories with delisted stocks.

**The terms and the public site.** The public site shows only this repo's own results, with each source cited. A strategy cites the paper and the Quantpedia ID and URL. It does not copy a page's text or tables. The numbers in this review are short quotations, each with its URL.

**Follow-up.** None. The rule above is already in `choose-next-experiment`. Paid access would show the out-of-sample backtests, but those are Quantpedia's backtests, not this harness's.
