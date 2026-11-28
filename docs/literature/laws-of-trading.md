# The Laws of Trading

**Citation.** Agustin Lebron. *The Laws of Trading: A Trader's Guide to Better Decision-Making for Everyone*. Wiley, 2019. ISBN 978-1-119-57421-7. Foreword by Aaron Brown. The author traded at Jane Street for six years from 2008, and before that was an engineer and an online poker player. A practitioner's book: eleven chapters, each stating one "law" and arguing it from trading examples and from daily life. No data or code.

**Status.** **Planned.** #9 holds the cost models, #12 the verdict, and #87 the harness. The book argues that a strategy must say why it has an edge and which risk it is paid for. It also argues that fills, costs and crowding erode a backtest's edge. No code in the repo uses it yet.

**Read.** Read on 2026-11-28 from a copy of the book that the maintainer posted on #126, 307 pages. Two subagents read it all with `pdftotext`, except the notes for chapters 1 to 6 and the figures, of which only labels survived. I checked four passages and three calculations. The copy is not in the repo.

## Summary

**Claim.** Trading well is deciding well under uncertainty against people who may know more. The book gives eleven rules for it:

| Chapter | The law, in the book's words |
| --- | --- |
| Motivation | "Know why you are doing a trade before you trade." |
| Adverse selection | "You're never happy with the amount you traded." |
| Risk | "Take only the risks you're being paid to take. Hedge the others." |
| Liquidity | "Put on a risk using the most liquid instrument for that risk." |
| Edge | "If you can't explain your edge in five minutes, you don't have a very good one." |
| Models | "The model expresses the edge." |
| Costs and capacity | "If you think your costs are negligible relative to your edge, you're wrong about at least one of them." |
| Possibility | "Just because something has never happened doesn't mean it can't." |
| Alignment | "Working to align everyone's interests is time well spent." |
| Technology | "If you don't master technology and data, you're losing to someone who does." |
| Adaptation | "If you're not getting better, you're getting worse." |

**Method.** Argument by worked example, mostly from market making and equity derivatives, with a few numerical cases.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| A model right 55% of the time, competing with 9 others for its good fills | share of its fills that are bad | 89% |
| An edge's survival | "over time the edge of any trade goes to zero" | asserted |
| Traders running the same trade | share of market volume that is "large" | over 10% |
| LTCM and its imitators in 1998 | LTCM's share of its markets, with imitators | 5%, 15% to 20% |
| Two failures each with chance 0.001 a year, correlation 0.1 | chance of both | about 10⁻⁴, a hundred times the independent 10⁻⁶ |
| Selling index puts | outcome | gains about 9 years in 10, and the risk of ruin in the tenth |
| 16,384 managers flipping coins for 10 years | still unbeaten | 16 |

The fill example and the failure arithmetic check: 45/(45 + 5.5) = 0.89, and 0.001² + 0.1 × 0.001 × 0.999 ≈ 1.0 × 10⁻⁴.

## Where the claims go beyond the evidence

**The laws are rules of thumb, not findings.** The book asserts that "over time the edge of any trade goes to zero", and gives a 10% herding threshold. It says an edge's profit is "inversely proportional" to the time it takes to explain. None of these is measured. The foreword's claim that the laws hold "because everything contrary to them no longer exists" is a survivorship argument.

**The statistics are thin.** The book defers its statistical questions as "beyond the scope", and gives no multiple-testing correction, no sample-size rule and no cost model. Its chapter on capacity has no method for estimating it beyond trading and seeing.

**A small trial and a clean hold-out pull in different directions.** The chapter on edge says "Go Try It" in small size. The chapter on models says each use of the data "makes it less useful", and keeps a hold-out set touched once. It doesn't say how a live trial counts against that budget.

**Errors in the text.**

- A 6-standard-deviation loss is called "phenomenally unlikely (0.00034% to be exact)" under a normal distribution. The normal tail is about 10⁻⁹, or 0.0000001%. The 3.4-per-million figure is the "Six Sigma" quality rule, which assumes a shift of 1.5 standard deviations.
- A structured trade's three outcomes are given as 75%, 24% and 1%, and its expected value as $586,000. Those probabilities give $735,500. The $586,000 follows from 75%, 23% and 2%, the "no more than 2%" the text cites. The 1% case's loss is also a floor ("at least"), so any expected value from it is an upper bound.
- The Swiss franc peg of 2011 is stated as "1.20 per CHF". It was 1.20 francs per euro, defended as the rate fell toward it, not when it rose above.
- A sector hedge is bought as XLP, consumer staples, but the regression uses XLF, financials. Heteroskedasticity is defined as data changing with the world, which is non-stationarity.
- Several cross-references point to the wrong chapter, and several citations carry the wrong year.

**Credit.** The author shows his own failed trade, found by trying "hundreds" of variants, as "a statistical artifact". He asks that tests be declared in advance and every attempt recorded. He warns that one risk measure is itself a risk, and shows that VaR hides the tail.

## Use in this repo

**A strategy states its edge and the risk it is paid for.** The registry entry should say, in a few sentences, what the strategy knows or can do that the marginal trader doesn't. It should also name the risk it means to take. The verdict (#12) can fail a strategy that can't, or whose returns come from another risk. The down-market beta (M6 in `docs/soundness.md`) shows a hidden short put.

**Fill at the price you'd get, not at mid.** A model can predict well and still lose, because it gets filled most when it is wrong. In the book's example, 89% of fills were bad. The cost model (#9) should charge adverse selection. For a market maker or a limit order, that means a fill only when the price moves through the order. The prediction-market review sets out the same for makers (`docs/literature/kalshi-makers-takers.md`). Paper trading can't measure market impact, as the book says.

**Charge the costs a backtest can't see.** These are the decay of an edge as others find it, crowding, and the opportunity cost of capital. The book calls crowding "large" above 10% of volume. #9 can't price them all. The harness (#87) can report the strategy's share of volume and its sensitivity to doubled costs.

**Declare tests in advance and count each one.** This is the trial ledger (#7). The book's failed trade is the case it guards against.

**Tell bad luck from decay with the history's tails.** A loss of six standard deviations means little when the record has several of them. #32's stop rule should compare a loss with the strategy's own history, not with a normal distribution.

**Venues that void or limit winners.** "Do not trade a contract with someone who can apparently retroactively change the terms". A betting or prediction-market strategy should record its venue's rules on voided and limited bets (#9, #33).

**A question for the maintainer.** Should a strategy's registry entry have to state its edge and the risk it is paid for? The verdict (#12) could then check its returns against that claim.
