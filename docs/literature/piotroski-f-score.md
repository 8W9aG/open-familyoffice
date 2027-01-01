# Value Investing: Separating Winners from Losers (the F-score)

**Citation.** Joseph D. Piotroski (Graduate School of Business, University of Chicago). "Value Investing: The Use of Historical Financial Statement Information to Separate Winners from Losers". *Journal of Accounting Research* 38 (Supplement), 2000, pp. 1–41. [doi:10.2307/2672906](https://doi.org/10.2307/2672906), as Crossref lists it. The journal version is on JSTOR, behind a paywall. This page reviews the University of Chicago's reprint, *Selected Paper 84*, dated January 2002, 42 pages: [chicagobooth.edu](https://www.chicagobooth.edu/~/media/FE874EE65F624AAEBD0166B1974FD74D.pdf). Its text may differ from the journal's in small ways, and its page numbers differ. The University of Chicago funded the work, and I/B/E/S gave the analyst data. No code or data is released.

**Status.** **Used.** #811 built the point-in-time Piotroski F-score screen (`open_familyoffice/rules/piotroski.py`, `open_familyoffice/rules/piotroski_reads.py`, `open_familyoffice/rules/piotroski_report.py`, `open-familyoffice piotroski`, and the `piotroski` rule input) and backtested both paper-fixed portfolios (`piotroski-f-score-sp100` and `piotroski-f-score-long-short-sp100`) on the S&P 100 `sec-xbrl` sample from 2012. Both were rejected. The long 8–9 portfolio has a Sharpe ratio of +0.46 against 1/N's +0.84, since #5155 fixed last year's cutoff. The long-short portfolio has 0% time in market, because no cheap S&P 100 member scored 0–1.

**Read.** Read on 2026-11-29 from the reprint's PDF, which has a text layer. I read Sections 1 to 4.2, the size results of Section 4.3, and the conclusion in full. I searched Sections 4.4 to 7 for their results, sentence by sentence. The text layer garbles fractions, so I checked the abstract's "7½%" and "⅙" against the page image. I read the tables as text, and didn't see their layout.

## Summary

**Claim.** Take the cheap stocks, those with the highest book-to-market ratio. Among them, nine simple signals from the last annual report, added up, separate the firms that do well from those that fail. The market is slow to price that public information, most of all in small, thinly traded firms that no analyst follows.

**Method.**

- **The sample.** Each year from 1976 to 1996, the top book-to-market quintile of Compustat firms, with the quintile cut on the prior year's distribution. 14,043 firm-years.
- **The nine signals**, each 1 if good and 0 if bad:

  | Area | Signal | Good when |
  | --- | --- | --- |
  | Profitability | ROA, net income before extraordinary items over opening total assets | Above 0 |
  | Profitability | CFO, cash flow from operations over opening total assets | Above 0 |
  | Profitability | ΔROA, the change in ROA from last year | Above 0 |
  | Profitability | ACCRUAL, ROA less CFO | CFO above ROA |
  | Leverage and liquidity | ΔLEVER, the change in long-term debt over average total assets | It fell |
  | Leverage and liquidity | ΔLIQUID, the change in current assets over current liabilities | It rose |
  | Leverage and liquidity | EQ_OFFER, common equity issued last year | None issued |
  | Operating efficiency | ΔMARGIN, the change in gross margin over sales | Above 0 |
  | Operating efficiency | ΔTURN, the change in sales over opening total assets | Above 0 |

- **The score.** F_SCORE is the sum, from 0 to 9. A high score is 8 or 9, a low score 0 or 1.
- **The returns.** One-year and two-year buy-and-hold returns, from the start of the fifth month after the fiscal year-end, less the value-weighted market. A delisted firm's delisting return is taken as zero.
- **The tests.** t-tests and a bootstrap of 1,000 random portfolios of the same sizes. A regression on size, book-to-market, momentum, accruals and equity offers. Results by size, share price, turnover and analyst following.

**Findings, as the source reports them.**

| Result | Setting | Number |
| --- | --- | --- |
| Cheap firms that beat the market | All 14,043, one year | 43.7% |
| Mean market-adjusted return, one year | High score (1,448) against all cheap firms | 0.134 against 0.059, a difference of 0.075 |
| The same | High score against low score (396) | 0.134 against −0.096, a difference of 0.230 |
| Abstract's summary | The gain from picking high-score firms | "at least 7½% annually" |
| Abstract's summary | Long high score, short low score | "a 23% annual return between 1976 and 1996" |
| One more good signal | Regression with size, book-to-market, momentum, accruals and equity offers | About 2½% to 3% more return a year |
| Score 5 or more against 4 or less, by year | 21 years | Mean 0.097 (t = 5.059), positive in 18 years, the worst −0.036 in 1989 |
| High minus low, by size | Small, medium, large firms | 0.270, 0.173 and 0.152, the last not significant |
| High minus low, by analyst following | None against some | 0.277 against 0.114 |
| Performance-related delisting within two years | Low score against high score | "more than five times as likely" |
| Earnings-announcement returns | Four quarters, three days each, high minus low | 0.041, about "⅙" of the year's difference |

## Where the claims go beyond the evidence

**Signals chosen from earlier findings.** The author names this himself: "The financial signals used in this paper are dependent, to some degree, on previously documented results". The accruals and equity-offer signals were known anomalies before the paper. So the score's in-sample returns overstate what a new sample would give.

**Small firms, and no costs.** 59% of the cheap firms are in the bottom third by size, and the gain is largest there. Among large firms it isn't significant. The paper reports no trading costs. It argues that the gain doesn't depend on low share prices, but it doesn't charge a spread.

**The 23% is a long-short of the extremes.** The low-score portfolio has 396 firm-years over 21 years, about 19 a year. A short book of small, distressed stocks is hard to borrow, and the paper doesn't price the borrow.

**Delisting returns set to zero.** The low-score firms delist the most, and their returns would be lower with real delisting returns. The paper says that the mean delisting return it has is −0.0087 for low-score firms and 0.0220 for high-score firms, so this effect looks small.

**Credit.** The paper builds its book-to-market cuts from the prior year, to avoid look-ahead. It handles Compustat's back-filled years, so that each firm enters only once its data was real. It tests with a bootstrap as well as t-tests, reports results by year, and states its data-snooping risk plainly.

## Use in this repo

**Each signal against `sec-xbrl` (point 2).** `registry/datasets/sec-xbrl.yaml` holds each value as filed, from its filing date. Today it has revenue, current assets and liabilities, long-term debt, equity, diluted EPS and dividends per share.

| Signal | Fields it needs | In `sec-xbrl` now |
| --- | --- | --- |
| ROA, ΔROA | Net income, total assets | No. #589 adds both |
| CFO, ACCRUAL | Cash flow from operations, net income, total assets | No. #589 adds cash flow, net income and assets |
| ΔLEVER | Long-term debt, total assets | Debt yes, assets with #589 |
| ΔLIQUID | Current assets, current liabilities | Yes |
| EQ_OFFER | Shares issued, or the change in shares outstanding | No. #589 adds shares outstanding |
| ΔMARGIN | Revenue, cost of goods sold | Revenue yes, cost of goods sold with #589 |
| ΔTURN | Revenue, total assets | Revenue yes, assets with #589 |
| Book-to-market | Equity, shares, price | Equity yes, shares with #589, price from Yahoo Finance |

So one signal can be scored now, and all nine once #589 lands. Each value must be read as of its filing date. The paper's rule of starting five months after the fiscal year-end is a cruder form of the same guard. XBRL began in about 2009, and ΔROA needs three years of data, so the first scores come from about 2012.

**Unit weights, as Dawes recommends.** The score is a sum of signs fixed in advance, with no fitted weights. That is the improper linear model of `improper-linear-models.md` (#421), applied to an accountant's checklist. It suits the short XBRL history, since there is nothing to fit.

**Small cheap stocks, where costs and survivorship bite most (point 3).**

- **Costs.** `trading-costs-anomalies.md` reports the F-score as a value-weighted long/short across all stocks, July 1963 to December 2012. It turns over 7.24% a month, costs 0.11% a month, and nets 0.09% a month (t = 0.45). That isn't the paper's within-quintile test, but it says the gain may not survive costs. The harness charges a spread from `spreads.py` (#9). A test must report the net return, and the short side's borrow.
- **Survivorship.** Yahoo Finance has no delisted stocks. The low-score firms are five times as likely to delist, so a test on survivors removes most of the low score's losses. That makes the long-short look worse and the long-only screen look better than it was. `registry/datasets/yahoo-finance.yaml` flags the dataset as survivor-biased, and the verdict should carry that warning.
- **Size.** The gain is in small and medium firms. A test should report its result by size, as the paper does, and on a universe the strategy could trade.

**Decay.** `post-publication-decay.md` finds that published predictors earn 58% less after publication. The F-score is among the best known screens, so a test on 2012 onwards is a test after publication. Its result should be compared with the paper's 0.075, not with zero.

**The trials.** Each of these is a trial (#7): the book-to-market cut, the thresholds for high and low scores, the holding period, and long-only against long-short. The paper uses the top quintile, and 8–9 against 0–1 or 5 and over against 4 and under. The paper fixes them all, so a test that takes them as written counts one trial.

**A language model adds little here.** Each signal is a number from the filings. A model's reading of the 10-K (#568) could add the reasons behind a signal, such as a one-off charge. But the paper's point is that the plain numbers already work, so the screen should be tested without a model first.

**For the maintainer.** None. The paper suggests no change to the decision rule.
