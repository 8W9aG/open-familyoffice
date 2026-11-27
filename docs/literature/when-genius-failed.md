# When Genius Failed

**Citation.** Roger Lowenstein. *When Genius Failed: The Rise and Fall of Long-Term Capital Management*. Random House, New York. The hardcover came out in September 2000, and the paperback (Random House Trade Paperbacks, ISBN 0-375-75825-9) followed. The issue gives the hardcover ISBN, 978-0-375-50317-7. The author is a financial journalist and the author of a biography of Warren Buffett, who appears in the story. This is a narrative history, not a study. It has endnotes and an index, but no data appendix and no code.

**Status.** **Planned.** It is the repo's case study of a strategy whose record passed every usual test and then failed. #8 and #219 use it for the risks the metrics miss. #32 and #12 use it for what a live record can and can't show. No code in the repo uses it yet.

**Read.** Read on 2026-11-27 from the maintainer's PDF of the paperback, which a model (Claude) read directly. I read the introduction, chapters 1 to 10 and the epilogue in full. I also saw the two figures, a normal curve and a curve with fat tails. The PDF skips the author's note on sources, and I saw only the first page of the endnotes. So I can't say which parts rest on named interviews and which on unnamed ones. Page numbers below are the book's. I recomputed the sums and ratios marked as mine.

## Summary

**Claim.** Long-Term Capital Management (LTCM) earned high, steady returns from 1994 to 1997 by making many small bets that spreads would converge, with heavy borrowing. Its models took past volatility and correlation as a guide to future risk. In 1998, after Russia defaulted, its trades all fell together. Forced selling, its size in thin markets and other traders' wish to exit the same trades made the losses far larger than the models allowed. A bank consortium organised by the Federal Reserve Bank of New York took the fund over in September 1998.

**Method.** A narrative from interviews with bankers, traders, regulators and others, and from the fund's letters to investors, press reports and public documents. The author quotes the fund's internal risk report shown to the Fed on 20 September 1998 (pp. 187–188), and a later breakdown of the losses by trade (p. 234).

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Returns before and after fees, 1994 (p. 61) | percent | 28 and 20 |
| The same, 1995 (p. 77) | percent | 59 and 43 |
| The same, 1996 (p. 94) | percent | 57 and 41 |
| The same, 1997 (p. 120) | percent | 25 and 17 |
| Months with a loss over 1%, first two years (p. 77) | count | 1 |
| Worst month before 1998 (p. 127) | loss | 2.9% |
| End of 1995 (p. 78) | assets, equity, leverage | $102 billion, $3.6 billion, 28 to 1 |
| The same (p. 78) | return on total assets | about 2.45%, under 1% with derivatives |
| Spring 1996 (p. 80) | assets, leverage | $140 billion, 30 to 1 |
| Derivatives, end 1995 and 1997 (pp. 81, 104) | notional | $650 billion and $1.25 trillion |
| The fund's model, 1998 (p. 127) | largest likely loss in a day | $45 million |
| The same (p. 127) | event needed to lose all capital in a year | "ten-sigma" |
| 21 August 1998 (p. 147) | loss in one day | $553 million, 15% of capital |
| August 1998 (p. 159) | loss | $1.9 billion, 45% of capital |
| Equity volatility, sold at about 19% (p. 126) | exposure per point, United States and again in Europe | $40 million each |
| U.S. swap spread, April, 21 August and late September 1998 (pp. 137, 146, 221) | basis points | 48, 76, 96.5 |
| Losses in 1998 to the bailout (p. 234) | swaps, and equity volatility | $1.6 billion and $1.3 billion |
| The same | seven other categories together | $1.6 billion |
| A dollar invested at the start, April and September 1998, after fees (pp. 224–225) | value | $2.85, then 23 cents |
| The consortium (p. 208) | money, banks, share of the fund | $3.65 billion, 14, 90% |

My checks agree with the book's sums. The nine loss categories on p. 234 add to $4.5 billion, the figure on p. 236. The seven smaller ones add to $1.605 billion. 23 cents on the dollar is the 77% loss of p. 225.

**The fund's own forecast of risk (pp. 61–63).** In October 1994 Merton and Scholes gave investors the odds of losses. One loss of 20% or more should come in about fifty years. The letter didn't consider a larger loss.

