# Poor Charlie's Almanack

**Citation.** Peter D. Kaufman (editor). *Poor Charlie's Almanack: The Wit and Wisdom of Charles T. Munger*, expanded third edition. Donning Company Publishers, Virginia Beach, 2008. ISBN 978-1-57864-501-5. A collection of Munger's eleven talks from 1986 to 2007. It adds a biography by Michael Broggie, "Mungerisms" from Whitney Tilson's notes, and pieces by family and friends. The proceeds go to a research centre at the Huntington Library. **A mismatch:** the issue names the 2005 first edition. The maintainer supplied the third edition, which adds the 2007 USC Law commencement talk. The PDF has no title or copyright page, so the publisher, year and ISBN come from WorldCat and booksellers' records.

**Status.** **Not applicable** as a source of methods. It states principles, not rules that can be tested, and its evidence is one famous record. Two ideas carry over: inversion as a check on a strategy, and the arithmetic of costs and deferred tax.

**Read.** Read on 2026-11-28 from a PDF that the maintainer supplied, 522 pages with a noisy text layer. Three subagents read the whole text, one third each. I checked the partnership's figures and Munger's tax arithmetic myself. The figures and the photographs weren't read, and the analysis of the partnership by Buffett that the book refers to isn't in the text.

## Summary

**Claim.** Good judgement in investing and in life comes from a "latticework" of about a hundred models from many fields. It also comes from avoiding the standard causes of misjudgement. In investing, that means buying a few great businesses with a durable advantage at a fair price, and holding them.

**Method.** Talks and commentary, with worked examples and no data set:

- **A great business at a fair price.** "It's hard for a stock to earn a much better return than the business which underlies it earns". A business that earns 18% on capital for decades gives a good result even when bought dear.
- **Moats.** A durable advantage is "the primary criterion of a great business", in Buffett's words. Examples are pricing power (See's, Coke, Disney), scale, and a newspaper that is the only one in its town. A cost saving that "flow[s] through to the customer" is no advantage, as with textile looms.
- **Concentration.** "A portfolio of three companies is plenty of diversification". The "twenty punches" card limits a life to twenty decisions.
- **Inversion and checklists.** "Invert, always invert", and "All I want to know is where I'm going to die, so I'll never go there". An "investing principles checklist" has ten headings.
- **"The Psychology of Human Misjudgment".** Twenty-five tendencies, revised in 2005 "from memory unassisted by any research". The last one, "lollapalooza", is the effect of several acting together.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Wheeler, Munger & Co., first eleven years of 1962–1975 | compound return | 28.3% gross, 20.0% net, against 6.7% for the Dow, "without a single down year" |
| The same, 1973 and 1974 | yearly return | −31.9% and −31.5% |
| The same, all fourteen years | compound return | 19.8% gross, 13.7% net, against 5.0% for the Dow |
| 15% a year for 30 years, tax of 35% paid at the end | yearly return after tax | 13.3%, against 9.75% if taxed each year |
| 10% a year, the same | yearly return after tax | 8.3%, against 6.5% |
| A foundation's total costs | share of net worth a year | "can easily reach three percent" |
| Mutual fund investors over 15 years | yearly return | 7.25%, against 12.8% for the average stock fund |

## Where the claims go beyond the evidence

**One record, chosen because it won.** The book's evidence is Berkshire's and Munger's own results. Investors who bought "a few great businesses" and lost are not famous, so the record says nothing about how often the method works. The book admits that the top 15 decisions made the record, and that without them it would be "pretty average". That is a sample of 15.

**The partnership fell 53% in two years.** 1973 and 1974 compound to a loss of 53%. The 19.8% a year over fourteen years includes that fall. The book's own figures compound to it: eleven years at 28.3%, the two falls, and +73.2% in 1975 give 19.8%. A strategy with that path would fail most drawdown limits, whatever its final return.

**Moats are judged after the fact.** The examples were chosen when the advantage was already proven. The book says that "old moats are getting filled in and new moats are harder to predict". It gives no test that would have picked them out beforehand.

**The arithmetic is mostly right.** The 15% example gives 13.4% a year, close to the printed 13.3%. The 10% example gives 8.4% to 8.5%, against the printed 8.3%. The range depends on whether the tax falls on the whole sum or only the gain. Both show what the book claims, about one to three points a year from deferring the tax.

**The list of misjudgements is from memory.** Munger says it is "stolen from its various discoverers", and that the talk has "factual and reasoning errors… almost surely yes". He cites Cialdini, Milgram and Pavlov, but never Kahneman or Tversky. Their list covers much of the same ground (`thinking-fast-and-slow.md`).

**Credit.** The book is plain about its limits. It says the method needs a temperament that most people don't have, and that average investors should index. It says that size will lower the returns: "not an opinion, but a promise". It names its mistakes, such as USAir and Walmart.

## Use in this repo

**Inversion as a check.** "Where am I going to die?" asks how a strategy fails before asking how it wins. The verdict (#12) already applies it in part: the stress windows (`stress.py`) and the drawdown report. A written "how does this die?" for each strategy, before its backtest, would add the rest. It would name the scenario, the crisis window or regime where it should lose, and check that the backtest shows the loss.

**Costs and deferred tax are measurable.** Munger's arithmetic matches `costs.py` and `tax.py`, which charge each trade and tax each year's gains under five regimes. Holding longer gains one to three points a year in the US example. The harness already shows that gap, because it taxes realised gains only. Under New Zealand's FIF rules (`nz_fif.py`), tax falls on market value each year, so deferral gains nothing there.

**Concentration needs an edge first.** Three holdings beat 1/N only if the investor has an edge in choosing them. The 1/N review (`optimal-versus-naive-diversification.md`) and the trial ledger (`trials.py`) are the repo's answer. A concentrated strategy is judged against 1/N of its own universe, with every choice counted.

**The misjudgements that touch a backtest.** Several of the 25 apply to whoever builds and judges a strategy: incentive-caused bias, inconsistency-avoidance ("first conclusion bias"), over-optimism, social proof and availability. Most of them are already guarded against by rules fixed before the run: the verdict's rule, the ledger, and the oracle.
