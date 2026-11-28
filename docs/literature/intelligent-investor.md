# The Intelligent Investor

**Citation.** Benjamin Graham. *The Intelligent Investor*, revised (fourth) edition, Harper & Row, 1973. This page read it as reprinted in the 2003 HarperBusiness edition, with a preface by Warren E. Buffett and commentary by Jason Zweig after each chapter. The first edition is from 1949. This page quotes only Graham's text. Zweig's commentary and his footnotes inside Graham's chapters were left out, and the page says so where a number is his.

**Status.** **Planned.** Graham's criteria are rules a screen can run, and he fixed them in 1973, so every later year tests them out of sample. But each criterion needs fundamentals as they were known when filed, which the repo doesn't have. #473 would add SEC EDGAR's XBRL company facts, and #474 would review the published tests of Graham's rules.

**Read.** Read on 2026-11-28 from a PDF of the 2003 edition that the maintainer supplied, with a text layer. Two subagents read Graham's chapters only:

- **Reader A:** chapters 1 (investment against speculation), 4 (the defensive investor's portfolio), 5 (the defensive investor and common stocks) and 8 (Mr. Market).
- **Reader B:** chapters 7, 14 and 15 (the enterprising investor, and both investors' stock selection) and 20 (the margin of safety).

I checked the quotes and numbers below against the text. Not read: the introduction, chapters 2–3, 6, 9–13 and 16–19, all of Zweig's commentary, and Graham's endnotes, which hold the sources of his studies.

## Summary

**Claim.** An investment "is one which, upon thorough analysis promises safety of principal and an adequate return". Anything else is speculation. A defensive investor should hold a simple mix of bonds and sound stocks, bought at a margin of safety. An enterprising investor can earn more only with policies that are both sound and unpopular.

**Method.** Rules of thumb from Graham's experience, with tests on past data from his own firm and others.

**The rules, in Graham's words and numbers.**

| Rule | Graham's statement | Where |
| --- | --- | --- |
| The bond–stock split | "never have less than 25% or more than 75% of his funds in common stocks". And "the standard division should be an equal one, or 50–50". Rebalance when it moves by "say, 5%" | Ch. 4, ch. 1 |
| 1. Size | "not less than $100 million of annual sales for an industrial company" | Ch. 14 |
| 2. Financial condition | "current assets should be at least twice current liabilities", and long-term debt no more than net current assets | Ch. 14 |
| 3. Earnings stability | "Some earnings for the common stock in each of the past ten years." | Ch. 14 |
| 4. Dividend record | "Uninterrupted payments for at least the past 20 years." | Ch. 14 |
| 5. Earnings growth | "at least one-third in per-share earnings in the past ten years using three-year averages at the beginning and end" | Ch. 14 |
| 6. Price to earnings | "not be more than 15 times average earnings of the past three years" | Ch. 14 |
| 7. Price to assets | not more than 1½ times book value, or "the product of the multiplier times the ratio of price to book value should not exceed 22.5" | Ch. 14 |
| Bargain issues | bought "at two-thirds or less of such stripped-down asset value", net current assets less all prior claims | Ch. 15 |
| The margin of safety | "always dependent on the price paid", and "one that can be demonstrated by figures" | Ch. 20 |

**Findings, as Graham reports them.**

| Setting | Result | Where |
| --- | --- | --- |
| The 6 or 10 lowest-P/E Dow stocks, 1917–1933 | "this approach proved unprofitable" | Ch. 7 |
| The same, 1937–1969, 34 tests | "the cheap stocks clearly outperformed the average in 25 years". $10,000 from 1936 grew to $66,900, against $44,000 for all 30 | Ch. 7, Table 7-2 |
| The same, end of 1968 to mid-1971 | "quite disappointing" | Ch. 7 |
| 85 issues below net working capital, bought in 1957 and held two years | +75%, against +50% for the S&P 425 industrials | Ch. 7 |
| The Dow 30 at the end of 1970 | five pass all seven criteria | Ch. 14 |

## Where the claims go beyond the evidence

**The tests are Graham's own, in sample.** The low-P/E and bargain tests are on the periods that shaped the rules. Graham reports them without errors, costs or tax, often as one share of each stock rather than equal amounts. His random sample "declined an average of 22%, not counting 19 issues that were dropped": a survivorship gap he states.

**The rules decay, by his own account.** His 1949 central-value formula: "after 1949 this formula no longer worked". Formulas in general: an approach that many people can follow "is by its terms too simple and too easy to last". Bargain issues: "the drying up of such opportunities during most of the past decade".

**The numbers are arbitrary, and say so.** Graham calls his size and price limits "arbitrary". Chapter 5 gives the defensive investor a price limit of 25 times seven-year earnings. Chapter 14 gives 15 times three-year earnings. So the book holds two limits.

**Credit.** Graham writes his rules down precisely, with numbers, before the years that would test them. He reports the periods when they failed, 1917–1933 and 1968–1971. And he warns that "no approach, mechanical or otherwise, can be advanced with any assurance that it will work out better than another".

## Use in this repo

**A true out-of-sample test, if the data exist.** The rules were fixed in 1973. A screen that applies chapter 14's seven criteria as written, at each date after 1973, has no look-ahead in the choice of rule. That is rare, and the paper trade's logic applied to a long history. But every criterion needs fundamentals as they were filed. They include sales, current assets and liabilities, and debt. They also include ten years of earnings, twenty years of dividends, and book value "last reported". The repo has none. #473 would add SEC EDGAR's XBRL company facts, read by filing date like FRED's vintages (#295). XBRL begins in about 2009, so the full test from 1973 would need a paid source such as Compustat.

**The published tests should be read before building one.** Oppenheimer (1984, 1986) tested Graham's selection criteria and his net-current-asset rule. Both papers are behind a paywall, and this page didn't read them. #474 would review them.

**The bond–stock split is a portfolio for the harness.** A 50–50 mix rebalanced at ±5% is a rule the harness could backtest with costs and tax (`costs.py`, `tax.py`). It would be judged against 1/N and buy-and-hold, the verdict's benchmarks. Graham's switches toward 25% or 75% "when in the judgment of the investor" can't be backtested, because they rest on judgement.

**Mr. Market is a claim the evidence has tested.** The parable says prices "run away" from value and come back. Graham's own evidence is a list of past swings, from 1897 to 1949, and the decay of his formula after 1949. Later evidence on value premia and their decay after publication is in `replicating-anomalies.md` and `post-publication-decay.md`.

**Investment against speculation as a label.** Graham's test, safety of principal and an adequate return after thorough analysis, has no numbers. The verdict's DSR and StepM are a numeric form of "thorough analysis". The margin of safety is closest to the repo's demand that an edge survive costs and deflation, not just exist in sample.
