# Quality Minus Junk

**Citation.** Clifford S. Asness (AQR Capital Management), Andrea Frazzini (AQR and NYU) and Lasse Heje Pedersen (AQR, NYU, Copenhagen Business School and CEPR). "Quality minus junk". *Review of Accounting Studies* 24(1), 2019, pp. 34–112. [doi.org/10.1007/s11142-018-9470-2](https://doi.org/10.1007/s11142-018-9470-2). Published online on 5 November 2018, open access under CC BY 4.0. The issue's citation is correct. The authors work at AQR, which "may or may not apply similar investment techniques or methods of analysis as described herein." The factor data are at [aqr.com/library/data-sets](https://www.aqr.com/library/data-sets).

**Status.** **Planned.** #425 builds strategies from these reviews, and QMJ is a candidate once `sec-xbrl` has its inputs (#589). No code in the repo uses it yet.

**Read.** Read on 2026-11-28 from the publisher's PDF, 79 pages, extracted with `pdftotext`. Three subagents read the whole text: the body to Section 5.2, the rest of the body, and the appendices with the variable definitions. I checked their main quotes and the rows of Tables 3, 4, 5, 15, 19, 20 and 21 against the text. The figures came through as axis labels only, so I use no number from a figure. The equations came through garbled, and I rebuilt them from the appendix's prose. I did not read the electronic supplementary material.

## Summary

**Claim.** Quality stocks are profitable, growing and safe. They trade at higher prices, but not by much: quality explains about 9% of the spread in price to book. A factor that is long quality and short junk earns significant returns after the usual factors, in the US and in 24 countries.

**Method.**

- **Data:** 54,616 stocks in 24 developed countries, from CRSP and Compustat, June 1957 to December 2016. The US sample starts in 1957, the global one in 1989. Returns are in dollars, in excess of the T-bill, with delisting returns.
- **Timing of the accounts:** the paper uses a fiscal year's accounts from June of the next calendar year, as in Fama and French (1992). A stock needs five years of history.
- **The score.** Each month, the authors rank each input across stocks and turn the ranks into z-scores. Each component is the z-score of the sum of its inputs' z-scores:
  - **profitability:** gross profits over assets, ROE, ROA, cash flow over assets, gross margin, and low accruals.
  - **growth:** the five-year change, per share, in the first five of those, less a risk-free charge on capital.
  - **safety:** low beta, low leverage, low O-score and Z-score bankruptcy risk, and low volatility of ROE.
  - **quality:** the z-score of the sum of the three components. If an input is missing, the score averages the rest.
- **The factor.** At each month end, stocks are split at the NYSE median size in the US, or the 80th percentile in other countries. Within each half, QMJ is long the top 30% by quality and short the bottom 30%. Portfolios are value-weighted and rebalanced each month. QMJ is the average of the two quality legs minus the average of the two junk legs. The global factor weights each country by its lagged market value.
- **Tests:** alphas against CAPM, three, four, five and six factors, and BAB. Newey–West errors with a five-year lag for the price regressions. Analyst forecasts from I/B/E/S, and shorting data from Markit.

**Findings, as the source reports them.** Monthly, in percent, gross of costs, with t-statistics in brackets.

| Setting | Measure | US, 1957–2016 | Global, 1989–2016 |
| --- | --- | --- | --- |
| Table 4, QMJ | excess return | 0.29 [3.62] | 0.38 [3.33] |
| The same | four-factor alpha | 0.60 [9.95] | 0.61 [8.07] |
| The same | Sharpe ratio, a year | 0.47 | 0.64 |
| The same | information ratio, a year | 1.40 | 1.70 |
| The same | market beta | −0.20 | −0.27 |
| Table 5, QMJ, from 1963 (US) and 1990 (global) | alpha to the Fama–French five factors plus momentum | 0.33 [6.81] | 0.28 [4.46] |
| The same | loading on RMW, Fama–French profitability | 0.55 [24.07] | 0.65 [13.63] |
| Table 15, QMJ, US | excess return, 1957–1988 / 1989–2005 / 2006–2016 | 0.21 [2.29] / 0.42 [2.57] / 0.32 [1.35] | |
| Table 15, QMJ, global | excess return, 1989–2005 / 2006–2016 | | 0.35 [2.52] / 0.43 [2.18] |
| Table 20, BAB, with QMJ added to four factors | BAB's alpha, without / with QMJ | 0.42 [3.63] / 0.17 [1.40] | 0.24 [1.67] / −0.10 [−0.64] |
| Table 21, RMW, with QMJ added to five factors and momentum | RMW's alpha, without / with QMJ | 0.34 [4.13] / −0.11 [−1.71] | 0.37 [5.22] / 0.07 [1.17] |
| Table 19, lending fee, lowest / highest quality decile | basis points a year, 2006–2016 | 151 / 38 | 127 / 63 |
| Section 4 | share of the spread in price to book that quality explains | about 9% | about 9% |

Quality stocks did well in down markets: "We find no evidence of compensation for tail risk." Analysts are more optimistic about junk stocks than about quality stocks. A low price of quality predicts a high return on QMJ. The paper reports no turnover, cost or capacity figure.

## Where the claims go beyond the evidence

**Every return is gross.** The paper gives no turnover, cost or capacity. Table 19 shows that junk stocks cost about four times as much to borrow as quality stocks. QMJ's short leg is the costly one, and the returns don't charge it.

**Compustat is not point in time.** Compustat's annual files overwrite a restated value with the restatement. The paper's backtest therefore reads some numbers that weren't public then. The June lag is generous, 6 to 17 months, so it hides late filings, but it doesn't remove restatements.

**Many choices, one combination.** The score has 16 inputs in three components, each with its own formula and window. The authors say they chose the inputs "to avoid data mining", from their valuation model. Each input is still one of several reasonable choices. An earlier version had a payout component, and the published one moved it to an appendix. The paper reports no correction for these choices.

**Out of sample is short.** The conclusion claims robustness "out-of-sample, relative to the first draft of the paper." The paper doesn't date its first draft. If it is the working paper of about 2013, that period is about four years. In the US from 2006 to 2016, QMJ's excess return is 0.32% a month with t = 1.35, not significant. The alpha stays significant over the same years because QMJ's betas are negative.

**The alpha depends on the factor model.** QMJ's US alpha falls from 0.60% with four factors to 0.33% with six. The authors state that RMW is "a quality factor", so the six-factor alpha controls for a narrow version of the same idea.

**The text and the tables disagree in places.** Table 3's and Table 4's headers date the global sample from 7/1998, but the notes say June 1989. One caption gives an information ratio from four factors in a six-factor table. These look like typesetting errors, but a reader can't check which one is right.

## Use in this repo

**The strategy rule, for #425.** A strategy unit can state QMJ as the paper does:

- **Signal:** the quality score from the Summary, ranked within the universe each month.
- **Universe:** US common stocks, split at the NYSE median size.
- **Rebalance:** at each month end, with a one-month hold.
- **Sizing:** value weights, long the top 30% and short the bottom 30% in each size half.

`select` refuses absolute weights that sum to more than 1, so the long and short sides are 0.5 each. The financing charge (#554) applies the borrow fee to the short side. Its 0.20% a year is about the fee of the paper's best-quality decile. The paper's junk decile paid 1.51% (Table 19), so the default undercharges this strategy's short leg. The harness already flags the borrow fee as a default.

**What `sec-xbrl` gives (point 1).** `open_familyoffice/data/filings/xbrl.py` reads seven fields. QMJ needs these inputs:

| Input | XBRL field here | Needed for |
| --- | --- | --- |
| Revenue, sales | `revenue` | GPOA, GMAR |
| Current assets, current liabilities | `current_assets`, `current_liabilities` | working capital, O-score |
| Long-term debt | `long_term_debt` | leverage |
| Stockholders' equity | `equity` | ROE |
| Total assets | missing | every profitability and growth input, leverage |
| Cost of goods sold | missing | GPOA, GMAR |
| Net income before extraordinary items | missing | ROE, ROA, CFOA, O-score |
| Depreciation, capital expenditure | missing | CFOA, accruals |
| Cash, short-term debt, taxes payable | missing | working capital, leverage |
| Total liabilities, retained earnings, EBIT, pretax income | missing | O-score, Z-score |
| Preferred stock, minority interest | missing | book equity, leverage |
| Shares outstanding | missing | per-share growth, market value |
| Quarterly net income | missing (#565) | ROE volatility |

So `sec-xbrl` has only five of the items, and #589 adds the rest. Two inputs come from elsewhere: beta from Yahoo's daily prices, and market value from the price times the shares.

**History.** XBRL starts in about 2009. The growth inputs need values from t−6, so a full score starts in about 2015. The ROE volatility needs 12 quarters at least. A backtest of QMJ here has about ten years, too short for the 26-year global sample's precision. The French library has RMW (`ff5.RMW`) but no QMJ factor. AQR's data library has one (#602).

**Restatements (point 2).** `sec-xbrl` already does what the paper's data can't. Each value is public from the day after its filing, and a later filing that restates it is a new vintage. `Store.as_of` reads only the vintages filed by then. A 10-K restates the prior year as a comparative, and that restatement becomes visible only from its own filing date. The value as first filed is what the backtest sees until then. The filing date is also faster than the paper's June rule, so the repo's version would react to a 10-K sooner.

**Overlap with other factors (point 3).**

- **Profitability (Novy-Marx, 2013).** Gross profits over assets is one of QMJ's six profitability inputs. QMJ loads 0.55 on RMW, and adding QMJ removes RMW's alpha (Table 21).
- **BAB's safety leg (`betting-against-beta.md`).** Beta is one of QMJ's five safety inputs. Adding QMJ cuts BAB's US alpha from 0.42% to 0.17%, no longer significant (Table 20).
- **JKP's quality theme (`jkp-replication-crisis.md`).** QMJ is close to JKP's quality theme, and the overlap means one bet, not three. Under #325, strategies on profitability, quality and low beta share a factor. The ledger still counts each one tried as a trial.

**Turnover and costs (point 4).** The paper gives no turnover. `trading-costs-anomalies.md` gives gross profitability a turnover of 1.96% a month and a cost of 0.03% a month. UMD's turnover is 24.64%. QMJ's inputs are annual, except the beta and the price, so its turnover should be closer to profitability's than to momentum's. Table 1 supports this: the quality spread between the top and bottom deciles keeps about a third of its size after ten years. The cost model (#9) can test this, because the paper can't.

**Trials to count (#7).** These choices count as trials in the ledger:

- the inputs in each component, and the payout component.
- ranks or raw values for the z-scores.
- the 30% cut-offs and the size split.
- monthly or annual rebalancing.
- the factor model for the alpha.

A repo run that tries the score with and without payout has two trials.

**The benchmark (#261).** QMJ is long-short, with a beta of about −0.2. Buy-and-hold of the market is the wrong comparison for its return. The paper's comparison is the excess return over the T-bill, and the alpha on the factors. `excess_sharpe` (`open_familyoffice/costs/cash.py`) gives the first, and the French library's factors give the second.

**Decay (#65).** The paper's own recent decade is the weakest in the US. `post-publication-decay.md` predicts a fall of about 58% after publication. A repo run from about 2015 would start after the first draft, so it is nearly all out of sample.

**AQR's factors as a benchmark (#602).** AQR's data library publishes QMJ's returns for 24 countries and the aggregates, monthly from 1957. Its terms forbid publishing them without AQR's written consent. The maintainer decided on 2026-11-29 to register them with `publish: derived`: the values stay private, and the site shows only results computed from them. The `aqr-data-library` dataset reads them as `qmj.USA`, `qmj.Global` and so on. They give the history that `sec-xbrl` can't, from before 2009.
