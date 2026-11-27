# Mutual Fund Incubation

**Citation.** Richard B. Evans (Darden Graduate School of Business, University of Virginia). "Mutual Fund Incubation." *The Journal of Finance* 65(4), August 2010, pp. 1581–1611. [doi.org/10.1111/j.1540-6261.2010.01579.x](https://doi.org/10.1111/j.1540-6261.2010.01579.x). Editor Campbell Harvey. Earlier titles: "The Incubation Bias", and "Does Alpha Really Matter? Evidence from Mutual Fund Incubation, Termination and Manager Change" (2009). The returns come from the CRSP Survivor-Bias-Free Mutual Fund Database, which isn't free. NASDAQ supplied the ticker creation dates, which the journal's supplements hold with an Internet Appendix. No code, and no funding or conflicts statement.

**Status.** **Planned.** RQ5 (#32) asks how long a paper trade must run. This paper shows what a private trial period does to a reported record. No code in the repo uses it yet.

**Read.** Read on 2026-11-27 from the published PDF that the maintainer supplied in Linear, 31 pages. A subagent extracted the whole text with `pdftotext` and read it. It read Tables II, III, IV, VII, VIII and part of VI as page images, and took Tables I and V from the text. I checked Table VIII on the image myself. Nobody read the Internet Appendix or saw Figure 1.

## Summary

**Claim.** Fund families start several funds privately, then open only those with good records. Funds in incubation beat other new funds by 3.5% a year, risk-adjusted. After they open, the advantage disappears. Including their incubation returns biases fund performance upward. A filter on fund age or ticker creation date removes the bias, and a filter on fund size doesn't.

**Method.**

- **The sample.** U.S. domestic equity funds in CRSP whose first return is from 1996 to 2005, holding at least 90% in common stock.
- **Finding incubated funds.** A fund is incubated if its NASDAQ ticker was created more than 12 months after its first return in CRSP. The ticker date marks the end of incubation. 242 of 1,048 funds (23%) qualify.
- **Performance.** Alpha against the fund's investment objective, Carhart four-factor, Fama–French three-factor and CAPM alphas, the Sharpe ratio and the total return. For incubated funds, the paper measures them during incubation and over the 36 months after it. For other funds, it uses their first 36 months.
- **The control.** Funds that families closed during incubation never appear in the data. So the control is funds that opened to the public at once.
- **Other tests.** Flows to the funds after opening. Which families incubate. The bias in average fund returns. Three filters: drop returns before the ticker date, drop each fund's first three years, or drop funds below $25 million in assets.

**Findings, as the source reports them.** Annualised differences, incubated minus other new funds.

| Setting | Measure | Mean | Median |
| --- | --- | --- | --- |
| During incubation (Table II) | four-factor alpha | 3.50% | 2.32% |
| The same | objective-adjusted alpha | 2.56% | 1.54% |
| The same | CAPM alpha | 1.42% (not significant) | 1.14% |
| The same | total return | 9.84% | 9.31% |
| The same | Sharpe ratio | +0.381 | +0.419 |
| First 36 months after opening | four-factor alpha | 0.03% | −0.36% |
| The same | Sharpe ratio | −0.146 | −0.211 |
| The same | total return | −3.17% | −4.21% |
| Age filter, first 3 years dropped (Table VIII) | four-factor alpha | 0.27% | 0.35% |
| Funds of $25 million or more | four-factor alpha | 4.49% | 2.94% |

| Setting | Number | Value |
| --- | --- | --- |
| All fund-months, 1996–2005 (Table VII) | four-factor alpha with and without incubation months | −1.16% and −1.59% |
| The same | bias in four-factor alpha, equal-weighted return | 0.43%, 0.84% |
| The same | share of fund-months in incubation | 14.90% |
| The $25 million filter | share of incubated funds it removes | 47% |
| Incubation length | funds incubated more than 36 months | under 5% |

Flows after opening are higher for incubated funds. The difference becomes insignificant once the model controls for past returns: investors "do not distinguish between incubated and nonincubated fund performance".

## Where the claims go beyond the evidence

**The failures are missing.** Funds that families closed during incubation are not in the data. The paper compares survivors with funds that opened at once, so it measures the selection's effect, not its size. One anecdote, a Putnam fund closed in 2001, stands for the rest.

**No t-statistics.** The fund-level tables give only stars for each difference. The headline 3.5% is the four-factor mean. The median is 2.32%, and the CAPM alpha difference is not significant.

**"Eliminate" means "not significant".** The age filter leaves 202 and 418 funds, and requires 72 months of data, which adds its own survival condition. An insignificant difference is not shown to be zero.

**The ticker filter's success is built in.** Dropping returns before the ticker date gives exactly Table II's post-incubation comparison. It isn't a separate test.

**Many tests, no correction.** Six measures, means and medians, several panels and filters, each tested on its own.

**Inconsistencies.**

- The text says Table VIII's Panel A is "the same as in Table II". From the same monthly means, it gives 3.47%, 2.40% and 9.37% where Table II gives 3.50%, 2.56% and 9.84%. The annualisation seems to differ.
- Table VIII's caption describes a Sharpe ratio, but the table has no Sharpe row.
- The caption of Table IV says flows for other funds start after 12 months, and the text says they start "immediately after inception".
- Table VII prints its total observations as "1,56,010".

**Credit.** The author states that private and public incubation can't be told apart, and that failed funds are invisible. The age filter also drops valid early returns, as the author says. The paper publishes the ticker data. It explains why the size filter fails: more than half of incubated funds are large enough to pass it.

## Use in this repo

**Every trial period is an incubation.** An agent that tries several strategies in paper trading, then promotes the best, does what these fund families do. The promoted strategy's paper record is biased upward, and the bias reverses after promotion. The trial ledger (#7) must keep every strategy that entered paper trading, not only those promoted.

**Don't count the selection period as evidence.** The paper's filters work by dropping the period in which the selection happened. For the repo, the forward record that supports a strategy (#32) should start after the decision to promote it. It shouldn't include the paper trade that led to the decision.

**Size doesn't remove the bias.** The paper shows a size filter fails. In the repo, a strategy's capital or turnover is no protection against selection on its early record.

**The control matters.** The paper could only compare survivors with funds that opened at once. The repo can do better, because the ledger holds the strategies that failed paper trading. So the harness (#87) can measure the selection bias directly, as PBO does for backtests (`docs/literature/probability-of-backtest-overfitting.md`).

**A question for the maintainer.** A strategy moves from paper trading to the verdict's final state. Should its paper-trading record then be left out of the evidence, as the paper's ticker filter does?