**The fund's view of its record (p. 95).** At the end of 1996 Meriwether said one would need at least six years of results to know whether the formula worked.

## Where the claims go beyond the evidence

**It is one case, told after the fact.** The book explains the collapse with the knowledge of how it ended. It cites earlier warnings (Klarman on p. 60, Shleifer and Vishny on p. 111, Samuelson and Fama on pp. 70–72), but not the warnings that came to nothing. One fund's collapse shows that the risk existed. It doesn't show how often such strategies fail.

**Many scenes rest on unnamed sources.** Much of the dialogue and many motives come from people who are not named. The partners' own views come in quotes, often from later interviews. I couldn't see the author's note on sources, so I can't judge the balance.

**Some numbers disagree.** The fund's derivative exposure appears as "more than $1 trillion" (p. xix), $1.25 trillion at the end of 1997 (p. 104) and $1.4 trillion in notional value (p. 180). The 1994 letter appears as a loss of at least 5% in "12 percent of the time" (p. 62) and, in quotation, as "about one month in five" (p. 63). These may use different horizons, and the book doesn't say.

**The book's statistics are illustrations.** The "ten-sigma" odds (p. 127) and the Black Monday odds (p. 72) have no source or method given. The book uses them to show that a normal model failed, not to measure how badly.

**Its case against models is wider than its evidence.** The book argues that a model of past volatility can't measure risk in markets that people move (pp. 70–76, 234–235). LTCM's failure fits that view. But LTCM also failed for reasons apart from the models: leverage, positions too big for their markets, no independent risk control (p. 58), and the partners' choice to add trades outside their field (pp. 97–102, 128–129).

**Credit.** The book gives the fund's own numbers where it can, and it quotes the fund's internal risk report and its loss breakdown. It explains the trades in enough detail to see what each one was a bet on. It gives the partners' later account, that a lack of liquidity caused the losses. It answers that account with the 1999 widening of swap spreads (p. 229).

## Use in this repo

**The record passed the metrics that #8 plans.** On the four annual returns after fees, with a 5% risk-free rate, the Sharpe ratio is 1.85 (my calculation, mean excess 25.25%, standard deviation 13.65%). PSR against zero, with the 2012 formula and Normal moments, is about 0.97. The monthly record, with one loss over 1% in two years, would give a higher PSR still. These statistics use the sample's moments, and the sample held none of the tail that came in 1998. A record that sells insurance in calm years shows small variance and little skew until the storm comes. #8 should report this limit beside PSR and MinTRL.

**The losses came from risks the record didn't sample.** LTCM lost most in two trades, swap spreads and equity volatility, where it was a large share of the market. It also lost because all its trades paid for the same risk, credit and liquidity, so they fell together (p. 188). #219 asks the harness to report leverage, size against the market, results in past crisis windows and the share of variance from one stress factor.

**Volatility models understated the loss by more than ten times.** The fund's largest likely daily loss was $35 to $45 million (pp. 127, 147), and it lost $553 million on 21 August. The CVaR review (#207) and #8 should not take a value-at-risk from past volatility as the worst case. A stress loss from #219 should stand beside it.

**Insurance-like payoffs need their own check.** Selling equity volatility and buying spreads both earn a premium for bearing a rare loss, as merger arbitrage does (`merger-arbitrage-risk.md`). The harness should flag strategies whose returns look like a sold option: high Sharpe ratio, few losses, negative skew under stress.

**Leverage turned a loss into ruin.** At 30 to 1, a fall of about 3% in assets takes all the equity. `kelly-criterion.md` shows that twice Kelly grows at only the risk-free rate. A strategy's staking rule (#74) should state its leverage and the loss in assets that would wipe it out.

**A live record would not have caught it (#32).** LTCM's four live years were a real forward record, and they showed no sign of the risk. The length of a paper trade should not be the only test of a strategy that collects a premium for rare losses. For such strategies, #32 and the verdict (#12) need the stress report of #219 as well as months of results.

**A question for the maintainer.** Should the protocol cap a strategy's leverage, or require it to survive the crisis windows of #219 before it can pass? That would change the decision rule, so it needs a `PROTOCOL_VERSION` bump.
