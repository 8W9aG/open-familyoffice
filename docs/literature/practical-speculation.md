# Practical Speculation

**Citation.** Victor Niederhoffer and Laurel Kenner. *Practical Speculation*. John Wiley & Sons, Hoboken, NJ, 2003. ISBN 0-471-44306-9. A book of 18 chapters in two parts: tests of market lore, then the authors' own methods. Niederhoffer is a speculator whose fund failed in October 1997. The book describes that failure. A later fund of his failed in 2007, after the book. That fact comes from the issue, not from the book.

**Status.** **Not applicable.** The book's method, "counting", is the right instinct, and the repo enforces it more strictly than the book does. The book preaches corrections for multiple comparisons, but applies none to its own searches. It tests nothing out of sample and charges no costs. Its lesson on ruin, from the authors' own failure, is the one that #445 and #448 would make measurable.

**Read.** Read on 2026-11-28 from a PDF of the book that the maintainer supplied, with a text layer. Two subagents read:

- **Reader A:** the introduction, chapter 2 (earnings), chapter 3 (technical analysis) and the second half of chapter 6 (Benjamin Graham).
- **Reader B:** chapters 8 (spurious correlations), 9 (the future of returns) and 10 (the "periodic table", which is Value Line). Also chapters 11 (a baseball indicator) and 18 (the finale), with the afterword.

I checked the quotes and numbers below against the text. Not read: chapters 1, 4–5, 7 and 12–17, the start of chapters 2, 6 and 8, and the notes.

## Summary

**Claim.** Most market lore is untested and false. "If theories about the market are framed in a testable fashion, they can be verified by counting."

**Method.** Scatter plots, correlations and regressions of returns on indicators, mostly on the S&P 500 and the Dow. Significance is stated informally, such as "1 in 20". The authors say they "ran hundreds of regressions with many lags and leads".

**Findings, as the book reports them.**

| Claim tested | Data | Result | Where |
| --- | --- | --- | --- |
| Rising earnings mean rising prices | S&P, 1937–2001 | in the 22 years when earnings fell, the S&P rose 14.2% on average. In rising years it rose 4.9% | Ch. 2 |
| Trends persist | 102 years of annual US returns | lag-1 correlation −0.02, lag-2 −0.25 | Ch. 3, 9 |
| Candlestick patterns | daily S&P, 1995–2001 | "Of 15 tests, 4 came up with results in the direction", none significant | Ch. 3 |
| A VIX rule: buy above 30, sell below 25 | S&P, from October 1997 | "average profit of 3.4 percent on 12 trades" | Ch. 3 |
| Leverage on stocks | US, 1928–2001 | "With a 300 percent exposure, our fictional investor would have lost everything in 1931" | Ch. 9 |
| Value Line's rank 1 minus rank 5 | 1983–2001, quarterly | 12.86% a year, but the Value Line fund made 0.96% a quarter against the ranks' 4.6% | Ch. 10 |
| Indicators in general | the authors' staff | "tested every indicator to which value is ascribed. So far, not one has passed" | Ch. 3 |

## Where the claims go beyond the evidence

**The book preaches corrections it doesn't make.** Chapter 8 tells the reader to "read a statistics book on multiple comparisons", and to adjust the odds when searching many relations. But chapter 9 reports the best of six lags as significant "less than 1 in 100". Chapter 3 picks the best of eight streak patterns. Its one admission is informal. "Considering the many correlations that we ran, there is a reasonable likelihood that the one significant correlation" is chance.

**Nothing is tested out of sample, and nothing pays costs.** The VIX rule's thresholds of 30 and 25 are chosen on the 12 trades they report. The head-and-shoulders verdict rests on five occurrences. Only the leverage example subtracts a financing cost. The authors praise Simon and Wiggins for running an out-of-sample test, but never run one themselves.

**Several numbers in the book disagree with each other.** Chapter 2's R² is 0.5% in a figure and "some 5 percent" in the text. Its sample is 65 years in one place and "40 observations" in another. The Rea-Graham fund is said to trail the S&P "by a factor of 4 to 1". But the table at 1996 shows about 2.5 to 1.

**Credit.** The authors test claims that others only assert, and report the ones that fail. Their test of P/E ratios uses printed past copies of S&P's records, to avoid look-ahead. They warn that "no fixed rule can be expected to last forever". On Value Line, they quote the fund manager on costs: "The Group 1 is a theoretical number that ignores transaction costs and dividends."

## Use in this repo

**The repo makes the book's method strict.** "Counting" is the harness's job, with what the book leaves out:

- every variant counted in the ledger (`trials.py`, #7).
- DSR and StepM for the search (`verdict.py`).
- costs by venue (`costs.py`).
- the paper trade as the out-of-sample test (#32).

Aronson's review is the book's careful counterpart. It puts White's Reality Check, which the book's searches lack, around a search of 6,402 rules (`evidence-based-technical-analysis.md`).

**The ruin is in the book, but not as a lesson the book draws.** The 1997 failure came from a leveraged Thai bank stock that "lost a whopping 99 percent". It also came from short index exposure when the Dow fell 550 points in a day. The only mention of options is a recurring dream: "The naked options I am short are going through the roof." Chapter 9 shows the arithmetic of leverage: a 300% position would have been wiped out in 1931. A strategy of short options or high leverage wins on the drift and dies in the crash. What the verdict would need to catch it:

- the share of resampled paths that end in ruin (#445).
- the fragility probe on crises scaled up (#448).
- the leverage report (`stress.leverage`, #219).
- the negative skew that PSR and DSR already penalise.

**The book's Graham chapter answers #160's question in part.** The authors judge Graham by the Rea-Graham fund, 1976–1998, which grew $10,000 to $60,898 against $247,606 for the S&P. A fund run on his principles isn't a test of his stated rules. #474's papers are the better test (`intelligent-investor.md`).

**Value Line shows backtest and live in one place.** The ranks' 12.86% a year against the fund's 0.96% a quarter is a gap that costs, capacity and timing open. It is why the repo's paper trade comes after the backtest, and why the backtest charges costs by size.
