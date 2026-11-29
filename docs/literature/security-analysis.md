# Security Analysis

**Citation.** Benjamin Graham and David L. Dodd (Columbia University). *Security Analysis*, sixth edition. McGraw-Hill, 2009, print ISBN 0-07-159253-9, e-book ISBN 0-07-164293-5. The first edition is from 1934. The sixth edition reprints the text of the second edition (1940) unchanged, and adds essays by 11 contributors. Seth A. Klarman was lead editor, and Warren E. Buffett wrote the foreword. The issue gives 2008 for the sixth edition. Klarman dated his note on the edition May 2008, but the copyright line gives 2009, so this page uses 2009.

**Status.** **Planned.** #425 builds the first strategies, and #751 asks reviews to say how a qualitative method could be tested. Several of the book's tests are rules on point-in-time fundamentals, which `sec-xbrl` (#473) holds in part. #474 reviews Oppenheimer's tests of Graham's later rules.

**Read.** Read on 2026-11-29 from the e-book PDF that the maintainer attached to the issue, 818 pages, with a text layer. I read the preface to the 1940 edition and the first seven pages of Chapter 37 (the earnings record, pp. 472–478) in full. I searched these for their rules, sentence by sentence, not word for word:

- Chapters 1 and 2 (intrinsic value, and the quantitative and qualitative factors).
- Chapters 38, 39, 43 and 50 (rejecting the record, price-earnings ratios, the current-asset value, and price against value).
- Of the new essays, Klarman's preface, "About This Edition" and Greenwald's essay on the balance sheet.

Each quote below is from the book's text. I didn't read the bond chapters, the other essays, or the appendix, which is on a CD that the PDF doesn't hold.

## Summary

**Claim.** An analyst can estimate a security's value from its record and its assets. The estimate is close enough to show when the price is well above or below that value. The estimate is only a range. So a purchase must leave a margin between price and value, to cover the error.

**Method.** The book is a textbook, built on examples from 1920 to 1939, with no statistical test. Its rules for common stocks are these:

| Rule | Chapter | Graham and Dodd's words, or a close paraphrase |
| --- | --- | --- |
| Intrinsic value is a range | 1 | "an indefinite and approximate measure of the intrinsic value may be sufficient". The range grows with uncertainty: $20 to $40 for Wright Aeronautical in 1922, $30 to $130 for Case in 1933 |
| Quantitative and qualitative factors | 2 | The qualitative factors are "the nature of the business and the character of the management". The "most convincing proof of capable management lies in a superior comparative record over a period of time" |
| Earning power is an average | 37 | "The record must cover a number of years". An average counts only when "the annual results show a definite tendency to approximate the average" |
| The figures need a reason | 37 | "Quantitative data are useful only to the extent that they are supported by a qualitative survey of the enterprise" |
| Current earnings mislead | 37 | The market values stocks on current earnings, which is "quite irrational". Buying in bad years and selling in good ones is "the classical formula for 'beating the stock market'" |
| A price limit | 39 | Value comes from "the average earnings of a period between five and ten years". "About 20 times average earnings is as high a price as can be paid in an investment purchase". And "ordinarily the price paid should be substantially less" |
| Current assets before book value | 43 | "The current-asset value is generally a rough index of the liquidating value". "The liabilities are real but the value of the assets must be questioned" |
| Discounts on liquidation | 43 | Cash at 100% of book, receivables at about 80%, inventories at about 66⅔%, and fixed assets at about 15% |

**What the 1940 edition changed.** Its preface says that it deals with "weaknesses", takes in the Securities and Exchange Commission's regulation, and treats low interest rates afresh. It also reviews each 1934 example against what happened next, as a "laboratory test". So the sixth edition's text already holds that check of the first edition.

**What the sixth edition adds.** Klarman's preface defines value investing as buying "for less than they are worth", with the "margin of safety" as "room for error, imprecision, bad luck". He writes that "valuation is an art, not a science". Greenwald's essay adds what the 1940 text left out: the replacement value of the assets. He writes that "earnings power unsupported by asset values ... will, absent special circumstances, always be at risk from erosion due to competition". He names three cases, earnings power below, above or equal to asset value. Earnings power above asset value needs barriers to entry, which he says are now "referred to as 'moats'".

