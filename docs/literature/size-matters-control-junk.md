# Size Matters, if You Control Your Junk

**Citation.** Clifford Asness, Andrea Frazzini, Ronen Israel, Tobias J. Moskowitz and Lasse H. Pedersen. "Size matters, if you control your junk". *Journal of Financial Economics* 129(3), 2018, pp. 479–509. [doi.org/10.1016/j.jfineco.2018.05.006](https://doi.org/10.1016/j.jfineco.2018.05.006). It is open access under CC BY 4.0. All five authors are at AQR Capital Management. Moskowitz is also at Yale and the NBER. Pedersen is also at Copenhagen Business School, NYU Stern and the CEPR. The paper says that AQR "may or may not use the ideas in this paper." Moskowitz thanks CRSP for financial support at the start of the project. The journal received the paper on 29 June 2016 and accepted it on 23 March 2017. It went online on 15 June 2018. Pedersen's site dates the working paper to January 2015. The issue's citation is correct. The paper gives no code. The QMJ factor is at [aqr.com](https://www.aqr.com/library/data-sets/quality-minus-junk-factors-monthly), and SMB, HML and UMD are in Ken French's library.

**Status.** **Planned.** #2553 reruns the paper's main regression after its sample ends, with data the repo has. A rule that holds small, high-quality companies needs a universe of all US stocks first (#1688). #2554 adds `IJR` as a tradable form to set beside `IWM`.

**Read.** Read on 2026-12-10 from the publisher's PDF, 31 pages, which the maintainer supplied. I extracted it with `pdftotext` and read the whole body and the tables myself. I checked the rows of Tables 2, 3, 6, 8 and 9 against the page layout, because the plain extract mixes the columns. The figures came through as axis labels only, so I use no number from a figure. I did not read the online appendix (Tables OA1 and OA2, Figures OA1 to OA5).

## Summary

**Claim.** Small stocks are junky on average: they are less profitable, less safe and slower-growing than large ones. So the usual size factor is long size and short quality, and the two premiums cancel. Controlled for quality, a size premium appears that is stable over time, not only in January, not only in microcaps, and present in 24 countries.

**Method.**

- **Data:** US common stocks on CRSP and Compustat (share codes 10 and 11), July 1926 to December 2012, with delisting returns. Compustat Global for 23 other developed markets, January 1983 to December 2012. The quality sample, where QMJ exists, is July 1957 to December 2012.
- **The size factor:** the Fama–French SMB from Ken French's library. Stocks are split at the NYSE median size each June, and sorted into three book-to-market groups. SMB is the mean of the three small portfolios less the mean of the three big ones. Size deciles use NYSE breakpoints and value weights.
- **The quality factors:** QMJ (Asness, Frazzini and Pedersen) and its four parts, profitability, growth, safety and payout. A 2017 version of QMJ drops payout. Also RMW and CMA (Fama and French), BAB, and CRED. CRED is a new factor: long firms with debt rated A or better, short firms rated C or worse.
- **The control:** a regression of SMB on the market, the market lagged a month, HML, UMD and a quality factor. The alpha is the size premium controlled for quality. A second form, SMBQ, is the mean of the five small-minus-big spreads within the quintiles of quality.
- **Other tests:** 25 portfolios on size and quality, and size by book assets, sales, book equity, PP&E and employees. SMB within 30 industries, and in 23 other countries. Shorting costs from Markit (2010 to 2016), analysts' dispersion from 1980, and bid-ask spreads and market impact from 2000.

**Findings, as the source reports them.** Monthly, in percent, gross of costs, with t-statistics in brackets.

| Setting | Measure | Without the quality control | With it |
| --- | --- | --- | --- |
| Table 1, SMB, 1926–2012 | mean | 0.23 [2.27] | |
| The same | mean in January / in February to December | 2.30 [6.50] / 0.04 [0.41] | |
| Table 1, SMB, 1980–1999 ("embarrassment") | mean | −0.04 [−0.23] | |
| Table 1, SMB, global ex US, 1986–2012 | mean | 0.13 [0.91] | |
| Table 2, SMB on the market, its lag, HML and UMD, 1957–2012 | alpha | 0.14 [1.23] | 0.49 [4.89] with QMJ |
| The same | loading on QMJ, and R² | | −0.74 [−15.09], R² 0.15 to 0.37 |
| The same, QMJ's parts | alpha with profitability / growth / safety / payout | | 0.42 [3.95] / 0.20 [1.80] / 0.35 [3.53] / 0.44 [4.60] |
| Table 2, 1963–2012 | alpha with RMW and CMA | 0.16 [1.31] | 0.33 [2.82] |
| Table 2, 1931–2012 | alpha with BAB | 0.07 [0.72] | 0.23 [2.50] |
| Table 2, 1987–2012 | alpha with CRED | 0.05 [0.27] | 0.35 [2.12] |
| Table 2, Panel C, 1957–1979 / 1980–1999 / 2000–2012 | alpha with QMJ | 0.25 [1.52] / −0.11 [−0.64] / 0.54 [2.06] | 0.57 [4.00] / 0.50 [3.06] / 0.89 [4.04] |
| Table 3, SMBQ, 1957–2012 | mean | | 0.42 [3.18] |
| Table 3, Panel B | mean a year and Sharpe ratio, SMB / SMBQ | 2.7%, 0.26 | 5.0%, 0.39 |
| Table 3, smallest less biggest quintile | in the junk quintile / the quality quintile | 0.23 [1.21] / 0.44 [2.87] | |
| Table 3, excess return | small quality / big quality / small junk | 0.97 [4.55] / 0.53 [3.23] / 0.35 [1.18] | |
| Table 4, 1957–2012 | alpha in January / outside January | 2.09 [5.59] / −0.04 [−0.32] | 1.57 [4.74] / 0.38 [3.62] |
| Table 5, size decile 1 less 10, 1957–2012 | alpha, by book assets / by market value | 0.17 [0.96] / 0.04 [0.20] | 0.83 [5.98] / 0.64 [4.21] |
| Section 3.6, SMB ex US, with RMW and CMA | alpha | 0.11 [0.99] | 0.29 [2.38] |
| Table 9, SMB, 1957–2012, no lagged market | alpha / with IML / with IML and LIQ | 0.20 [1.70] / −0.19 [−2.70] / | 0.65 [6.64] / 0.16 [2.72] / 0.12 [2.03] |

The alpha rises with QMJ in every one of the 30 industries, and in 23 of 24 countries. Ireland is the exception, with a change near zero. The 25 size-quality portfolios reject the four-factor model (GRS F = 4.37). With QMJ added, the model is not rejected (F = 1.54).

**Costs and liquidity, as the source reports them.**

| Table | Measure | Smallest quintile | Biggest quintile |
| --- | --- | --- | --- |
| Table 8, 2000–2012 | half bid-ask spread, % of the price | 2.5 to 3.8 | 0.1 |
| The same | market impact a dollar traded, $1 billion fund, bps | 33.0 to 38.2 | 4.4 to 6.6 |
| Table 6, 2010–2016 | Markit borrow score (1 to 10), junk / quality | 4.4 / 1.3 | 2.3 / 1.0 |
| The same | lendable shares, % of market value, junk / quality | 3.1 / 17.3 | 3.3 / 23.6 |

The spread and the impact vary with size, but hardly with quality. The authors conclude that liquidity "can help explain most, or perhaps even all, of the size effect, even when controlling for quality." The paper gives no turnover and no return net of costs.

## Where the claims go beyond the evidence

**The resurrected premium is an alpha, not a portfolio.** The headline 0.49% a month is SMB's intercept with a QMJ loading of −0.74 removed. To earn it, an investor holds SMB and about 0.74 of QMJ, with the market, HML and UMD hedged out. That is five long-short factors, each with a short leg in small stocks. SMBQ is a portfolio, but it earns 0.42%, and it still has a correlation of −0.31 with QMJ.

**No return is net of costs, and the costs are large.** In the smallest quintile, the cost a dollar traded is about 34 bps (Table 8). SMBQ earns 0.42% a month. The paper reports no turnover, so a reader can't compute the net premium. Frazzini and coauthors fit the impact model on stocks in the top 60% by size. Footnote 19 says that its estimates for microcaps "could be less accurate."

**Liquidity takes most of it back.** With the two liquidity factors added, the alpha falls from 0.65% to 0.12% (t = 2.03, Table 9). The authors say so in the text and in the conclusion. So the paper resurrects a premium for small, illiquid stocks. It does not show a premium that an investor can collect at low cost.

**The sample ends in 2012, before the working paper.** The working paper appeared in 2015, and the paper in 2018. Every US number is in sample. The international tests and the BAB test before 1957 are the out-of-sample evidence that the authors offer. Before 1957, BAB raises the alpha from 0.03% to 0.16%, which is not significant (footnote 11).

**The subperiods were chosen after the fact.** The text calls the golden age, the embarrassment and the resurrection "chosen ex post precisely for this purpose." Their alphas with QMJ (0.57%, 0.50%, 0.89%) are close. But a test on periods chosen to show the most variation is not a test of stability.

**Many controls, one paper.** The paper tries QMJ, its four parts, QMJ 2017, RMW and CMA, BAB and CRED, in four samples. Each raises the alpha, which is the authors' argument for robustness. The controls are not independent: they share data and authors, and Table 2 shows that they overlap. Footnote 8 cites Harvey, Liu and Zhu's bar of t = 3. The authors note that a conditional strategy could need a higher bar. Credit to them for that.

**Compustat is not point in time.** The QMJ inputs come from annual files that overwrite restated values. The paper does not state the lag from a fiscal year's end to its use. The `quality-minus-junk.md` review says that QMJ uses the accounts from June of the next calendar year.

**Table 8's two panels disagree.** Panel A gives the smallest quintile a half-spread of about 3%, or 300 bps. Panel B's cost includes "one half of the effective bid-ask spread", but it is only about 34 bps in total. An effective spread can be smaller than a quoted one, but the paper doesn't explain a gap of this size.

**Table 1's caption and its text disagree.** The caption calls the mean and the standard deviation "annualized." The text reads the same 0.23% as "23 basis points (bps) per month." The values are monthly: Table 3 gives SMB 2.7% a year over a shorter span.

## Use in this repo

**The claim, and how the paper measures quality (point 1).** The paper's quality is AQR's QMJ, which [Quality Minus Junk](quality-minus-junk.md) reviews. Its parts are profitability, growth, safety and payout, each a z-score of ranked inputs. The 2017 version drops payout. The size result holds with any one part alone, but growth gives the weakest alpha (0.20%, t = 1.80). Profitability alone gives 0.42%. So a rule built on profitability alone keeps most of the effect, by the paper's own numbers.

**A rule for small, high-quality companies (point 2).** `IWM`'s report (section 7) proposes one: rank small companies by gross profitability, and hold the top third. The paper supports the idea, with three changes:

- **Hold it beside a large-company quality rule, not alone.** Table 3's small-quality portfolio earns 0.97% a month and the big-quality one 0.53%. The spread, 0.44%, is the size premium within quality. A long-only small-quality book also holds the market and the illiquidity risk.
- **Compare it with `IWM`, net of costs.** The gap is the claim. Small quality beat small junk by 0.62% a month (Table 3), but the paper charges no costs.
- **Count the trials.** The paper tries about ten controls. A repo run that tries profitability, then QMJ, then the safety part, has three trials (#7).

**What `sec-xbrl` gives.** Since #589, `sec-xbrl` has the QMJ inputs, from `assets` and `cogs` to `retained_earnings` and `shares_outstanding`. Each value is public from its filing date, so the repo's version is point in time, as the paper's is not. The market value is `shares_outstanding` times the price from `yahoo-finance`. XBRL starts in about 2009. The growth part needs five years of history, so a full score starts in about 2015.

**The universe is what's missing.** No registered universe holds the small companies. `gross-profitability-sp100` and `piotroski-f-score-sp100` both use the S&P 100. Their loading on SMB is near zero or negative: −0.11 (standard error 0.02) for gross profitability on the Carhart factors (`backtests/gross-profitability-sp100.json`). So no rule in the registry can see the size premium that the paper describes. A small-company rule needs all US stocks as known then, below a size cut. #1688 builds that list from Alpha Vantage's `LISTING_STATUS`, and its coverage check says that a screen should start in 2015. The paper's NYSE median would need each company's exchange as known then, which the registry doesn't have.

**A cheap form to test first (#2554).** The S&P SmallCap 600 needs positive earnings for admission, so `IJR` is a small-company fund with a rough junk screen. This is the reviewer's idea, not the paper's. It tests nothing that the paper claims, because the indices differ in other ways. But it trades, it is cheap, and it needs no universe.

**Costs.** The paper's Table 8 bears on the cost model (#9). In the smallest quintile, the cost is 34 bps a dollar by Panel B, and the quoted half-spread is about 3% by Panel A. Either is far above the cost for the biggest quintile, 4 to 7 bps. A small-company rule must use a cost by size, not one rate for all stocks. The borrow scores (Table 6) say the same for a short leg. The small, junky stocks cost the most to borrow and have the fewest shares to lend.

**Evidence after publication (point 3).** The paper has none: its data end in 2012. The repo can test it. `french-library` has `ff3.SMB`, `ff3.HML`, `ff3.Mkt-RF` and `mom.Mom`, and `aqr-data-library` has `qmj.USA`. #2553 reruns Table 2 on 1957–2012 as a check, and on 2013 onward as the test. `post-publication-decay.md` predicts a fall of about 58% after publication. It also says that decay is smaller where trading costs more. Small stocks are where trading costs most, so the decay here could be less than average.

**What this says about `IWM`.** `IWM` earned 8.34% a year at a volatility of 23.78%, and ended where `SPY` did from 2000 (`docs/tickers/IWM.md`). The Russell 2000 holds the junk with the quality, so the paper predicts this result. The paper's SMB earned 0.54% a month from 2000 to 2012 before its control (Table 2, Panel C). That is a long-short factor with value tilts, not an index fund, so the two numbers don't conflict.
