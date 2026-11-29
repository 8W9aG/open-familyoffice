# Letters to Berkshire Hathaway Shareholders

**Citation.** Warren E. Buffett. *Letters to Berkshire Hathaway Shareholders*, 1965 onwards. Free at [berkshirehathaway.com/letters/letters.html](https://www.berkshirehathaway.com/letters/letters.html), which the issue gave. Each letter is part of Berkshire's annual report, so it is the company's own account, written by its chairman. The 2014 report adds a 50-year review by Buffett and one by Charles Munger.

**Status.** **Planned.** #425 builds the first strategies, and at least three are qualitative. #751 asks reviews to say how a qualitative method could be tested, not to mark it not applicable. This page does that for Buffett's stated rules. `buffetts-alpha.md` reviews "Buffett's Alpha", the test of his record on data.

**Read.** Read on 2026-11-29 from the letters on berkshirehathaway.com, downloaded as text. I read the passages where Buffett states his rules, in the letters for 1977, 1984, 1987, 1989, 1992, 1996, 2007 and 2014. Those letters hold about 107,000 words, and I read the rule passages, not every word. I didn't read the other 52 letters, or any summary of them. For point 1, I also read the abstract, the introduction and Section 7 of the NBER working paper of "Buffett's Alpha" (w19681, November 2013). `buffetts-alpha.md` reviews the published version.

## Summary

**Claim.** Buy a part of an understandable business, with lasting economics and honest, able managers, at a price well below what it is worth. Then hold it for a long time, and ignore the market's swings except as a chance to buy.

**Method.** The letters are an owner's account, not a study. They report Berkshire's results, explain its decisions and mistakes, and restate its rules. The rules below come from the letters read.

| Rule | Letter | Buffett's words, or a close paraphrase |
| --- | --- | --- |
| Four tests of a stock | 1977 | "one that we can understand", "favorable long-term prospects", "honest and competent people" and "a very attractive price" |
| Acquisition criteria | 1984 | Large, "demonstrated consistent earning power", good returns on equity with little or no debt, management in place, simple businesses, and a stated price |
| Mr. Market | 1987 | Graham's figure: the market names a price each day, and the investor may ignore it or trade with it |
| Quality over cheapness | 1989 | "It's far better to buy a wonderful company at a fair price than a fair company at a wonderful price" |
| Margin of safety | 1992 | "If we calculate the value of a common stock to be only slightly higher than its price, we're not interested in buying" |
| Value and growth | 1992 | The two are "joined at the hip": growth is one input to value |
| Circle of competence | 1996 | Evaluate only "companies within your circle of competence". Its size matters less than knowing its edge |
| Most investors should index | 1996 | "the best way to own common stocks is through an index fund that charges minimal fees" |
| Concentrate, and hold | 1996 | Buy "a meaningful amount" of the few that qualify. "If you aren't willing to own a stock for ten years, don't even think about owning it for ten minutes" |
| Durable advantage | 2007 | "Long-term competitive advantage in a stable industry is what we seek in a business" |

**Findings, as the source reports them.**

| Result | Setting | Number |
| --- | --- | --- |
| Growth of book value per share | 1965–2014, the 2014 letter | $19 to $146,186, 19.4% a year compounded |
| The stated goal | Per-share intrinsic value, the 1992 letter | 15% a year |
| Berkshire's Sharpe ratio | 1976–2011, "Buffett's Alpha" (NBER w19681) | 0.76, against 0.39 for the market |
| Buffett's average leverage | The same | About 1.6 to 1 |
| Alpha after BAB and QMJ factors | The same | Not statistically significant |

## Where the claims go beyond the evidence

**One record, chosen after the fact.** The letters report one investor's record, and readers find it because it succeeded. Many investors with similar views will have done worse and never written letters that anyone reads. The letters can't tell skill from luck on their own.

**The letters state the rules, but don't test them.** "Understandable", "honest and competent", "durable" and "very attractive" have no thresholds in the letters. Two readers could apply them to the same company and disagree. The letters give no record of the stocks Buffett rejected under them.

**The record has a structure the rules don't mention.** "Buffett's Alpha" finds about 1.6-to-1 leverage, counting insurance float, and a tilt to cheap, safe, quality stocks. Its authors say these explain most of his alpha. The letters read discuss float at length, but not as a source of the returns that they credit to the rules.

**Credit.** The letters report mistakes in detail, such as the cigar-butt purchases of 1989 and Dexter Shoe in 2007. They also tell most readers to buy an index fund instead. They also explain the accounting that makes Berkshire's results hard to read.

## Use in this repo

**Which rules can be tested (point 2).** Following #751, each rule is one of four kinds:

- **A checklist on point-in-time fundamentals.** Consistent earning power, good returns on equity with little debt, and a price below value can each be scored from filings. Each value is read as of its filing date. `registry/datasets/sec-xbrl.yaml` gives long-term debt, equity, diluted EPS and dividends per share, from about 2009, with no survivorship bias. It lacks net income and shares outstanding. So return on equity would need EPS and a share count, which a later field would add. A ten-year earnings record can't be built before about 2019. Each threshold is a trial (#7), and the signs must be set in advance (`improper-linear-models.md`).
- **Unit-weighted cues.** Dawes's method (#421) fits the 1977 and 1984 tests well: a few cues, each signed in advance, added with equal weights. It needs no fitted weights, so it suits a short history.
- **A language model's dated reading.** "Understandable", "honest and competent" and "durable advantage" are judgements. A model could rate them from filings or letters, each read as of its date. It must be tested only after the model's release, since `real-time-versus-replay.md` finds replays overstate alpha several times over.
- **Judgement that stays judgement.** Knowing the edge of one's own circle of competence, and when to ignore Mr. Market, are about the investor, not the stock. They can't be made into a rule the harness runs. A rule that holds for ten years can be tested, but only over ten years.

**"Buffett's Alpha" (point 1).** Yes, it should be read, and `buffetts-alpha.md` does. It is the test of whether the stated rules explain the record. Its answer, as far as I read, is that cheap, safe, quality stocks and leverage do. That bears on #425: a systematic quality and value screen, as `quality-minus-junk.md` and `betting-against-beta.md` review, may capture what the letters describe. The paper's own Section 7 warns that its systematic portfolio "benefit[s] from hindsight", because it takes its loadings from Berkshire's own returns.

**One survivor (point 3).** The record can't be the evidence that the rules work, because it was chosen for its success (`fooled-by-randomness.md`, #148). The project should test the rules on many stocks and periods, not learn from the one record. That is the approach of "Buffett's Alpha", and of the checklist above. The harness's trial count and multiple-testing rules then apply as for any strategy.

**Concentration.** The 1996 advice to buy "a meaningful amount" of few stocks meets `do-stocks-outperform-treasury-bills.md`. Most single stocks lose to bills, and a concentrated portfolio usually misses the few big winners. A strategy that follows the letters should report how many stocks it held, against the market.

**The index fund.** The 1996 letter's advice for most investors is the project's passive benchmark (`docs/soundness.md` M7). A Buffett-style strategy must beat a low-cost index fund after costs and tax, which is the bar Buffett himself sets.

**Which letters matter (point 4).** For the project, the 1977 letter (the four tests) and the 1984 letter (the acquisition criteria, repeated most years after) state the testable rules. The 1989 and 2007 letters give the reasons for quality over cheapness, with mistakes. The 1996 letter gives the index-fund benchmark and the case for concentration. The 2014 letter gives the 50-year record.

**For the maintainer.** None. The letters suggest no change to the decision rule.
