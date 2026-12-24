# Trading and Exchanges: Market Microstructure for Practitioners

**Citation.** Larry Harris (Fred V. Keenan Chair in Finance, Marshall School of Business, University of Southern California). *Trading and Exchanges: Market Microstructure for Practitioners*. Oxford University Press, New York, 2003. ISBN 9780195144703. A textbook for practitioners, in 29 chapters and seven parts. This page read a draft of it: "March 5, 2002 Draft", marked "Forthcoming" from Oxford University Press in "Fall 2002". The draft's year differs from the edition's: the book came out in 2003.

**Status.** **Planned.** The repo's cost model already charges the explicit and implicit costs that the book names, by venue and by fill (`open_familyoffice/costs/costs.py`, #9). The book's third part of a trading cost, the missed trade, has no measure in the repo. Its block size, a quarter of a day's average volume, bears on the cap on each fill's share of the volume (#383).

**Read.** Read on 2026-11-28 from a PDF that the maintainer supplied, 113 pages with a text layer. I read it myself, with `pdftotext`, and no model read it for me. The draft has all 29 chapters, but each one stops after its first three pages, often in mid-sentence. So it has about 51,000 words. I read the openings of six chapters, and the part introductions. They are 10 (informed traders), 14 (bid/ask spreads), 15 (block traders), 19 (liquidity), 21 (transaction-cost measurement) and 22 (performance evaluation). I didn't see the rest of any chapter. So this page can't report what the book says about implementation shortfall, about how impact grows with size, or about venue auctions. Those come later in their chapters. The published wording and numbers may differ from the draft's.

## Summary

**Claim.** Traders trade for different reasons, and each kind of trader profits or loses for a reason that can be named. Costs decide most results: "Speculators who perform poorly usually do so because their transaction costs exceed the values of their trading strategies" (chapter 21).

**Method.** A textbook, with no data of its own. Each chapter explains one kind of trader, market or cost, with short worked stories.

**What the draft says, on the issue's questions.**

| Subject | The draft's account | Where |
| --- | --- | --- |
| The spread | "The bid/ask spread is the price impatient traders pay for immediacy." It has a transaction-cost part, which reverses as bid/ask bounce, and an adverse-selection part, which pays dealers for their losses to informed traders | 14, 14.2 |
| Who loses | "Uninformed traders lose simply because they trade." An uninformed trader should trade less | 14 |
| The parts of a cost | "explicit costs, implicit costs, and missed trade opportunity costs". Explicit costs are commissions, fees and taxes. Implicit costs are the spread and the price impact. A missed trade costs the move that an unfilled order didn't catch | 21.1 |
| Measuring a cost | The cost of a fill is its size times its sign times the trade price less a benchmark price. The costs of the two sides of a trade sum to 0 | 21.2 |
| A missed trade | A limit buy of 100 cotton contracts at 64.95 cents didn't fill, and the price rose to 68 cents. A fill at 65.25 cents would have made 137,500 dollars | 21.1 |
| A block | An order too large to fill in the normal way. "Most block traders think of a block as exceeding a quarter of a day's average trading volume" | 15.1 |
| Exposing a large order | Others trade ahead of it, or hold back their liquidity, so the block gets a worse price | 15.2.2 |
| Liquidity | "the ability to trade large size quickly at low cost when you want to trade". It is found in a two-sided search, and exchanges are search engines for it | 19, 19.1 |
| Skill and luck | Returns depend on factors that no one can foresee, so "Even the best estimates of manager performance are quite noisy" | 22.1 |

## Where the claims go beyond the evidence

**The claims are argued, not tested.** The draft's openings explain each idea with a story, such as a camera bought online or a cotton order. They give no data, no estimate and no error. So the book is a framework for asking where costs come from, not a measure of their size.

**The missed-trade example picks its outcome.** The cotton order missed a rise of 3 cents. A limit order can also save the spread when the price doesn't run away. One case shows that a missed trade has a cost. It doesn't show how large the cost is on average.

**The block threshold is a rule of thumb.** A block "exceeding a quarter of a day's average trading volume" is what block traders "think", in actively traded stocks. The draft gives no study behind it.

**The draft isn't the book.** Each chapter stops after three pages. The book's later sections, such as its account of impact by size and of implementation shortfall, weren't in the copy that this page read.

**Credit.** The draft separates the parts of a cost clearly, and it says outright that they are hard to measure: "a difficult and imprecise science". It warns that past performance "generally" predicts poorly, which is the problem the repo's verdict is built to answer.

## Use in this repo

**The cost model already charges the explicit and implicit parts.** `CostModel.charge` adds the venue's fee, half the spread and the impact to each fill, on both legs (`costs.py`, #9). With no quotes in daily data, the spread is Abdi and Ranaldo's estimate from the high, low and close, lagged by a month (`spreads.py`, #255). This matches the draft's split of a cost into its explicit part and its implicit part.

**The missed trade has no measure.** A maker fill pays no spread and no impact, but "it may never fill" (`costs.py`). The backtest has no account of what an unfilled order costs. Today every strategy trades at the close with market orders, so nothing is missed. A strategy that rests limit orders, such as a maker on a prediction market (#77), would need it. That is for the issue that adds such a strategy, not for now.

**The paper ledger fills at its own benchmark.** The tick records each target with the latest close (`tick.py`), and the paper tearsheet charges the venue's costs on those prices (`site.PAPER_VENUE`). So the draft's measure, the trade price less the benchmark price, is 0 for every paper fill. Only the modelled costs separate a paper result from its gross return. Real fills would give the measure its first data. No real money moves here, so this waits until it does.

**The block size bears on the volume cap.** `stress.py` caps an exit at `PARTICIPATION`, 10% of the day's volume, and #383 would cap every fill there. The draft's block starts at about 25% of a day's volume in an active stock. So a fill under the cap is well under a block, where the draft says normal trading still works. I've noted this on #383.

**Skill and luck are what the verdict tests.** The draft's chapter 22 argues that returns are noisy and that past performance predicts poorly. The verdict deflates the Sharpe ratio for the trials and runs StepM on each trial's alpha (`verdict.py`, `PROTOCOL_VERSION` 2). The draft's argument supports that design. It doesn't add a test that the repo lacks.

**The kinds of traders name an edge.** The draft gives a reason for each kind of trader's profit or loss: informed traders gain from the uninformed, and dealers charge for immediacy. A strategy's page could say which of these its edge is, which #12 asks for. That is a question of what the registry records, and the maintainer may want to decide it.
