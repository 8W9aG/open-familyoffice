# Security Analysis

**Citation.** Benjamin Graham and David L. Dodd. *Security Analysis*, sixth edition. McGraw-Hill, 2009, ISBN 978-0-07-159253-6. The copyright is 2009, and the preface is dated May 2008. It reprints the 1940 second edition, with new essays. Warren Buffett writes the foreword, Seth Klarman the preface and James Grant the introduction. One essay opens each part, by Roger Lowenstein, Howard Marks, J. Ezra Merkin, Bruce Berkowitz, Glenn Greenberg, Bruce Greenwald, David Abrams and Thomas Russo. Earlier editions: 1934, 1940, 1951, 1962 and 1988. Several 1940 chapters (9, 11–14, 20, 25, 30, 35, 36 and 46) and the appendix are only on the edition's CD.

**Status.** **Planned.** #425 lists "Graham & Dodd's tests, as a checklist on XBRL values" among its candidate strategies, and `sec-xbrl` (#473) gives the fundamentals as filed. This page sets out which of the book's tests a checklist can score, and which need judgement. No code in the repo uses the book yet.

**Read.** Read on 2026-11-29 from the sixth edition, 818 pages, which the maintainer supplied on the issue. Four subagents read it in four parts with `pdftotext`. The parts were the front matter and Part I, Parts II and III, Parts IV and V, and Parts VI to VIII. I checked the main rules and quotes against the text myself. The chapters and notes on the CD were not available. The copy is not in the repo.

## Summary

**Claim.** An investment "is one which, upon thorough analysis, promises safety of principal and a satisfactory return". The analyst estimates a range of value from the facts, the earnings record and the balance sheet above all. He acts only when the price lies far outside that range.

**Method.** A textbook, with examples from the 1920s and 1930s and Graham and Dodd's own follow-ups of earlier examples.

- **Intrinsic value** (chapter 1) is "that value which is justified by the facts, e.g., the assets, earnings, dividends, definite prospects". It is a range, not a number, and the analyst acts only on a gap between price and range.
- **The earnings record** (Part V). Adjust reported earnings for nonrecurring items, reserves, subsidiaries and depreciation. Value a common stock on "the average earnings of a period between five and ten years", not on a trend.
- **The price paid** (chapter 39). "About 20 times average earnings is as high a price as can be paid in an investment purchase of a common stock". "About 12 or 12½ times average earnings may be suitable for the typical case of a company with neutral prospects".
- **The balance sheet** (Part VI). Book value, current-asset value and liquidating value, with a schedule of what each asset fetches in liquidation.
- **Bargains** (chapter 43). A bargain meets three conditions. It is "selling below their liquid-asset value". It is "apparently in no danger of dissipating these assets". And it has "formerly shown a large earning power on the market price".

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Liquidating value, % of book (chapter 43) | cash, receivables, inventories, fixed assets | 100, 75–90 (about 80), 50–75 (about 66⅔), 1–50 (about 15) |
| Retail instalment receivables | % of book in liquidation | 30–60 (about 50) |
| NYSE industrials below net current assets | some time in 1932 | over 40% |
| The same | early 1938 | 20.5% |
| White Motor, 1931 | liquidating value, current-asset value, price | $31, $34, $8 |
| Financial strength (chapter 45) | current ratio, acid test | at least 2 to 1, quick assets at least current liabilities |

**Bonds and preferred stocks** (chapter 15). The minimum coverage of fixed charges by average earnings, and the minimum ratio of the stock's market value to the debt ahead of it:

| Kind of company | Bond coverage | Preferred coverage (charges plus preferred dividends) | Bond stock-value ratio | Preferred stock-value ratio |
| --- | --- | --- | --- | --- |
| Public utilities | 1¾ times | 2 times | $1 stock to $2 bonds | $1 junior stock to $1½ bonds and preferred |
| Railroads | 2 times | 2½ times | $1 stock to $1½ bonds | $1 junior stock to $1 bonds and preferred |
| Industrials | 3 times | 4 times | $1 stock to $1 bonds | $1½ junior stock to $1 bonds and preferred |

Graham and Dodd judge their own 1934 methods, six years on, in the 1940 preface. For bonds and preferred stocks, "sound principles of selection and rejection have justified themselves quite well". But in common stocks, "many issues appearing cheap under analysis have given a disappointing performance".

