# Betting Against Betting Against Beta

**Citation.** Robert Novy-Marx (Simon Business School, University of Rochester) and Mihail Velikov (Federal Reserve Bank of Richmond). "Betting Against Betting Against Beta". Working paper, November 2018, [on Novy-Marx's Rochester page](https://mysimon.rochester.edu/novy-marx/research/BABAB.pdf), also [SSRN 3300965](https://doi.org/10.2139/ssrn.3300965). The published version is in the *Journal of Financial Economics* 143(1), 2022, pp. 80–106, [doi.org/10.1016/j.jfineco.2021.05.023](https://doi.org/10.1016/j.jfineco.2021.05.023). The issue's citation is correct. Disclosure: "Novy-Marx provides consulting services to Dimensional Fund Advisors". The views aren't the Richmond Fed's.

**Status.** **Planned.** #588 would build a BAB strategy and put it through the harness. This paper says which of BAB's construction choices drive its return, so it sets what #588 must choose in advance. No code in the repo uses it yet.

**Read.** Read on 2026-11-29 from the working paper of November 2018, 46 pages, on the first author's page. The journal version is behind a paywall, so as the issue allows, I read the working paper. Its numbers may differ from the 2022 version. A subagent read the whole text, using a layout copy for the tables. I checked 15 quotes and Table 9 against the text. The equations and figures came through broken, so I give the formulas in words and use no number from a figure.

## Summary

**Claim.** Frazzini and Pedersen's (2014) BAB factor gets its striking return from non-standard choices in its construction, which in effect equal-weight stocks. "For each dollar invested in BAB, the strategy commits on average $1.05 to stocks in the bottom 1% of total market capitalization." After costs, BAB has no significant alpha on the Fama–French five factors. Its unusual beta estimate also biases the evidence offered for its theory.

**Method.**

- **Data:** US stocks, January 1968 to December 2017. The authors rebuild BAB themselves. Their version has a monthly correlation of 98.5% with Frazzini and Pedersen's original series, and the same Sharpe ratio, 1.01, from 1968 to March 2012.
- **The construction choices they test, one at a time:**
  - **Rank weights:** each stock's weight comes from its beta rank alone. The authors show that this is close to equal weights.
  - **Leverage to a beta of 1:** the low-beta leg is levered up and the high-beta leg down by their estimated betas. With noisy betas, this is biased: "because of Jensen’s inequality and the fact that betas are estimated with noise."
  - **The beta estimator:** Frazzini and Pedersen take each stock's correlation with the market from five years of overlapping three-day returns. They take its volatility from one year of daily returns.
  - **The universe:** all stocks, or all but the smallest NYSE size decile.
- **Costs:** the cost estimates of Novy-Marx and Velikov (2016), with the generalised alpha, which also charges the cost of trading the factors.

**Findings, as the source reports them.** Monthly, January 1968 to December 2017.

| Setting | Measure | Number |
| --- | --- | --- |
| BAB, the authors' version | Sharpe ratio, a year | 1.08 |
| BAB | money in the smallest NYSE decile, long / short, per $1 | 95.4 cents / 26.3 cents |
| BAB and an equal-weighted version | monthly correlation | 99.6% |
| Value-weighted BAB | mean excess return, t / Sharpe ratio | 0.56%, 3.48 / 0.49 |
| The same | five-factor alpha, t | 0.24%, 1.63 |
| BAB | turnover a year | 214.7% |
| BAB | trading cost a month | 0.60% |
| BAB, after costs | mean return, t | 0.48%, 3.30 |
| The same, Table 9 | five-factor generalised alpha, t | 0.16%, 1.20 |
| BAB without the smallest NYSE decile, after costs | mean return, t | 0.47%, 3.37 |
| The same, Table 9 | five-factor generalised alpha, t | 0.15%, 1.23 |
| An investor holding the five factors, Table 9 | best Sharpe ratio without / with BAB | 0.95 / 0.96 |

BAB loads on profitability and investment. So it earns its return "by tilting toward profitability and investment, exposures for which it is fairly compensated." On the theory, neither funding constraints nor the predicted spread in betas "have any power predicting actual dispersion in market betas." The authors trace that evidence to the beta estimator. When the market's volatility rises against its five-year level, the estimator compresses betas mechanically.

## Where the claims go beyond the evidence

**A working paper, not the journal version.** I read the 2018 working paper. The published paper of 2022 may have new samples or numbers.

**The cost model is the authors' own.** Novy-Marx and Velikov (2016) give the costs, and the same authors wrote both papers. The model is widely used, and `trading-costs-anomalies.md` reviews it. But BAB's net result depends on it. Costs were lower in the last ten years, 0.26% a month, but so were BAB's gross returns.

**"Fairly compensated" assumes the five factors are the right model.** BAB loses its alpha because it loads on profitability (RMW) and investment (CMA). Those factors are themselves anomalies that were found in the data. A reader who doubts RMW and CMA would still see a positive net return of 0.48% a month (t = 3.30).

**The paper has small inconsistencies.** BAB's Sharpe ratio is 1.08 in the main text and 1.07 in an appendix. The cost cut is "almost 60%" in the introduction and "more than 55%" later. Two t-statistics in the text of Table 4 don't match the table.

**Some results are untabulated.** The alphas of BAB against a strategy sorted on standard betas, 0.11% and 0.06% a month, appear only in the text.

## Use in this repo

**Which choices drive BAB (point 1).** By the paper's numbers:

- **Rank weights drive most of it.** They equal-weight in effect, so BAB is mostly small stocks. With value weights, the Sharpe ratio halves from 1.08 to 0.49, and the five-factor alpha becomes insignificant.
- **The leverage to a beta of 1** adds a bias, and a market tilt that varies with volatility. "BAB is not conditionally market-neutral".
- **The beta estimator** matters little for the return. A BAB on standard five-year OLS betas has a 94.6% correlation with BAB and the same Sharpe ratio. But the estimator biases the tests of the theory.
- **The universe:** without the smallest decile, the cost falls from 0.60% to 0.23% a month, and the net return is about the same.

Each is a trial in the ledger (#7), as `betting-against-beta.md` already lists for Frazzini and Pedersen's own variants.

**What BAB earns with value weights or without microcaps (point 2).** Gross, value-weighted BAB earns 0.56% a month (t = 3.48). After costs, BAB without the smallest decile earns 0.47% (t = 3.37), and the cap-weighted version 0.43% (t = 2.75). Against the five factors, every version's net alpha is about 0.15% to 0.19%, insignificant. `trading-costs-anomalies.md` gives the same kind of result for other anomalies.

**What #588 must choose in advance (point 3).** #588's draft rule follows the original paper: rank weights, each leg levered to a beta of 1, and shrunk one-year betas. This paper says to choose these instead, or to run them as stated trials:

- **Weights:** value weights, or rank weights times market value. The paper calls "A rank- and capitalization-weighted scheme" a fair compromise.
- **The hedge:** hedge with the market at the tilt that the portfolio's own past year of returns shows, with lagged slopes. Don't lever each leg by its estimated beta.
- **The beta:** standard OLS betas on five years of returns. The shrinkage weight then doesn't change the result.
- **The universe:** no microcaps. #588 already plans liquid ETFs and large US stocks, which fits.
- **The benchmark:** the paper's "standard, implementable version of beta-arbitrage" is the comparison. A BAB built here should report its alpha against that plain version, not only against zero.

**Costs here.** BAB's turnover is about 215% a year, and most of it is in the smallest stocks. A universe of ETFs and large stocks has far lower spreads (`spreads.py`, #255). The leverage still costs a margin spread on the long leg, and the short leg pays a borrow fee (#554). `betting-against-beta.md` gives those costs.

**A general rule for the repo.** The authors write that "results dependent on non-standard methods should be evaluated cautiously". They also say the first question should be what the result is under standard methods. That fits the verdict's job. A strategy here that uses an unusual construction should also run the plain version as a trial, and report both.
