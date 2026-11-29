# The Properties of Equally Weighted Risk Contribution Portfolios

**Citation.** Sébastien Maillard (SGAM Alternative Investments), Thierry Roncalli (SGAM Alternative Investments and the University of Evry) and Jérôme Teïletche (Lombard Odier and Paris Dauphine). "On the properties of equally-weighted risk contributions portfolios". Working paper, first version June 2008, this version May 2009, on [Roncalli's site](http://www.thierry-roncalli.com/download/erc.pdf). The published version is "The Properties of Equally Weighted Risk Contribution Portfolios", *The Journal of Portfolio Management* 36(4), 2010, pp. 60–70. The issue's citation matches the journal version, which I did not read. The paper has no disclosure or funding statement.

**Status.** **Planned.** #614 builds the project's first three portfolios, and this is one of the reviews it rests on. An ERC weighting would join `weighting` in the registry's portfolio schema (#612). No code in the repo uses it yet.

**Read.** Read on 2026-11-29 from the May 2009 working paper, 23 pages, which Roncalli hosts on his own site. The journal version may differ. A subagent read the whole text, using a layout copy for the tables, and it reproduced the paper's four-asset examples numerically. I checked 5 quotes and 8 table rows against the text. The equations came through scattered, so I give them in words. The two figures are missing from the text.

## Summary

**Claim.** An equal risk contribution (ERC) portfolio gives each asset the same share of the portfolio's risk. Its volatility lies between that of the minimum-variance portfolio and that of 1/N. In backtests on three data sets it behaves as a middle way between the two.

**Method.**

- **The definition:** an asset's risk contribution is its weight times its marginal effect on the portfolio's volatility. The contributions sum to the volatility. ERC sets them equal, long only, with weights that sum to 1.
- **Closed forms:**
  - **Two assets:** ERC is inverse volatility. "Note that the solution does not depend on the correlation".
  - **Equal correlations across all assets:** ERC is again inverse volatility, each weight 1/σ over the sum of 1/σ.
  - **Otherwise:** no closed form. Each weight is inversely proportional to the asset's beta to the portfolio, which itself depends on the weights.
- **Theory:**
  - Volatility of minimum variance ≤ ERC ≤ 1/N.
  - ERC is the minimum-variance portfolio subject to a floor on the sum of the logs of the weights. The floor sits between none, which gives minimum variance, and the tightest, which gives 1/N.
  - "the ERC solution is unique as far as the covariance matrix Σ is positive-definite."
- **Solving it:** sequential quadratic programming on the squared gaps between risk contributions. The authors note: "Still, we were able to find examples where numerical optimization was tricky."
- **Backtests:** monthly rebalancing on the last trading day. The covariance comes from one year of daily returns. The data sets are:
  - ten US industry sectors, 1973 to 2008.
  - eight agricultural commodities, 1979 to March 2008.
  - 13 global asset classes, 1995 to 2008.

**Findings, as the source reports them.** 1/N, minimum variance (MV) and ERC, annual, before costs.

| Setting | Measure | 1/N | MV | ERC |
| --- | --- | --- | --- | --- |
| US sectors, 1973–2008 (Table 2) | return | 10.03% | 9.54% | 10.01% |
| The same | volatility | 16.20% | 12.41% | 15.35% |
| The same | Sharpe ratio | 0.62 | 0.77 | 0.65 |
| Commodities, 1979–2008 (Table 4) | return | 10.2% | 14.3% | 12.1% |
| The same | Sharpe ratio | 0.27 | 0.74 | 0.49 |
| Global asset classes, 1995–2008 (Table 6) | return | 7.17% | 5.84% | 7.58% |
| The same | volatility | 10.87% | 3.20% | 4.92% |
| The same | Sharpe ratio | 0.27 | 0.49 | 0.67 |
| The same | maximum drawdown | −45.32% | −19.68% | −22.65% |
| The same | monthly turnover | 0 | 4.16% | 2.30% |

ERC's turnover was 1.01% a month on the sectors and 1.86% on the commodities. MV's was about 5%.

## Where the claims go beyond the evidence

**No tests.** The paper reports no standard error, no test of a Sharpe-ratio difference, and no interval. Three backtests are one sample each.

**The global win rests on 2008.** The authors state that "The dramatic drawdown of the 1/n portfolio in 2008 explains to a large extent this result." So ERC's best case is one crash in which 1/N held equities and ERC held bonds.

**MV beats ERC on two of three data sets.** On the sectors and the commodities, MV has the higher Sharpe ratio. The conclusion says 1/N is "inferior in terms of performance and for any measure of risk". But on the sectors, 1/N returns 10.03% against ERC's 10.01%. The conclusion also says that MV "can expose to higher drawdowns in the short run". But on the sectors, MV has the smallest drawdowns at every horizon.

**No costs.** The authors state that the return dominance of ERC "is probably here underestimated as transaction costs are omitted". That is likely, because ERC trades less than MV, but the paper doesn't measure it.

**A small inconsistency.** The authors say the Sharpe ratios use the Fed funds rate. But on the US sectors, each Sharpe ratio equals return over volatility, as if the rate were 0. The other two tables are consistent with a positive rate.

**One risk measure.** ERC balances contributions to volatility only. The authors note that it maximises diversification "at least on an ex-ante basis".

## Use in this repo

**ERC between minimum variance and 1/N (point 1).** The repo has two of the three weightings: 1/N, and inverse volatility, in `harness.inverse_volatility` (#332) and `portfolios.weights` (#612). ERC would be a third rule for a portfolio's `weighting`. It needs the full covariance of the strategies' returns, not only their volatilities, and a numerical solve.

**How ERC differs from inverse volatility (point 2).** Only through correlation. With equal correlations, or with two holdings, the two are the same portfolio. When correlations differ, ERC gives less weight to a holding that moves with the others. The paper's own four-asset example shows the size of the gap. With volatilities of 10%, 20%, 30% and 40% and unequal correlations, ERC is 38.4%, 19.2%, 24.3% and 18.2%. The subagent's computation gives inverse volatility as 48%, 24%, 16% and 12%. The two have about the same volatility, 10.3%. But under inverse volatility, each of the first two holdings carries about 39% of the risk, not 25%.

**Is it worth it with about 10 strategies?** The paper's evidence is mixed:

- **For:** a pool of strategies is likely to have unequal correlations, for example several momentum strategies alike and one hedge. ERC caps how much risk the alike ones carry together. That is what the crash correlation (`crash.py`, #594) and the pool score (#596) look for.
- **Against:** ERC needs the covariance of about 10 strategies' returns. With short histories, that estimate is noisy, and the paper never tests ERC on short or noisy data. Inverse volatility needs only each strategy's own volatility, which is far more stable.

So a sensible order for #614 is to start with inverse volatility, and test ERC as a trial against it (#7). Use the same trailing window, and record both. Shrinking the covariance, as Ledoit and Wolf (#620, #621) propose, would make ERC's estimate more stable.

**What an ERC rule would need.** A `weighting: erc` rule in `portfolios.weights` would need these pieces:

- the trailing covariance of the strategies' book returns, from the same window as inverse volatility.
- a solver that equalises the risk contributions, checking that the result is exact (the paper's test is that the objective reaches 0).
- a fallback to inverse volatility when the solve fails or the window is too short. That follows the paper's caution about tricky optimisations.

**Turnover and costs.** ERC trades about 1% to 2% of the portfolio a month in the paper, against about 5% for MV. In the repo, a portfolio's trades between strategies net out before the venue charges them (`portfolios.combined`). So ERC's extra trading over inverse volatility would be small, and the cost model would price it.