## Where the claims go beyond the evidence

**The evidence is examples.** Each rule comes with cases the authors chose. The 2008 essays add more, all of them successes: a savings bank bought at 35% of book, Korean stocks in 1997, Weetabix, LabCorp. Klarman cites a 1992 survey of value studies by Tweedy, Browne, a value firm, and gives no numbers. None of the commentators gives a systematic test.

**The authors' own test is mixed.** Their follow-up of the 1934 examples found the bond rules sound and the common-stock rules disappointing. The full results are in an appendix note on the CD, which this page did not read.

**The numbers are arbitrary, and they say so.** The 20-times limit "is of necessity arbitrary". *The Intelligent Investor* later gave other limits, 25 times seven-year earnings and 15 times three-year earnings (`intelligent-investor.md`). Each is a different trial.

**Judgement decides.** The quantitative tests are "necessary though by no means a sufficient condition". The analyst alone judges whether a business is inherently stable and whether a catalyst is near. On dishonest management, "the only way to deal with such situations is to avoid them".

**A survivor's universe.** The 1938 count of stocks below net current assets covers 648 NYSE industrials. Over-the-counter stocks and later delistings are not in it.

## Use in this repo

**Make it testable, as #751 asks.** Most of the book's quantitative rules can be scored on `sec-xbrl`, as each value was filed:

| Test | Rule | Inputs in `sec-xbrl` | Judgement left |
| --- | --- | --- | --- |
| Net current asset value | price below (current assets − all liabilities − preferred) per share | AssetsCurrent, Liabilities, preferred, shares | preferred at par or liquidation value |
| Liquidating value | cash + 0.8 receivables + 0.67 inventories + 0.15 fixed − liabilities − preferred | cash, receivables, inventories, PP&E | the haircuts are ranges |
| No dissipation | net current assets not falling fast over 3 years | balance-sheet history | how fast is too fast |
| Earnings multiple | price at most 20 times, about 12 for neutral prospects, the 5–10 year average EPS | EPS, net income, shares | the window |
| Nonrecurring items | strip tagged one-off gains and losses from one year, keep them in the average | gains on sales, debt extinguishment, impairments | untagged items, which need the filing's text (#568) |
| Strength | current ratio at least 2, and quick assets at least current liabilities | AssetsCurrent, LiabilitiesCurrent, inventories | none |
| Stability | earnings reasonably stable over 10 years | EPS history | the measure and cut-off |
| Bond and preferred coverage | average earnings over fixed charges (plus preferred dividends) at least the chapter 15 minimum | net income, InterestExpense, preferred dividends | the industry class, from the SIC code |
| Stock-value ratio | market value of the stock over the debt ahead of it, at least the chapter 15 minimum | prices, shares, LongTermDebt | a preferred's market price |

**What can't be scored, and why.** Some parts have no definition that a rule can apply before the fact. They are the quality of a business, the honesty of management, the nearness of a catalyst and the market's view inside the range of value. A language model could read the 10-K as filed (#568) and give the analyst's verdict and range of value as a stated forecast. It must be tested after its training cutoff (#419, #420). That is a test of the model's reading, not of Graham and Dodd.

**The window needs history.** A 5–10 year average needs 5–10 years of filings. XBRL starts in 2009 for large filers and about 2011 for small ones. So a 10-year average is available only from about 2019, unless older data are added.

**Survivorship cuts both ways.** Net-nets are small, illiquid and often distressed. Some delist through bankruptcy, and others are taken over or liquidated at a profit, which was where Graham and Dodd's best results came from. Yahoo Finance misses both kinds of exit, so the bias of a backtest on it cannot even be signed. The test needs delisting returns.

**Every choice is a trial.** The averaging window (5, 7 or 10 years) is a trial in the ledger (#7). So is the multiple: 20, 12, or *The Intelligent Investor*'s 15 and 25. So is the net-current-asset threshold, below it or at two-thirds. So are the liquidation haircuts, the dissipation filter and the exit rule. The 1940 text, *The Intelligent Investor* (1973) and the Oppenheimer tests (#474) fix some of them in advance. That gives a test with little look-ahead in the choice of rule.
