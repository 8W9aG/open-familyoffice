# Lazy Prices

**Citation.** Lauren Cohen (Harvard Business School and NBER), Christopher Malloy (Harvard Business School and NBER) and Quoc Nguyen (DePaul University). "Lazy prices". *Journal of Finance* 75(3), 2020, pp. 1371–1415. [doi.org/10.1111/jofi.12885](https://doi.org/10.1111/jofi.12885). The journal details come from Crossref. The open version is [NBER working paper w25084](https://www.nber.org/papers/w25084), September 2018, revised March 2019. Filings come from SEC EDGAR, returns from CRSP, accounting from Compustat, analyst data from I/B/E/S, and sentiment words from Loughran and McDonald's Master Dictionary. No code is shared, and no funding is disclosed.

**Status.** **Used.** The strategy `lazy-prices-sp100` (#928) tests this paper's Jaccard signal on the point-in-time S&P 100, from `sec-text` (#568). It was rejected (`registry/strategies/lazy-prices-sp100.md`). Over 2009–2026, the most similar minus the least similar members earned −0.07% a month before costs (t −0.36). Net of costs, the book lost 1.6% a year.

**Read.** Read on 2026-11-29 from the NBER working paper, revised March 2019, 90 pages with tables and appendix. The published version is paywalled, so its text may differ. I extracted the text. I read the abstract, Section II, Sections IV.A to IV.C and V.C, and Tables II and III in the source's own figures. I read the rest of Section V only in part, and didn't see the figures or the appendix tables.

## Summary

**Claim.** When a firm changes the text of its 10-K or 10-Q from the same report a year before, its stock underperforms over the next months. The market doesn't react when the filing is released. The return comes slowly, as later news reveals what the change meant.

**Method.**

- **Data.** Every 10-K, 10-K405, 10-KSB and 10-Q on EDGAR from 1995 to 2014. Tables that are mostly numbers, HTML, exhibits and embedded files are stripped out. The method follows Loughran and McDonald.
- **Similarity.** Each report is compared with the same report a year before. So a 10-K is compared with last year's 10-K, and a Q1 10-Q with last year's Q1 10-Q. Four measures: cosine, Jaccard, minimum edit distance and a simple side-by-side comparison.
- **Portfolios.** Each month, stocks are sorted into fifths on similarity, from the prior distribution. A stock enters in the month after its filing, and is held for 3 months. The strategy is long the most similar fifth and short the least similar fifth, rebalanced monthly. Both equal and value weights.
- **Tests.** Alphas against Fama–French 3 factors and a 5-factor model with momentum and liquidity. Fama–MacBeth regressions with known predictors, and the same sort on each section of the 10-K.

**Findings, as the source reports them.** Monthly, 1995 to 2014.

| Setting | Number | Value |
| --- | --- | --- |
| Long-short, equal-weighted, four measures (Table II) | 5-factor alpha | 0.27% to 0.45% |
| Long-short, value-weighted, four measures | 5-factor alpha | 0.34% to 0.51% |
| Long-short, value-weighted, Jaccard | 5-factor alpha, t-statistic | 0.46%, 3.44 |
| Long-short, Risk Factors section only (Table VII) | best alpha, t-statistic | 1.88%, 2.76 |
| Long-short, MD&A section only | alpha | 0.11% to 0.22% |
| Around the filing, days −10 to +10 (Figure 7) | return | none detectable |
| After the filing | when the return comes | gradually over 6 months, with no reversal |
| The least and most similar fifths (Table III) | mean market value | $3.5bn and $2.5bn |
| The least and most similar fifths | shorting fees, bp | 72 and 74 |

## Where the claims go beyond the evidence

**The headline is the best of many cells.** The abstract's "up to 188 basis points" is the best result for one section of the 10-K, from one weighting and one measure. The authors call the section results "suggestive but not definitive". The main result in Table II is 0.27% to 0.51% a month, about a quarter of the headline.

**Many specifications are trials.** Four similarity measures, two weightings, three factor models, and several sections each give a long-short result. One of the four, the simple comparison, has an equal-weighted excess return that isn't significant. Choosing among them on the same data is a trial each (#7).

**No trading costs.** The paper argues that limits to arbitrage don't explain the result: the short side is slightly larger, and its shorting fees are lower. But it doesn't subtract costs from the returns. A 3-month hold with monthly rebalancing turns over about a third of the book each month.

**The sample ends in 2014.** The paper was first circulated in 2010 (SSRN), and the published sample ends in 2014. So it gives no evidence after the idea was known.

**Credit.** The authors report all four measures and both weightings, the lack of an announcement effect, and a test that drops 2000, 2001, 2008 and 2009. They show the return isn't in small or hard-to-short stocks, and they mark the section results as suggestive.

## Use in this repo

**The signal and its alpha (point 1).** The tradable result is the value-weighted long-short, at 0.34% to 0.51% a month before costs, which is 4% to 6% a year. The short side carries more of it than the long side. The least-similar fifth has a negative alpha that persists. The most-similar fifth's alpha fades quickly (Figure 7, by the authors' account).

**EDGAR text and the measures as trials (point 2).** The repo's EDGAR fetcher (`fetchers.sec_edgar`) stores only corporate events, such as delistings, at their acceptance time. #568 would add the text of each 10-K and 10-Q by section, with the acceptance time as the known time. The comparison must use only the filing a year before, as known at that time. A 10-K/A is a new vintage, not a replacement. A strategy here should fix one measure and one weighting in advance: value-weighted Jaccard, the paper's middle case. The others count as trials (#7).

**When the return comes, and costs (point 3).** Nothing happens at the filing. The return builds over the next 6 months, and the paper holds each stock for 3. So the strategy is monthly, with a holding period of a quarter. The paper charges no costs. About a third of the book turns over each month. So a round trip of 10 basis points costs about 0.4% a year on each side, or 0.8% for both. That is my estimate, and it is small beside 4% to 6% a year. The short side also pays a borrow fee. Table III gives 72 to 92 basis points, but doesn't state the period.

**Later work and decay (point 4, #65).** The paper's sample ends in 2014, and I didn't read later tests of it. The repo's decay reviews give a prior. `post-publication-decay.md` finds that US stock predictors earn 58% less after publication. `strategy-decay.md` finds a loss of about half the Sharpe ratio. Applying them here is my step, not the papers'. A strategy here should expect about half the paper's alpha after 2014, before it is the expected return in a verdict.

**Tone, from #417.** The paper uses Loughran and McDonald's word lists to classify the sentiment of a change. `loughran-mcdonald-dictionaries.md` reviews those lists. Tone alone has a weak effect, so it is most useful here as a way to classify a change.
