# Quantitative Momentum

**Citation.** Wesley R. Gray and Jack R. Vogel. *Quantitative Momentum: A Practitioner's Guide to Building a Momentum-Based Stock Selection System*. Wiley Finance, John Wiley & Sons, Hoboken NJ, 2016. ISBN 978-1-119-23719-8 (cloth). Both authors run Alpha Architect, an SEC-registered adviser: Gray founded it, and Vogel is its CFO and co-CIO. The firm sells momentum strategies, and the book's companion site offers a momentum screener. The book makes no conflict-of-interest statement and no funding statement. It releases no code or data.

**Status.** **Planned.** It is a fully specified candidate for the first strategy in the harness (#87). Its many tested variants bear on the trial ledger (#7) and the selection tests (#11), and its costs on #9. No code in the repo uses it yet.

**Read.** Read on 2026-11-27 from the maintainer's ebook copy, as text extracted by `pdftotext`. The ebook has no printed page numbers, so I cite chapters and tables. Two subagents read it in full. One read the front matter and chapters 1 to 5, the other chapters 6 to 9 and appendices A and B. I checked their quotes and headline numbers against the text and dropped one quote I couldn't find. The figures, and the two formula images, did not survive extraction. So I use no number that appears only in a figure, and I rebuilt the "frog-in-the-pan" formula from the prose. The bold marking significant coefficients in Table 8.6 was lost.

## Summary

**Claim.** Buying US mid- and large-cap stocks with the highest past-year returns beats the market over 1927 to 2014, and momentum is not growth investing. Choosing among winners those whose gains came smoothly, and rebalancing just before quarter-ends, improves the result further. The authors explain momentum by investors' underreaction, with career risk keeping arbitrageurs out.

**Method.** The final system (chapter 8, Figure 8.1, Table 8.1):

1. Universe: NYSE, AMEX and NASDAQ ordinary shares above the NYSE 40th percentile of market cap. Delisting returns follow Beaver, McNichols and Price (2007). The data are CRSP.
2. Generic momentum: total return over the past 12 months, skipping the most recent month. Keep the top decile.
3. "Frog in the pan" (Da, Gurun and Warachka 2014): FIP = sign(past return) × (% negative days − % positive days) over 252 trading days. Keep the half with the lowest FIP, the smoothest gains.
4. Seasonality: rebalance quarterly at the end of February, May, August and November, to hold through quarter-end window dressing.
5. About 50 stocks. Step 5 says equal weights, but every chapter 8 test is value-weighted and holds 43.9 stocks on average.

Costs: 1% management fee plus 0.20% per rebalance, 1.80% a year, flat. The S&P 500 benchmark is gross.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Table 5.5, top 50 of the largest 500, monthly to 12-month holds, gross | CAGR | 17.02% to 11.78% |
| Table 6.4, top decile split on FIP, value-weighted, 1927–2014, gross | CAGR: smooth half, rough half, all | 17.14%, 13.02%, 15.56% |
| Table 7.2, rebalance in Feb/May/Aug/Nov against overlapping | CAGR, Sharpe | 15.97% and 0.60, against 15.49% and 0.59 |
| Table 8.2, the system, net of 1.80% | CAGR, Sharpe, worst drawdown | 15.80%, 0.60, −76.97% |
| The same, generic momentum, net | CAGR, Sharpe, worst drawdown | 13.45%, 0.51, −75.81% |
| The same, S&P 500, gross | CAGR, Sharpe, worst drawdown | 9.92%, 0.41, −84.59% |
| Table 8.4, drawdowns | 2000–03 and 2008–09, system against S&P | −68.14% against −35.14%, −62.12% against −40.82% |
| Table 8.3, 2000s | CAGR, system against S&P | −3.58% against −0.68% |
| Table 8.6, four-factor regression | annual alpha, momentum loading | 0.85%, 0.55 |
| Chapter 9, rolling five years | worst CAGR gap to the S&P | about −15% a year, to June 2013 |
| Table 9.1, 50/50 with value, equal weights, net of 2%, 1974–2014 | CAGR, Sharpe, worst drawdown | 18.10%, 0.66, −60.16% |
| Chapter 5, Korajczyk and Sadka, quoted | capacity of momentum | about $5 billion |

On the four-factor model, the authors write that the system "does not provide any significant alpha" once generic momentum is in the model. In chapter 9 they write: "Nobody has the discipline to stick with the program—including us. We don't even invest our own capital this way."

My check: the system's Sharpe ratio of 0.60 over 88 years gives a t-statistic near 5.6 against zero, and generic momentum's 0.51 gives about 4.8.

## Where the claims go beyond the evidence

**The enhancements were chosen on the data that reports them.** FIP and the seasonality rule are picked with the 1927–2014 CRSP sample (Tables 6.4 and 7.2). The combined system is then reported on the same sample (Table 8.2). There is no holdout, no multiple-testing correction and no t-statistic on the gain over generic momentum. The authors say their choices were "not data mining run amok" because theory and published papers support them. They also say they ran "many additional tests and analysis not mentioned in this chapter".

**The gains over generic momentum are small and untested.** The seasonality rule adds 0.48 points of CAGR and 0.01 of Sharpe ratio, "at the margin" in the authors' words. With generic momentum in the regression, the alpha is 0.85% a year and, by the authors' own reading, not significant. The book rejects the 52-week-high and stop-loss variants as fragile. The seasonality gain is no larger than the differences that made them fragile.

**The variants tried are many, and not counted.** Table 5.5 alone is a grid of 72 portfolios, and the book recommends its best corner. Chapters 6 and 7 add splits and schedules, and appendix A adds about 15 to 20 more portfolios. The book gives no total.

**The tested system is not the described system.** Step 5 says about 50 stocks, equal-weighted. The chapter 8 tests are value-weighted with 43.9 stocks, and chapter 9 uses about 40 equal-weighted stocks. Several results rest on tables "not shown": the international tests, equal weights, and a five-factor run.

**Some claims contradict the book's own tables.**

- The smooth half has "lower drawdowns", but its worst drawdown (−74.60%) is deeper than generic momentum's (−73.90%) in Table 6.4.
- The system "protects capital better", but its worst drawdown (−76.97%) is deeper than generic momentum's (−75.81%) in Table 8.2.
- The system beat the S&P in seven of eight decades, but it lost to generic momentum in the 1940s.
- On skipping the last month, chapter 5 says including it adds noise, then calls including it "more reasonable".

**Costs and capacity are guesses.** The 1.80% is flat, with no turnover figure, no market-impact model and no tax drag for a quarterly strategy. The authors say the estimate "will vary wildly". The cost example in chapter 5 is applied to the quarterly and semiannual portfolios, not to the monthly one with the highest gross return.

**Survivorship and point-in-time data are barely discussed.** CRSP with delisting returns implies no survivorship bias, but the book doesn't say so, and it doesn't discuss look-ahead in the NYSE breakpoints.

**Inconsistencies in the text.** Appendix A says chapters 5 to 8 use 1974–2014, but chapters 6 to 8 use 1927–2014. Appendix B defines downside deviation over all negative months, but the Sortino ratio is labelled "MAR 5%". Table A1.10 labels its fourth column a 10% stop-loss, with the numbers of the 5% stop. Appendix A promises a section, "Do we even need stock selection momentum?", that isn't there.

**Credit.** The authors report net returns against a free benchmark and show the full 1927 sample with its crashes. They give the four-factor regression that removes their alpha. They state the drawdowns, the lost decade and their own failure to hold the strategy. They reject several variants for fragility and say why.

## Use in this repo

**A candidate strategy for the harness (#87).** The system is fully specified and uses only prices, so it can run on the repo's price datasets. It needs a stock universe with delisted names and point-in-time membership, as `crypto-survivorship-bias.md` argues for crypto. `registry/strategies/` holds no stock strategy yet. A first run of generic 12-1 momentum, then the two enhancements, would test the harness on a result with a long published record.

**#7: count every variant.** The book's search covers at least 72 grid portfolios and about 20 appendix portfolios, plus unreported tests. A repo version must log each lookback, skip, holding period, number of stocks, weighting and filter it tries. `novy-marx-multiple-signals.md` shows how fast combined filters inflate the search.

**#11: momentum survives, the enhancements may not.** Generic momentum's t-statistic of about 4.8 over 88 years clears any likely haircut (`backtesting-haircut-sharpe.md`). The enhancements add a Sharpe ratio of 0.09 and an insignificant four-factor alpha. #11 should test the gain over generic momentum, not over zero, with Ledoit and Wolf's test of a Sharpe difference (`sharpe-ratio-difference-test.md`).

**#9: costs need turnover.** A flat 1.80% hides the difference between monthly and quarterly rebalancing. #9 should charge each rebalance by size and liquidity, which matters for a strategy whose capacity the book puts near $5 billion.

**Decay.** Momentum was published in 1993, and the system lost to the S&P in the 2000s. `post-publication-decay.md` and `strategy-decay.md` give the expected fall after publication. A repo run should report the result before and after 1993 apart.

**Crashes and the stress report (#219).** The worst drawdowns came in 1929–32, 2000–03 and 2008–09, when losers rebounded. #219's crisis windows should include them.

**Paper trading (#32).** The book shows rolling five-year gaps of −15% a year to the S&P, and the authors don't hold the strategy themselves. A short forward test can't settle a strategy with that much relative pain. #32 should set the forward test's length against the strategy's own spread of five-year results.
