# Giving Content to Investor Sentiment: The Role of Media in the Stock Market

**Citation.** Paul C. Tetlock (McCombs School of Business, University of Texas at Austin). "Giving Content to Investor Sentiment: The Role of Media in the Stock Market." *The Journal of Finance* 62(3), June 2007 (online May 8, 2007), pp. 1139–1168. [doi.org/10.1111/j.1540-6261.2007.01232.x](https://doi.org/10.1111/j.1540-6261.2007.01232.x). Working paper also circulated on [SSRN 685145](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=685145). The author acknowledges funding from the National Science Foundation, Harvard University, and the University of Texas at Austin. Text data come from Dow Jones Newswires (*The Wall Street Journal* "Abreast of the Market" column), scored with Harvard's General Inquirer program. Market data come from WRDS, CRSP, NYSE, Global Financial Data (intraday Dow levels), and Kenneth French's daily factor library. The paper links no replication code.

**Status.** **Planned.** Directly informs the market psychology work in #812, the point-in-time emotion series in #965, and the strategy tests in #966. No code or strategy depends on it yet.

**Read.** Read on 2026-12-01 from the 51-page open-access author manuscript PDF (available at [chesler.us](http://chesler.us/resources/academia/Investor%20Sentiment.pdf)). This draft cites Baker and Wurgler (2006) as "forthcoming" and matches the published June 2007 *Journal of Finance* article in structure and topic. I read all five sections (Introduction through Conclusion), the Appendix, Endnotes 1–30, Tables I–IX, and the captions of Figures 1 and 2 verbatim. I did not read the paywalled Wiley typeset PDF, so copy-edited table entries in the final journal version may differ slightly. I also did not inspect the plotted curves in Figures 1 and 2 beyond their text captions.

## Summary

**Claim.** Daily pessimism in *The Wall Street Journal*'s "Abreast of the Market" column predicts temporary downward pressure on Dow Jones Industrial Average returns. Prices then reverse over the next four trading days. Extreme positive or negative column tone also predicts higher NYSE trading volume, while high pessimism predicts slower, non-reversing declines in small-cap returns (`SMB`).

**Method.**

- **Text sample and dictionary.** Daily *Wall Street Journal* "Abreast of the Market" columns from January 2, 1984 to September 17, 1999 (`N = 3,709` trading-day observations in Tables II–IX). The General Inquirer (GI) Harvard IV-4 program counts daily word percentages across 77 psychosocial categories, including `Negative` (2,291 words) and `Weak`. Tetlock demeans every category by day of the week using only the prior calendar year's means to avoid look-ahead bias.
- **Rolling out-of-sample PCA.** Each year `t − 1` (~250 trading days), principal components analysis extracts the first eigenvector across all 77 demeaned GI categories. Applying those year `t − 1` weights to year `t` daily word counts creates the daily **pessimism factor** (`BdNws`, average first eigenvalue `6.72`). The paper also tests two single GI categories (`Negative` and `Weak`), which each explain over 57% of the pessimism factor's variance.
- **Regressions and controls.** Vector autoregression equations (1)–(4) run OLS with five daily lags of Dow returns (`Dow`), sentiment (`BdNws`), and detrended log NYSE volume (`Vlm`, minus its 60-day average). Exogenous controls add five lags of detrended squared Dow residuals (minus their 60-day average), day-of-week and January dummies, and an October 19, 1987 crash dummy. Standard errors use Newey–West (1987) with five lags.
- **Cross-checks and timing guards.** Table V replaces Dow returns with Fama–French daily `SMB`. Tables VI and VII shorten the dependent window to 10 a.m.–close using Global Financial Data intraday Dow levels and after-morning NYSE volume. Table VIII lags sentiment by two to six days (`>24` hours) for `SMB`, and Table IX splits the sample into 1984–1991 and 1992–1999.
- **Hypothetical trading strategy.** Over 1985–1999 (`3,700+` trading days), the paper orthogonalizes day-of-week-demeaned `Negative` words to five lagged Dow returns. When the residual lands in the bottom third of the prior year's distribution, the rule buys the Dow index for one day. When it lands in the top third, the rule shorts the Dow for one day at zero transaction cost.

**Findings, as the source reports them.** Effects are per 1-SD increase in sentiment (bps for returns, `%` for detrended log volume), except Table III (SD of sentiment per +1% Dow return). P-values come from Newey–West 5-lag `χ²` tests.

| Setting | Metric | Pessimism / Negative / Weak |
| --- | --- | --- |
| Table I, 1984–1998 (yearly PCA loadings) | Pairwise factor correlation | Mean `0.96` (`r² = 0.91`), min `0.87` in table (`0.80` in text) |
| Table II, 1984–1999 (`N = 3,709`, Dow daily) | Lag 1 `BdNws_{t−1}` (bps) | `−8.1` (`t = 3.94`) / `−4.4` / `−6.0` |
| Table II, 1984–1999 (Dow daily) | Joint `χ²(5)` (p-value) | `20.0 (0.001)` / `20.8 (0.001)` / `26.5 (0.000)` |
| Table II, 1984–1999 (Dow daily) | Reversal sum lags 2–5 (bps, p) | `+6.8 (0.044)` / `+9.5 (0.004)` / `+10.7 (0.002)` |
| Section III, residual Dow variance explained | Five lags of pessimism vs controls | `1.52%` vs `0.16%` Dow, `0.30%` volume, `0.17%` dummies |
| Table III, 1984–1999 (Dow → next-day tone) | Lag 1 `Dow_{t−1}` (SD/%, joint p) | `−5.8 (0.006)` / `−7.6 (0.015)` / `−5.6 (0.033)` |
| Table IV, 1984–1999 (log NYSE volume, %) | `\|BdNws_{t−1}\|` (joint `χ²(5)` p) | `+1.34 (0.000)` / `+1.51 (0.022)` / `+1.34 (0.058)` |
| Table IV, 1984–1999 (log NYSE volume, %) | Direct `BdNws_{t−1}` (joint `χ²(5)` p) | `−0.80 (0.256)` / `−0.18 (0.823)` / `−0.80 (0.009)` |
| Table V, 1984–1999 (Fama–French `SMB`, bps) | 5-day sum lags 1–5 (p, joint p) | `−4.6 (0.019, 0.034)` / `−5.6 (0.001, 0.008)` / `−5.9 (0.020, 0.018)` |
| Table VI, 1984–1999 (10 a.m.–close Dow, bps) | Lag 1 / reversal lags 2–5 (p) | `−6.2 / +5.4 (0.058)` / `−3.7 / +5.6 (0.021)` / `−4.5 / +7.3 (0.009)` |
| Table VII, 1984–1999 (after-morning volume, %) | `\|BdNws_{t−1}\|` (joint `χ²(5)` p) | `+1.17 (0.000)` / `+1.51 (0.035)` / `+1.34 (0.137)` |
| Table VIII, 1984–1999 (`SMB` lags 2–6, bps) | Sum lags 2–6 (p, joint p) | `−6.7 (0.002, 0.014)` / `−6.8 (0.000, 0.005)` / `−8.0 (0.000, 0.005)` |
| Table IX, 1984–1991 subperiod (Dow, bps) | Lag 1 (joint p) / rev. sum (p) | `−0.5 (0.316) / −2.1 (0.681)` / `+3.1 (0.099) / +5.2 (0.234)` / `−0.1 (0.098) / +8.0 (0.183)` |
| Table IX, 1992–1999 subperiod (Dow, bps) | Lag 1 (joint p) / rev. sum (p) | `−13.6 (0.000) / +11.7 (0.010)` / `−10.9 (0.000) / +9.5 (0.018)` / `−9.8 (0.000) / +11.3 (0.007)` |
| Section III.E, 1985–1999 trading rule (`Negative`) | 1,281 buys / 1,254 sells (zero-cost) | `+7.1` / `+1.7` bps/day, mean `+4.4` bps/day (`7.3%/yr`), 12/15 years > 0 (`p = 0.018`) |

## Where the claims go beyond the evidence

**The headline effect is absent in the first half of the sample.** Table IX splits the 16-year sample in two. During 1984–1991, lag-1 Dow return coefficients are `−0.5`, `+3.1`, and `−0.1` bps, with joint p-values of `0.316`, `0.099`, and `0.098`. Reversal sums in 1984–1991 are also insignificant (`p = 0.681`, `0.234`, `0.183`). Nearly the entire full-sample result comes from 1992–1999 (`−13.6`, `−10.9`, `−9.8` bps, joint `p = 0.000`). The sample also ends in September 1999, before electronic news feeds and algorithmic trading took over.

**One newspaper column and one general-purpose psychosocial dictionary.** All text comes from a single U.S. recap column (*WSJ* "Abreast of the Market") scored with the 1966-era Harvard IV-4 General Inquirer dictionary. Bag-of-words counts miss negation and context, as the Appendix admits. As [loughran-mcdonald-dictionaries.md](loughran-mcdonald-dictionaries.md) later proved, `73.8%` of Harvard IV-4 negative words in 10-Ks are neutral financial terms like *liability*, *tax*, or *depreciation*.

**The trading strategy charges zero costs, spreads, or short-term taxes, and may leak first-stage weights.** The benchmark strategy executes `2,535` trades across 15 years (`~169` round trips per year) for `4.4` bps per trade (`7.3%/yr`). It loses money in 1986, 1988, and 1990. The paper reports no Sharpe ratio, maximum drawdown, or net return. Prior-year tertile cutoffs and day-of-week means avoid look-ahead. However, the text does not state whether Tetlock fitted the first-stage regression of `Negative` words on five lagged Dow returns out-of-sample or over 1984–1999.

**Multiple tests with no multiplicity control.** The paper runs three sentiment definitions across seven regression specifications and two subperiods without adjusting p-values for testing multiple dictionaries or lags. The choice to inspect `Negative` and `Weak` also follows from seeing which GI categories loaded highest on the pessimism factor in the same 1984–1999 dataset.

**Internal inconsistencies in the author manuscript.** Reading the 51-page manuscript verbatim reveals seven small discrepancies that Wiley's copy-editors may or may not have fixed:

1. Page 14 cites the Table II joint p-value as `0.006`, while Table II prints `0.001`.
2. Page 14 reports the unconditional daily Dow mean as `5.4` bps, while page 26 states `6.3` bps.
3. Table II prints `Sum of 2 to 5 = 9.5` for `Negative`, whereas the printed lags `3.6 − 2.4 + 4.4 + 2.9` sum to `8.5`.
4. Table I's text states a minimum pairwise yearly correlation of `0.80`, whereas the printed matrix minimum is `0.87` (1992 vs 1996).
5. Table VI labels its one-restriction reversal test `χ²(5)` instead of `χ²(1)`.
6. Table IX's caption prints `"Each regression is based on 3,709 observations"` even for the two half-sample splits, and prints `χ²(1) = 10.7` with `p = 0.018` for 1992–1999 `Negative` reversal (a `χ²(1)` of `10.7` has `p = 0.001`).
7. Endnote 30 cites `Baker and Wurgler (2005)` while the References list `Baker and Wurgler (2006, forthcoming)`.

**Credit.** Unlike [baker-wurgler-investor-sentiment.md](baker-wurgler-investor-sentiment.md), Tetlock explicitly builds his PCA loadings and day-of-week means out-of-sample on prior-year data (`t − 1`). He tests intraday 10 a.m.–close returns and `>24`-hour lags to rule out stale-news timing. He also states plainly in Section III.E that bid-ask spreads, price impact, and short-term capital gains taxes can wipe out the `4.4` bps/trade break-even.

## Use in this repo

**Point-in-time rolling normalization as a template (#965).** Tetlock's prior-year day-of-week demeaning and prior-year PCA (`t − 1` weights applied to year `t`) give a clean blueprint for #965's point-in-time emotion series. Unlike full-sample PCA, this design respects `open_familyoffice/store/pointintime.py` and `Store.as_of`. Any orthogonalization of text tone to lagged returns in #965 or #966 must also fit its first-stage regression strictly on trailing data, verified by `open_familyoffice/evaluation/oracle.py`.

**Finance-specific dictionaries already sit in our GDELT feed (#963, #966).** Tetlock relied on Harvard IV-4 because finance-specific lexicons did not yet exist. Our registered `registry/datasets/gdelt.yaml` (#963, forward-only from 2026-12-01) already stores 16 GCAM emotion dimensions spanning WordNet Affect 1.1, LIWC, and Loughran–McDonald. In #966, we can compare Loughran–McDonald finance negative tone against general psychosocial negativity on the same GDELT articles. That test checks whether Tetlock's signal improves or vanishes under finance dictionaries.

**Separate short-horizon pressure from multi-day reversal and small-cap drift (#812, #966).** Tetlock's evidence points to two distinct horizons. Liquid large caps show a one-day negative shock that reverses over days 2–5. Smaller stocks (`SMB`, lags 2–6) show a slower five-day negative drift that does not reverse within a week. For #966, any daily news-tone backtest should pre-register both horizon hypotheses rather than fitting lags post hoc. It should also test liquid ETFs and smaller liquid stocks separately.

**Daily turnover and cost hurdle (`costs.py`, `spreads.py`, `tax.py`, #966).** A `4.4` bps/trade gross edge with ~170 trades per year sits near real spread and commission break-even, even on index futures. Daily switching also triggers short-term capital gains taxes. Any daily GDELT or Wikipedia strategy tested in #966 must run through `open_familyoffice/evaluation/harness.py` under `ibkr-us-stocks` or `ibkr-us-futures` with lagged spreads (`open_familyoffice/costs/spreads.py`), volume caps (`open_familyoffice/costs/fills.py`), and after-tax accounting (`open_familyoffice/costs/tax.py`). Lower-turnover aggregations (weekly emotion averages or extreme-decile triggers) belong in the pre-registered trial family (`open_familyoffice/evaluation/trials.py`) so `open_familyoffice/evaluation/stats/selection.py` deflates all tested variants together.

**Timing guard against recap-column reverse causality (#965, #966).** Table III shows that past Dow returns strongly predict next-day media pessimism (`−5.8%` to `−7.6%` of 1 SD per +1% return). News articles summarize yesterday's market. In #965, every GDELT observation must carry its exact publication or availability timestamp. Backtests in #966 must enforce an after-release execution window, like Tetlock's 10 a.m. cutoff in Table VI. That guard ensures trades never use news published after the fill.
