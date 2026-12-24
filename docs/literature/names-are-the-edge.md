# The Names Are the Edge: A Placebo Test of Instrument Choice

**Citation.** Ethan Kramer (Arctix Capital). "The Names Are the Edge: A Placebo Test of Instrument Choice in Trading Strategies Written by Language Models". SSRN working paper, version 1.1, December 2026, 40 pages, [abstract 7801758](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7801758). Preprint, no venue given. The PDF's own metadata says 8 December 2026. The system studied belongs to the author's firm, "which has an interest in the result". The work was self-funded. Language models helped to build the system, to write the paper and to review it, and no person refereed it. The paper describes replication files with each run's raw output, but the PDF gives no link to them. The backtest engine, the strategies' code and the theses are not released.

**Status.** **Planned.** #3681 would add the paper's placebo to the harness, as a warning. #3682 fixed a gap that this review found in the survivorship check: it now warns for a list of single stocks (`open_familyoffice/evaluation/survivorship.py`).

**Read.** Read on 2026-12-19 from the maintainer's PDF, extracted with `pdftotext`. A language model read the whole text, with Appendices A to E and all the tables. Figures 1 to 4 came through as captions only. It didn't see the replication files, so it recomputed none of the paper's numbers. The PDF is not in the repo.

## Summary

**Claim.** When a language model writes a strategy, it usually also picks the stocks. In one such system, the backtests of the strategies that passed mostly measured those stocks, not the trading rules.

**Method.**

- **The system.** Three commercial models wrote 35,315 equity strategies with a list of stocks that can be traced to a model. They are Claude Haiku 4.5, DeepSeek v4 and Muse Spark 1.3. The models chose from 250 tickers. The backtests start on 12 April 2021.
- **The sample.** 193 strategies that had passed the system's gates and were waiting for a paper trade on 19 October 2026. Muse wrote 188 of them, and they come from ten theses.
- **The placebo.** Run the same code again, with each chosen stock replaced by a random one. The pool is the 468 stocks that were in the S&P 500 on the first day and have a full price history. Each strategy gets 20 baskets of its own size. Its funds stay as they are.
- **The matched arm.** Each stock is replaced by one of its eight nearest peers in the same sector. The distance uses volatility and return over the year before, and dollar volume over the last 60 days before.
- **Three statistics.** The first is whether the real Sharpe ratio is above every draw. The second is the gap to the median draw. The third is a verdict: hold if the median draw keeps 65% of the real Sharpe ratio. The author says that the 65% "is borrowed, not derived".
- **Three controls.** The same code on the lists of other passing strategies. The same code on names drawn in proportion to dollar volume. And the placebo on 120 strategies that did not pass.
- **An experiment on identity.** Five models chose among 164 stocks in three forms. These were tickers, tickers with a table of facts from the first day, and that table under codes. The measure is the chosen stocks' return, less the average of all 164.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| 180 measured strategies, own names | median Sharpe ratio, raw returns | 1.25 |
| Random index members, 20 draws | the same | 0.06 |
| Matched peers, 20 draws | the same | 0.30 |
| Names drawn in proportion to dollar volume | the same | 0.47 |
| Lists of other passing strategies | the same | 0.92 |
| The same, where the other list shares no stock | the same | 0.31 (127 runs) |
| Uniform arm, and matched arm | strategies above all 20 draws | 172 of 180 in each |
| Best of 50 random baskets | median Sharpe ratio, and strategies above it | 0.89, and 162 of 180 |
| Code that did not pass (112 measured) | median on own names, and on random names | 0.45 and 0.02 |
| Own list held with no rule, after costs | median Sharpe ratio over the bills | 1.07 |
| The rule on its own list | the same, and with interest on idle cash | 0.92 and 1.04 |
| Deflated Sharpe ratio of at least 0.95 | strategies that reach it | 0 of 180 |
| Holding the list, by tenths of its Sharpe ratio | passes per 10,000, lowest and highest tenth | 0 and 326 |
| Identity effect before the cutoff, five models | points a year | +0.6 to +2.9 |

## Where the claims go beyond the evidence

**The evidence is one system in one market.** One model wrote 188 of the 193 strategies, under ten theses. The window is 5.5 years that a few large technology stocks led. The author says that the 180 strategies amount to about five independent series. The abstract states this, but the title does not.

**The own list was selected, and the random lists were not.** A passing strategy is the best of many tries, so its Sharpe ratio falls on any new draw. The count of 172 of 180 is therefore not a test. The author says so, and adds the code that did not pass. There the gap is 0.41, against 1.18 for the code that passed. So selection accounts for much of the headline gap.

**The other passing lists share the same stocks.** The same code keeps a median Sharpe ratio of 0.92 on them. NVIDIA alone is in 84% of the screened strategies. Where a list shares no stock with the strategy's own, the median is 0.31, about the same as for matched peers. The author says that these runs can't separate a good list from a rule fitted to a few shared stocks. The comparison with the list held with no rule does that better.

**The pool uses later knowledge.** Section 3 says that the pool "contains no name chosen with knowledge of what followed". But each stock in it must have a full price history to the end of the window. Section 9 says plainly that "the pool is survivors". This helps the random baskets, so it works against the paper's result. The matched arm also uses today's sectors.

