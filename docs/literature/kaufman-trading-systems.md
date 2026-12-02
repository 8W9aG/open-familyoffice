# Trading Systems and Methods

**Citation.** Perry J. Kaufman. *Trading Systems and Methods*, Sixth Edition. John Wiley & Sons, Hoboken, New Jersey. Published October 2019, with a copyright date of 2013 and 2020. ISBN 9781119605355 (hardcover), 9781119605386 (ePDF) and 9781119605393 (ePub). 24 chapters and about 1,140 pages. The preface is dated December 2019. Hundreds of TradeStation and Excel programs are on a password-protected companion website, which also holds the appendices and the bibliography. The book itself isn't open, so this page reviews only the parts that the publisher shows openly. [Wiley's page](https://books.wiley.com/titles/9781119605355).

**Status.** **Planned.** The one rule that the open text states precisely is Kaufman's efficiency ratio, and the repo's rule grammar can't write it. #1302 adds it as an operator, so that a draw can test his claim that trend rules work better when noise is low. The book's catalogue of systems is only listed by title in the open text. So it can't yet serve #425's kind of strategy work.

**Read.** Read on 2026-12-02 from two PDFs that the publisher hosts, through a web-fetch subagent. It returned them as compressed PDF, so I extracted their text on this machine with `pypdf`.

- [Wiley's excerpt](https://catalogimages.wiley.com/images/db/pdf/9781119605355.excerpt.pdf): Chapter 1, "Introduction", pages 1 to 20, which I read in full.
- A retailer's reading sample ([e-bookshelf](https://content.e-bookshelf.de/media/reading/L-13328767-1364750453.pdf)), which I read in full. It holds the title and copyright pages, the whole table of contents and the preface, pages i to xviii.

I did not read the book itself: chapters 2 to 24, the figures' data, or the companion website's programs. Each claim about those chapters below comes from their titles in the table of contents only.

## Summary

**Claim.** The book is a reference of systematic trading methods: Each technique in it "has clear rules" (p. 16). It says plainly that it "does not attempt to prove that one system is better than another" (p. 17). Instead it compares the conditions under which each kind of method does better.

**Method.** The table of contents groups the methods by kind, so that variations of one idea can be compared.

- **Trend:** charting systems (Chapter 4), and event-driven trends such as swing trading, point-and-figure and the N-day breakout (5). Then regression (6), time-based trend calculations (7), trend systems with one, two and three trends (8), and multiple time frames (19).
- **Momentum and oscillators** (9).
- **Seasonality and calendar patterns,** including "Seasonality and the Stock Market" (10), and cycle analysis (11).
- **Volume, open interest and breadth** (12).
- **Spreads and arbitrage,** including the carry trade and implied against historic volatility (13).
- **Behavioural techniques:** measuring the news, event trading and the Commitment of Traders report, beside Elliott waves, Gann and financial astrology (14).
- **Short-term patterns, day trading and intraday breakouts** (15, 16).
- **Adaptive techniques** (17), **price distributions** (18) and **advanced techniques:** volatility, fuzzy logic, genetic algorithms, neural networks and machine learning (20).
- **Testing and risk:** system testing (21), "Adding Reality" (22), risk control (23), and diversification and portfolio allocation (24).

**Findings, as the open text gives them.**

| Setting | What the text says |
| --- | --- |
| The efficiency ratio (Chapter 1, pp. 9–10) | $ER_t = \lvert P_t - P_{t-n} \rvert / \sum_{i=t-n}^{t} \lvert P_i - P_{i-1} \rvert$: "the net move … by the sum of the individual moves" |
| A worked example (Figure 1.4, Table 1.1) | net changes from 440 to 475 and from 440 to 750, over paths summing to 595 and 554, give ratios of 0.06 and 0.56 |
| Noise and system type (p. 12) | trend rules do better at less noise, and mean reversion at more. "A trend system will be more profitable" with "less noise" |
| Noise and markets (pp. 12–13) | from 1990 to 2010, noise rose as markets became global. Emerging markets have "lower liquidity and less noise" |
| Other noise measures (p. 11) | price density and fractal dimension. "Of the three methods … the efficiency ratio seems to be the clearest" |
| Data frequency (p. 9) | a trend follower wants weekly or daily data. Short-term and mean-reversion traders want hourly or 15-minute bars |

**Development guidelines (pp. 15–16).** Kaufman's nine rules start from a premise that "cannot be discovered by computer testing". He asks for the simplest form of an idea and for each part to be tested in turn. He says: "'Surprisingly good' results are often wrong", and asks the reader to check that "all the necessary costs" are counted.

## Where the claims go beyond the evidence

**The noise claim is stated, not shown, in the open text.** "A trend system will be more profitable when the price series has less noise" rests on Chapter 20, which isn't open. Chapter 1 gives no test, sample or error for it.

**The regional noise figures have no method.** Figure 1.5 ranks regions by noise in five-year blocks, but the open text gives no index list, window or interval.

**A catalogue with no count of trials.** The contents promise sections on "Searching for the Best Result", "Anatomy of an Optimization" and "Summarizing Robustness" (Chapter 21). The open text doesn't show whether the book counts the trials behind a reported result, or corrects for them. Aronson (`evidence-based-technical-analysis.md`) shows why that matters for rules of this kind.

**Credit.** Kaufman says himself that the book doesn't rank systems, that good results should be doubted, and that costs must be counted. Those are the repo's own rules.

## Use in this repo

**The efficiency ratio can't be written yet.** The grammar (`spec.GRAMMAR`) gives windowed returns, means and volatility, but no absolute value. So $\sum \lvert \Delta P \rvert$ can't be said. #1302 adds an `efficiency(of, window)` operator. A draw can then test Kaufman's claim as a pre-registered pair. One rule follows a trend only at a high ratio, and the other follows it always. Each threshold counts as a trial (#7).

**Expect a null.** Aronson's 6,402 rules on the S&P 500 found none that survived White's Reality Check (`evidence-based-technical-analysis.md`). A noise filter on a trend rule is one more such rule. The repo's verdict counts its trials and deflates its Sharpe ratio, which the open text doesn't show the book doing.

**Most of the catalogue needs only prices.** Its trend, momentum, oscillator, breakout, seasonal and short-term chapters read only open, high, low and close, at daily or hourly bars. That is Yahoo's data, which the registry holds. The spreads, the carry trade and the Commitment of Traders data need other datasets.

**What would change this page.** The book's own system rules, with their test results, are in chapters that aren't open. A copy from the maintainer would let a later review list them for strategy drafts. This review doesn't ask for one, since #1302 is the one step that the open text supports.
