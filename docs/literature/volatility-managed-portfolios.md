# Volatility-Managed Portfolios

**Citation.** Alan Moreira and Tyler Muir (Yale School of Management), as the working paper gives them. "Volatility-managed portfolios". *Journal of Finance* 72(4), 2017, pp. 1611–1644. [doi.org/10.1111/jofi.12513](https://doi.org/10.1111/jofi.12513). Working paper: [NBER w22208](https://www.nber.org/papers/w22208), April 2016, revised June 2016. The journal details come from Crossref. The data are Kenneth French's factors, Hou, Xue and Zhang's factors, and the carry factor of Lustig, Roussanov and Verdelhan. The French and HXZ factors are public. The front page states no funding and no industry affiliation. No code is shared.

**Status.** **Planned.** #605 would backtest the rule on SPY through the harness, after costs and financing. #604 first reviews the reply by Cederburg et al. (2020). No code in the repo uses the paper yet.

**Read.** Read on 2026-11-29 from the NBER working paper of June 2016, 57 pages. I extracted the PDF's text and read it myself. I read Sections 1 to 3, the appendix's Sections A.1 to A.5, and Tables 1 to 6 in the source's own text. I read Sections 4 and 5, the theory and the equilibrium models, only quickly. The figures came through only as axis labels, so I have Figure 3's drawdowns only as the text describes them. I didn't read the 2017 journal version, so the numbers below are the working paper's.

## Summary

**Claim.** A portfolio that takes less risk when its volatility was high earns a large alpha over the unscaled factor. Last month's volatility predicts this month's volatility well, and it barely predicts the return. So scaling by the inverse of variance raises the Sharpe ratio. The pattern holds for the market, value, momentum, profitability, investment, return on equity and currency carry factors.

**Method.**

- **The rule.** Each month, the managed return is $f^\sigma_{t+1} = (c / \hat\sigma^2_t)\, f_{t+1}$. Here $f$ is the factor's excess return, and $\hat\sigma^2_t$ is the previous month's realised variance from 22 daily returns.
- **The scale.** The constant $c$ gives the managed factor the same unconditional volatility as the unscaled one. It is set on the full sample. The authors write that "c has no effect on our strategy's Sharpe ratio".
- **The test.** A spanning regression of the managed factor on the unscaled one: $f^\sigma = \alpha + \beta f + \varepsilon$. A positive $\alpha$ means that scaling raises the Sharpe ratio. The appraisal ratio $\alpha/\sigma_\varepsilon$ gives the new Sharpe ratio as $\sqrt{SR^2 + (\alpha/\sigma_\varepsilon)^2}$.
- **The data.** Monthly and daily French factors from 1926 for the market, size, value and momentum. From 1963 for profitability and investment, from 1967 for HXZ, and from 1983 for carry. The sample ends in 2015. Standard errors "adjust for heteroscedasticity".
- **Robustness.** Mean-variance efficient combinations of factors, sub-periods, recession betas, transaction costs, leverage caps, options for leverage, 20 OECD indices, and a common volatility factor.

**Findings, as the source reports them.** Annualised percent, before costs unless stated, with standard errors in brackets.

| Setting | Number | Value |
| --- | --- | --- |
| Market, 1926–2015 (Table 1) | alpha, beta | 4.86 [1.56], 0.61 |
| Momentum (Table 1) | alpha | 12.51 [1.71] |
| Size (Table 1) | alpha | −0.58 [0.91] |
| Market (Table 2) | original Sharpe ratio, appraisal ratio | 0.42, 0.33 |
| Market, by 30-year period (Table 2) | alpha | 8.11 [3.09], 2.06 [2.82], 4.22 [1.66] |
| Market, in recessions (Table 3) | beta outside, change inside | 0.83, −0.51 |
| Market, cost of 10 bps a trade (Table 4) | alpha | 3.98 |
| Market (Table 4) | mean absolute change in weight a month | 0.73 |
| Market (Table 4) | break-even cost a trade | 56 bps |
| Market, weight capped at 1 (Table 4) | mean return, alpha | 5.61, 2.12 |
| Market, weight capped at 1.5 (Table 4) | mean return, alpha | 7.18, 3.10 |
| Market (Table 5) | weight at the 50th, 90th, 99th percentile | 0.93, 2.64, 6.39 |
| Market, 1986–2012 (Table 5) | Sharpe ratio: buy-and-hold, scaled, scaled through calls | 0.39, 0.59, 0.54 |
| 20 OECD indices (Appendix A.2) | Sharpe ratio gain, share that gains | 0.15, 80% |
| Market (Appendix A.3) | downside beta | 0.11, not significant |

The scaled market grows from \$1 in 1926 to "around \$20,000", against "about \$4,000" for buy-and-hold, at the same volatility.

## Where the claims go beyond the evidence

**The scale uses the whole sample.** The constant $c$ is set so that the managed factor's volatility equals the unscaled factor's over 1926–2015. The authors are right that $c$ doesn't change the Sharpe ratio. But it sets the leverage, and so the size of the alpha and the weights in Table 5. An investor in 1926 couldn't know it. Each figure that depends on leverage, such as the \$20,000, has this look-ahead.

**A spanning alpha isn't a tradable edge.** The alpha is the intercept of the managed factor on the unscaled one. A positive alpha says that some mix of the two has a higher Sharpe ratio. It doesn't say that the managed factor alone earns more than the market. Capped at no leverage, its mean return falls from 9.47% a year to 5.61%, while its alpha is still 2.12%.

**The costs cover the market only, and the high ones aren't checked.** Table 4 charges 1, 10 and 14 bps a trade for the market alone. The authors say that they "do not have good measures of transaction costs" for the other factors, and the momentum alpha is the largest. The market's break-even cost is 56 bps, so the conclusion holds for cheap index trading. No cost of leverage is charged. The weight passes 2.64 a tenth of the time.

**Neither Sortino nor drawdown is measured.** The paper shows drawdowns in Figure 3 and calls them "typically less severe". It gives no number for either, and no Sortino ratio. It reports the left tail only by kernel plots.

**No correction for the search.** Nine factors, seven combinations, several variance measures, caps and horizons are tested, with errors that allow for heteroscedasticity only. No multiple-testing correction is applied. Monthly returns of a scaled factor can be autocorrelated, and the errors don't allow for it.

**The middle period is weak.** In 1956–1985 the market's alpha is 2.06% with an error of 2.82, which isn't significant. The authors say that volatility varied less then, which is a fair reading.

**Credit.** The rule is simple and has no parameter but $c$. The authors test caps on leverage, an option route to leverage, and international indices. They report the period in which the effect is weak.

## Use in this repo

**#605: the rule as a strategy, on SPY.** The rule needs only daily returns, so Yahoo's SPY gives it, from 1993. Each month, the weight is $c$ over the previous calendar month's realised variance. The French library's `ff3.Mkt-RF` (#330) gives the market from 1926, so the paper's numbers can be checked before costs. $c$ must be fixed without the whole sample, for example as a volatility target set in advance. Each variant that #605 runs is a trial in the ledger (#7):

- the variance or the volatility.
- realised or expected variance.
- the cap: none, 1, 1.5 or 2.
- the target volatility.

**Costs and leverage (#9, #554, #219).** The paper's own costs support the market: its break-even cost of 56 bps is far above the cost of trading SPY. Leverage is the larger cost. The IBKR model charges a margin spread of 1.5% a year on borrowed cash (`costs.py`), and `simulate` now charges it (#554). At a weight of 2.64, the strategy borrows 1.64 times capital, which costs about 2.5% a year at that spread. That is my own estimate. The weight is that high only a tenth of the time, so the cost over the whole run is lower, but #605 must measure it. The paper calls a cap of 1.5 "consistent with a standard margin requirement", and that cap keeps an alpha of 3.10%. The stress report (#219) shows the leverage that each run uses.

**Sortino and drawdown, which the project hill-climbs.** The paper gives no number for either. The rule cuts exposure after a volatile month. The authors write that "periods of very low market returns are typically preceded by periods of high volatility". So it should lower the drawdown, as Figure 3 suggests. A crash after a calm month meets the strategy at high leverage. The authors say such crashes are "just not frequent enough" to make it riskier than buy-and-hold. #605 must report the Sortino ratio and the maximum drawdown with their errors (`sortino-omega-intervals.md`, `maximum-drawdown.md`).

**The benchmark (#261) is the market-neutral question again.** The verdict needs the mean return after costs to beat buy-and-hold of SPY. A strategy with a large alpha and a lower mean, such as the version capped at 1, fails that test. This is the same question that `betting-against-beta.md` raised, now item 6 of the maintainer's decisions in `docs/soundness.md`. The pool score (`docs/soundness.md`, S2) judges the rule better, because it scales the pool to a set risk.

**It isn't the repo's inverse-volatility benchmark.** `harness.inverse_volatility` (#332) weights assets by their own volatility across a cross-section. That is risk parity, which Table 6 controls for. Moreira and Muir scale one portfolio's total exposure over time. The two answer different questions.

**After publication (#604).** The sample ends in 2015. Cederburg, O'Doherty, Wang and Yan (2020) published a reply in the *Journal of Financial Economics*. This page doesn't review it, and #604 does, before #605 runs.