**Where the names came from stays open.** The paper set out to show that the models remembered the winners. It could not show that, and it says so. The test after the cutoff has little power, and the codes left the largest companies easy to identify.

**The gates were weak.** The system's Sharpe ratio had no bill rate in it. Its deflated Sharpe ratio needed only 0.15, over 8,000 trials where there were over 35,000. The usual corrections reject all 180 strategies. So the paper doesn't show that the placebo finds something that strict gates miss.

**Credit.** The author states nearly all of these limits. Version 1.1 also reports the stricter corrections, which weaken its own first reading.

## Use in this repo

**Most rules here don't name their stocks.** This is the count over the 813 registered strategies on 2026-12-19:

| How the strategy gets its stocks | Strategies |
| --- | --- |
| An S&P 100 basket, and the rule reads who was a member on each date | 44 |
| An S&P 100 basket, and the rule doesn't read membership (`emotion-*`, all rejected) | 15 |
| A cohort of spin-offs | 6 |
| A list of 132 past and present members, with a membership rule (`financial-comps-sp100`) | 1 |
| A list of 20 stocks picked by hand (`narrative-dcf-sp100`) | 1 |
| No single stock: funds, futures, currencies, coins, bonds, contracts or bets | 746 |

So the paper's problem applies in full to one strategy. The others choose stocks with a rule, and the harness tests that rule.

**The one hand-picked list does look like hindsight.** `narrative-dcf-sp100` names 20 large stocks, and its backtest starts in February 2020. For this review, the model held that list with no rule and compared it with 5,000 random lists of 20. The pool is the 80 non-financial S&P 100 members of 4 February 2020 with prices to December 2026. The Sharpe ratios are over the bill rate, before costs:

| Held with no rule | Own list | Random lists, median (5% to 95%) | Random lists that did as well |
| --- | --- | --- | --- |
| Bought once and kept | 0.83 | 0.57 (0.39 to 0.75) | 0.4% |
| Reset to equal weights each day | 0.85 | 0.61 (0.46 to 0.78) | 1.0% |

The list returned 21.4% a year when bought once, against 12.6% for the median random list. This ran no strategy, so it adds no trial. The pool leaves out three members that were later taken over. It matches nothing but the index and the number of stocks, so size can explain part of the gap. One of the 20 stocks, `CRM`, was not a member on that day.

**The verdict already makes the paper's strongest comparison.** The paper's clearest result is that holding the list did as well as the rule. The harness makes that comparison for every strategy: M7 in `docs/soundness.md` sets each one beside its own tickers held, after costs. StepM then tests the alpha against that benchmark. So a good list alone can't reach "paper trade". `narrative-dcf-sp100` is rejected, and its Sharpe ratio is below its own list's. A good list can still make a strategy a candidate, because that level reads the DSR and not the benchmark.

**The survivorship check missed a hand-picked list.** From #1058 until #3682, it passed any fixed set of tickers as "not applicable", and it did so for `narrative-dcf-sp100`. That is right for `SPY` and wrong for 20 stocks chosen after the backtest starts. The loader already refuses a `sector` or `theme` basket for this reason. A plain `tickers` list goes round that rule. Since #3682, the check warns for a list of single stocks whose rule reads no membership. #3684 added lists of coins: the check warns for a list with a coin other than bitcoin and ether.

**How to draw the random baskets.** Use the same number of assets, and a pool fixed on the first day. The paper's two arms answer different questions. Uniform draws show what the whole choice was worth. Matched draws show what is left after sector, size, volatility and momentum, all known on the first day. Matched draws are the fairer null for a list chosen for a stated style. #3681 asks for both, with the list held beside the rule.

**Hindsight or a narrower universe?** The paper can't say. A basket has the same number of stocks in each arm, so a smaller count is not the cause. Drawing by size gives 0.47, so a taste for large companies explains about a third of the gap. The rest is selection on past returns, what the model remembered, or both. For this repo, the cause matters little. A list chosen after the window starts is searched, whoever chose it.

**The statistic.** The rank among the draws needs no threshold, and #1675 reports the same for entry times. With 20 draws, the smallest possible p-value is 1 in 21. It is valid only for a strategy that was not selected for its result. So the report should give the gap to the median draw too. The 65% rule has no basis, and the repo should not copy it.

**Beyond stocks.** The check could fit a strategy that names a few coins or country funds, where a pool exists. The registry has 75 strategies that name two to five coins, and 27 of them are candidates. But the basket of Coinbase coins holds only 14, chosen for their long history, so a draw from it is a weak null. The check doesn't fit a rule on one fund or future, or a bet.

**DSR doesn't see the choice.** A trial is a rule and a list, as the paper says. The ledger (O1) counts recorded runs, and each recorded backtest counts only its own store's trials (#877). Lists that an agent considered and dropped before it wrote the spec are not counted anywhere. The placebo needs no such count, which is its main use here.

**A question for the maintainer.** Should the instrument placebo ever gate the verdict for a strategy that names its own stocks? #3681 builds it as a warning first, as #1675 does. A gate would change the decision rule and need a `PROTOCOL_VERSION` bump.
