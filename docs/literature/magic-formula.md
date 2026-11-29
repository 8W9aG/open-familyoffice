# The Little Book That Beats the Market (the Magic Formula)

**Citation.** Joel Greenblatt. *The Little Book That Beats the Market*. Wiley, 2006, revised in 2010 as *The Little Book That Still Beats the Market*. Greenblatt runs Gotham Asset Management, and his site, [magicformulainvesting.com](https://www.magicformulainvesting.com/), offers a free screener for the formula and promotes Gotham's funds. **This page doesn't review the book.** The book has no open copy, so the page reviews Greenblatt's own account of the formula on his site, and two independent tests:

- Marcel Schwartz and Matthias X. Hanauer, "Formula investing", *Journal of Portfolio Management* 51, 2025, pp. 28–50, [doi.org/10.3905/jpm.2025.1.691](https://doi.org/10.3905/jpm.2025.1.691), and [SSRN 5043197](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5043197).
- Wesley Gray and Tobias Carlisle's tests in *Quantitative Value* (2012), as the [CFA Institute's review](https://blogs.cfainstitute.org/blog/2013/05/16/quant-magic-a-book-review-of-quantitative-value-by-wesley-gray-and-tobias-carlisle/) of that book reports them.

**Status.** **Planned.** #589 adds the XBRL fields that the formula needs, and #425 builds strategies from the literature. No code in the repo uses the formula yet.

**Read.** Read on 2026-11-29. A `web-fetch` subagent read Greenblatt's site: its home, how-it-works, FAQ and about-the-book pages. I read the how-it-works page and the CFA review myself. Schwartz and Hanauer's paper is on SSRN, which refuses automated downloads, and the journal is paywalled. So I read their abstract and long quotes from the paper on [Quantpedia](https://quantpedia.com/out-of-sample-test-of-formula-investing-strategies/), not the paper. Gray's own Alpha Architect posts refused automated reads (HTTP 403), so his figures here come from the CFA review. The book wasn't read.

## Summary

**Claim.** Greenblatt says a simple rule, buying cheap stocks of good companies and holding them for a year, beats the market over time. The independent tests agree that the formula beats the market, but by much less than the book reports, and with long periods of underperformance.

**Method, as Greenblatt's site describes it.**

- **The idea.** Rank stocks on cheapness and on quality, and buy those that rank well on both. The site describes them as "stocks with low P/E ratios ('cheap stocks') that also achieve high returns on capital ('good companies')". Both come after "some slight accounting adjustments". The CFA review gives the two measures: earnings yield, EBIT / enterprise value, and return on capital, EBIT / (net fixed assets + working capital).
- **Universe.** "U.S. listed equities", without "financial industry stocks or utilities". The FAQ suggests a market value over $1 billion, as advice, not a filter.
- **Portfolio.** "At least 20" stocks, in "equal dollar amounts". Hold each "for approximately one year".
- **Taxes.** "Sell any losses before the one year holding period is reached", and hold gains past a year.
- **Returns.** None of the site's pages state a return figure.

**Findings, as the sources report them.**

| Setting | Number | Value |
| --- | --- | --- |
| Gray and Carlisle, 1974–2011 (CFA review) | the formula against EBIT/EV alone, a year | EBIT/EV ahead by more than 2 points |
| The same | EBIT/EV alone, a year | 15.95% |
| The same | Sharpe ratio, the formula against their own model | 0.55 against 0.74 |
| Schwartz and Hanauer, four formulas, about 60 years | top-minus-bottom decile, a year | 5.6% to 6.4% |
| The same | CAPM alpha of top-minus-bottom, a year | 7.0% to 12.2% |
| The same | the formula, alpha after common factors | highest of the four |
| The same, 2000–2022 | the formula, 40 stocks, capped value weights | highest raw return of the four |
| The same, after 2000 | all four formulas | "some performance decay" |
| The same, 2018–2020 | all four formulas | "substantial relative drawdowns" |

The issue cites Gray as reporting 13.8% a year against the book's 30.8%. Search results attribute that comparison to a 2011 Alpha Architect post, which I couldn't read. So it is unverified here.

## Where the claims go beyond the evidence

**The book's figures are the author's.** The book's backtest isn't open, and its method isn't on the author's site. Independent tests find much lower returns. Gray and Carlisle report that EBIT/EV alone did better than the formula, which suggests the quality ranking added nothing in their test.

**The author sells the strategy.** Greenblatt's site promotes Gotham's funds beside the screener. The rule may still work, but the case for it is made by someone with an interest in it.

**The formula is factor exposure.** Schwartz and Hanauer find that the formulas work "primarily by providing efficient exposure to well-established style factors", such as value, profitability and momentum. So the formula is a cheap way to hold known factors, not a new source of return.

**Credit.** Greenblatt's rule is fully stated and simple enough for an investor to run. The independent tests are on long samples and report the formula's periods of underperformance.

## Use in this repo

**The rule, and point-in-time data (point 1, #589).** A strategy unit could rank on EBIT / enterprise value and EBIT / (net fixed assets + working capital). It would hold the top 20 to 30 at equal weight and rebalance yearly, or quarterly here. The inputs and their status in `registry/datasets/sec-xbrl.yaml`:

- **Working capital:** current assets and current liabilities are already fields.
- **EBIT, cash, debt and shares:** #589 adds operating income, cash, short-term debt and shares outstanding. Long-term debt is already a field.
- **Net fixed assets:** not in #589. I've asked there for `PropertyPlantAndEquipmentNet`.

Enterprise value also needs the price, from Yahoo. Each XBRL value is known from the day after its filing, so the ranks are point in time. But XBRL starts around 2009, and Yahoo has no delisted stocks. So a test here would cover about 15 years of listed survivors, much less than the independent tests.

**The independent tests and decay (point 2, #65).** The peer-reviewed test, Schwartz and Hanauer, finds the formula beats the market but decays after 2000, with large relative losses in 2018 to 2020. That fits the decay reviews (`post-publication-decay.md`, `strategy-decay.md`), which suggest halving a published return.

**Value and quality (point 3, #399, #393).** Earnings yield is a value factor and return on capital a quality factor. `quality-minus-junk.md` finds quality earns returns after the usual factors. Gray and Carlisle find the formula's quality half added nothing over EBIT/EV, in their test. Schwartz and Hanauer find the formulas are mostly factor exposure. `jkp-replication-crisis.md` finds that value and quality factors replicate. So the formula is a fair test of two factors that replicate, not of a new idea.

**Universes as trials (point 4, #7).** The minimum market value, the excluded sectors, the number of stocks, the weighting and the rebalance date are each choices. A test here would fix them in advance from Greenblatt's site: US stocks over $1 billion, no financials or utilities, 30 stocks, equal weights, yearly. Every other version tried counts as a trial.