**Findings, as the source reports them.**

| Result | Setting | Number |
| --- | --- | --- |
| Stocks below net current assets | 648 industrial companies, end of 1938 | 54 |
| S. H. Kress, earnings per share | 1923–1932 average, a stable record | About $4.50, then $2.76 to $4.76 in 1933–1939 |
| Hudson Motors, earnings per share | 1923–1932 average, an unstable record | $4.75, then losses in four of 1933–1939 |
| U. S. Steel, "normal earnings" | Estimated in 1934 from output and profit per ton | $8.00 a share. 1937 earned $7.88, but 1934–1939 averaged 14 cents |

## Where the claims go beyond the evidence

**Examples, not tests.** The rules rest on cases that the authors chose. The 1940 edition checks each 1934 example against its sequel, which is honest, but the examples are still a few dozen companies chosen to teach.

**The rule's numbers are judgements.** "About 20 times", "five and ten years" and the discounts on each asset are the authors' experience. The book gives no test of why 20 and not 15, and says itself that the price paid "should be substantially less".

**The U. S. Steel case cuts both ways.** The authors' "normal earnings" of $8 a share was met in 1937, but the 1934–1939 average was 14 cents. They admit that "the analysis based on 1923–1932 was not really useful", if the industry changed for good. A record can be stable and still stop holding.

**Credit.** The authors state the method's limits themselves. The earnings record is "the most important and the least satisfactory aspect of security analysis". They review their own 1934 calls six years later, including the ones that failed.

## Use in this repo

**What XBRL can score (point 2).** Following #751, the book's rules sort into the four forms of `.claude/skills/literature-review/project.md`.

- **A checklist on point-in-time fundamentals.** Each of these is a rule:
  - average earnings over five to ten years.
  - the price as a multiple of that average, at most 20.
  - the stability of the yearly figures around the average.
  - the net current assets against the price.

  `registry/datasets/sec-xbrl.yaml` gives diluted EPS, current assets and liabilities, long-term debt and equity, each as filed. So the price limit and the net-current-asset test can be scored now. Chapter 43's discounts need cash, receivables and inventories apart, and #589 would add cash and the share count. XBRL began in about 2009, so a ten-year average can't be built before about 2019.
- **Unit-weighted cues.** The tests could be signed in advance and added with equal weights (Dawes, `improper-linear-models.md`, #421). They need no fitted weights, which suits the short XBRL history.
- **A language model's dated reading.** "The nature of the business", "the character of the management", and whether a record shows "inherent permanence", are judgements. Chapter 38's reasons to reject a record are another, such as ore reserves running out or a contract ending. A model could read them from the 10-K as filed (#568), tested only after its release (`docs/soundness.md` O10).
- **Judgement that stays judgement.** Two qualities are about the investor, not the stock. They are the "strength of character" to act against the crowd, and the "patience to wait for opportunities that may be spaced years apart". Greenwald's replacement value needs an estimate of what a competitor would pay to rebuild the assets, which no filing states.

**Survivorship.** The net-current-asset test picks stocks that the market thinks may fail. Yahoo Finance has no delisted stocks, so a test on it sees only the ones that survived. That overstates the test the most where the book's bargains are cheapest.

**Against *The Intelligent Investor* (point 3).** `intelligent-investor.md` reviews Graham's 1973 rules, which simplify this book's. The 1940 text values a stock at up to 20 times five-to-ten-year earnings. The 1973 book's defensive investor pays up to 25 times seven-year earnings. Both use the net-current-asset bargain. The 1973 criteria are fixed, so every later year tests them out of sample. This book's rules are from 1940, so the XBRL years are 70 years out of sample for them too. #474 reviews Oppenheimer's published tests of the 1973 rules.

**Decay.** The book's rules are among the oldest published rules for stocks. `post-publication-decay.md` finds that returns fall after publication. In 1938, 54 of 648 industrials sold below net current assets. A test should count how many such stocks the XBRL years hold, since a rule with few picks is a concentrated portfolio.

**The trials.** The averaging window (five, seven or ten years), the price limit, the stability measure and the asset discounts are each a trial (#7). The book fixes most of them, which leaves few choices to count if a test takes its values as written.

**For the maintainer.** None. The book suggests no change to the decision rule.
