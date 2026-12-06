# Measuring Mutual Fund Performance with Characteristic-Based Benchmarks

**Citation.** Kent Daniel (Northwestern University), Mark Grinblatt (UCLA), Sheridan Titman (University of Texas at Austin) and Russ Wermers (University of Colorado at Boulder). "Measuring Mutual Fund Performance with Characteristic-Based Benchmarks." *The Journal of Finance* 52(3), July 1997, pp. 1035–1058. The issue holds the Papers and Proceedings of the 57th Annual Meeting of the American Finance Association. [doi:10.1111/j.1540-6261.1997.tb02724.x](https://doi.org/10.1111/j.1540-6261.1997.tb02724.x). The authors thank the Price Center for Entrepreneurial Studies and the UCLA Academic Senate for funding, and Mark Carhart for data. The paper releases no code. The holdings data were bought from CDA Investment Technologies. Wermers later posted the benchmark assignments for 1975 to 2012 on [his data page](https://terpconnect.umd.edu/~wermers/ftpsite/Dgtw/coverpage.htm), which needs a CRSP and Compustat licence.

**Status.** **Used.** The matched null in `papers/congress-trades` (#1764, #1807, `scripts/congress_matched.py`) sorts tickers into 125 cells in this paper's order. It cites this paper for that sort, states the six ways in which its match differs, and adds a value-weighted matched null robustness check (#1807).

**Read.** Read on 2026-12-03, all 24 pages, from the scan of the JSTOR copy on [Kent Daniel's site](https://www.kentdaniel.net/papers/published/jf97_2.pdf). The scan has no text layer. So a web-fetch subagent could not read it, and the Wiley page refused it with HTTP 403. I read each page as an image, Tables I to VI and the Appendix included. The paper has no figures. Every number below comes from the paper's own text and tables.

## Summary

**Claim.** The authors match each stock that a fund holds to one of "125 passive portfolios" by its size, book-to-market and prior-year return. With these benchmarks, "mutual funds, particularly aggressive-growth funds, exhibit some selectivity ability, but … funds exhibit no characteristic timing ability."

**Method.**

- **Data.** Quarterly equity holdings of "virtually all equity mutual funds" from December 1974 to December 1994, bought from CDA. Over 2,500 funds remain after the authors drop sector, bond and other non-equity funds. CDA "does not require that the funds survive".
- **Fund returns.** The authors hold each fund's holdings at the start of a quarter until the next quarter. These are hypothetical gross returns, before fees, expenses and trading costs.
- **The 125 benchmark portfolios (Appendix).** Each July from 1972, every common stock on the NYSE, AMEX and Nasdaq that meets the data rules goes into a portfolio. The sorts are in sequence:
  1. **Size:** market equity at the end of June, in quintiles. "The breakpoints for this sort are based on NYSE firms only."
  2. **Book-to-market, within each size quintile:** book value at the fiscal year-end in the calendar year before formation, over market value at the preceding December. The ratio is "industry adjusted": it is less the long-term average of the firm's industry, with 50 industries from SIC codes.
  3. **Momentum, within each of the 25 groups:** "the preceding twelve-month return … calculated through the end of May". So it stops one month before the July formation date. This "avoids problems associated with the bid-ask bounce and monthly return reversals".
- **Data rules.** Compustat data for at least two years before a firm enters. CRSP market value at the preceding December and June. At least six monthly returns in the 12 months before formation. The rules are "similar to" Fama and French (1993).
- **Weights in a portfolio.** Value weights, buy-and-hold. Footnote 14 gives the reason: "to avoid biases in computed returns from rebalancing and to avoid placing too much weight on extremely small stocks".
- **Measures.** With $\tilde w_{j,t-1}$ the fund's weight in stock $j$ and $\tilde R_t^{b_{j,t-1}}$ the return of the benchmark matched to $j$:
  - Characteristic Selectivity: $CS_t = \sum_j \tilde w_{j,t-1}(\tilde R_{j,t} - \tilde R_t^{b_{j,t-1}})$.
  - Characteristic Timing: $CT_t = \sum_j (\tilde w_{j,t-1}\tilde R_t^{b_{j,t-1}} - \tilde w_{j,t-13}\tilde R_t^{b_{j,t-13}})$.
  - Average Style: $AS_t = \sum_j \tilde w_{j,t-13}\tilde R_t^{b_{j,t-13}}$.
  - The three add up to the fund's return. Each measure is a time-series mean, with a time-series t-statistic.
- **Baselines.** The Grinblatt and Titman (1993) measure (GT), which uses the fund's own weights 12 months earlier. A one-factor Jensen alpha on the CRSP value-weighted index. A four-factor Jensen alpha on Carhart's (1997) factors.

**Findings, as the source reports them.**

| Setting (equal-weighted portfolio of funds, gross of fees) | Measure | Value, % a year (t) |
| --- | --- | --- |
| All funds, 1975–1994, Table II | CS | 0.77 (2.23) |
| All funds, 1975–1984 / 1985–1994, Table II | CS | 1.15 (2.45) / 0.39 (0.77) |
| All funds, 1976–1994, Table II | GT | 1.91 (5.19) |
| All funds, Table III | GT / CS, each after Carhart's four factors | 0.56 (1.91) / 0.56 (1.87) |
| All funds, 1975–1994, Table IV | One-factor / four-factor Jensen alpha | 0.60 (1.07) / 0.39 (0.87) |
| Aggressive-growth funds, 1975–1994, Table IV | CS / GT | 1.49 (1.66) / 4.02 (6.01) |
| Growth-income funds, 1975–1994, Table IV | CS | 0.19 (0.76) |
| All funds, 1976–1994, Table VI | CT / AS | 0.02 (0.11) / 14.85 |
| Last year's best minus worst fund quintile, Table V | Gross return / CS | 4.60 (2.63) / 0.90 (1.19) |
| Average fund, Table I | Size / book-to-market / momentum quintile (NYSE) | 3.97 / 2.87 / 3.11 |

The authors' conclusion is that the average fund beats the mechanical strategies by "under 100 basis points", about the fee. The persistence of the best funds is momentum in their stocks: CS is "not significantly different between P1 and P5".

## Where the claims go beyond the evidence

**Gross returns only.** Every measure is before fees, expenses and trading costs. The authors say so. The skill they find, about 0.77% a year, is about the size of the fees. So the paper shows that managers pick stocks, not that investors gain.

**The result is in the first decade.** The CS measure is 1.15% a year from 1975 to 1984 and 0.39% from 1985 to 1994, not significant. Footnote 27 offers two reasons and tests neither.

**Weak significance, many cuts.** The headline CS has a t-statistic of 2.23. The paper reports five fund groups, three periods and five measures, and marks stars at 10%. It makes no correction for the number of tests.

**The benchmark is the paper's own design, not a null.** The 125 portfolios fix the characteristics, but the paper doesn't check the CS measure on random portfolios. Footnote 25 finds that the Carhart alpha of the CS benchmark itself is negative for aggressive-growth funds. That is a warning about the factor model, but it also shows that the two benchmarks disagree.

**The paper assumes that the book value is public by July.** The book value is from the fiscal year-end in the calendar year before July. This lag of at least six months follows Fama and French. It assumes that every firm filed by then, and the paper doesn't check the filing dates.

**Details left out.** The paper doesn't say how it treats negative book equity, or whether its book-to-market and momentum breakpoints are NYSE-only. Footnote 14 says "NYSE-based breakpoints to determine the quintiles", but the Appendix states this only for size. The summary statistics are "available upon request".

**Credit.** The holdings data have no survivorship requirement, and the authors explain how CDA keeps it complete. They also report the GT, Jensen and Carhart measures beside their own, so a reader can see where each benchmark changes the answer.

## Use in this repo

**The repo already uses the sort.** `scripts/congress_matched.py` (#1764) puts each ticker on each entry day into one of 125 cells: size, then book-to-market within size, then momentum within both. The test compares each Congress purchase with random tickers from its own cell. In `papers/congress-trades`, Table 3, the matched null's means lie from −0.18% to +0.67%, against up to +14.45% for the unmatched null. No trial's p-value is below 0.11.

**Where the repo's match differs from this paper's.** Each of these is a choice, and the congress paper states only the last two:

- **Breakpoints.** The paper sets size breakpoints on NYSE stocks only. The repo uses equal-count groups of the tickers with a cell on that day. With all tickers, the many small firms fill the low quintiles, so each size group is narrower at the bottom and wider at the top.
- **The universe.** The paper sorts every common stock that meets its data rules. The repo sorts the tickers in its price panel that have XBRL values and a year of prices. The congress paper says that its cells "come from the traded tickers, not from every listed stock".
- **Book-to-market.** The paper subtracts the industry's long-term average. The repo uses the raw ratio. The repo's book value is the latest one filed by the entry day, so it is point-in-time, which the paper's six-month lag only assumes.
- **Momentum.** The two windows agree, 12 months less the last one: 252 to 21 trading days in the repo. But the paper sorts once a year in July, so its momentum is up to 13 months old. The repo sorts on the entry day. The paper needs six monthly returns, and the repo needs both end prices.
- **Weights in a cell.** The paper's benchmark is the value-weighted return of the cell. The repo draws one ticker from the cell with equal chance. So the repo's null is the cell's equal-weighted mean, and small stocks in the cell count as much as large ones. The paper chose value weights to stop that.
- **Negative book equity.** The repo keeps it, in the lowest book-to-market group, and the congress paper says so. This paper doesn't say. Its data rules are "similar to" Fama and French (1993), which leave such firms out.

**What changed (#1807).** `papers/congress-trades` now states all six differences in its matched-null section. It also records the lack of historical NYSE breakpoints as a limitation, because no registered dataset gives each ticker's exchange by date. Alongside the equal-chance match, it reports a value-weighted matched null robustness check. Value weighting shrinks the matched null's spread without changing the null result (p-values 0.24 to 0.68).

**The CS measure is the repo's matched-null comparison.** CS subtracts the matched portfolio's return from each stock's return and averages them with the fund's weights. The congress test does the same with a purchase's weights, so its matched comparison is a CS measure. The paper's time-series t-statistic differs from the congress paper's draws, and the draws give a full null distribution, which the paper has no counterpart for.

**For strategies, the paper's main point applies.** A strategy that only tilts to size, value or momentum earns AS, not CS. The repo judges strategies against buy and hold of their own tickers, not against characteristic benchmarks. A strategy that picks single stocks could report a CS measure beside its Sharpe ratio. No open issue asks for that, and the repo has no point-in-time NYSE breakpoints for it. This page records that as a question for the maintainer, not as an issue.
