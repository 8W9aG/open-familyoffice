# Optimal Investment Strategies for Controlling Drawdowns

**Citation.** Sanford J. Grossman and Zhongquan Zhou (The Wharton School, University of Pennsylvania). "Optimal investment strategies for controlling drawdowns". *Mathematical Finance* 3(3), July 1993, pp. 241–276. [doi.org/10.1111/j.1467-9965.1993.tb00044.x](https://doi.org/10.1111/j.1467-9965.1993.tb00044.x). Received August 1992, final revision February 1993. No funding is stated. The issue's citation is correct.

**Status.** **Planned.** #614 builds the first portfolios, and #612's portfolio spec could carry a drawdown limit. This paper gives the optimal exposure under such a limit. No code in the repo uses it yet.

**Read.** Read on 2026-11-30 from the published PDF, 36 pages, which the maintainer supplied on the issue. Mathematical Finance sells it to subscribers only. A subagent read all of it with `pdftotext`, and checked the key equations and Figures 2.1 to 3.2 against the page images. I checked the quotes against the text myself. The figures have no tables, so their values are read from the plots. The copy is not in the repo.

## Summary

**Claim.** Take an investor who must keep wealth above a fraction α of its running maximum. That investor should hold the risky asset in proportion to the "surplus" above that moving floor. The limit lowers the growth rate by a closed-form amount. Holdings fall sharply as wealth nears a new high.

**Method.**

- **Assets.** One stock, a geometric Brownian motion with excess drift μ and volatility σ, and a riskless rate r. Trading is continuous and frictionless, and the parameters are known.
- **The constraint.** Wealth $W_t \ge \alpha M_t$ at all times, with $M_t$ the running maximum of wealth and $0 < \alpha < 1$. The drawdown limit is $1 - \alpha$.
- **The objective.** The long-run growth rate of expected utility, for constant relative risk aversion A, with log utility treated apart.
- **The method.** A Bellman equation whose value function depends on $u = W/M$. The authors call two sections heuristic, and Section 4 proves the verification theorems.

**Findings, as the source reports them.** With the floor growing at the riskless rate (λ = 0), Theorem 4.2 gives the policy in closed form:

$$
x_t = k\,(W_t - \alpha M_t), \qquad k = \frac{\mu}{\sigma^2}\cdot\frac{1}{(1-\alpha)A + \alpha}
$$

Here $x_t$ is the dollar holding of the stock. As a fraction of wealth this is $k(1 - \alpha/u_t)$: zero at the floor, and $k(1-\alpha)$ at a new high. With log utility it is $(\mu/\sigma^2)(1 - \alpha/u_t)$. Risk aversion A is replaced by $(1-\alpha)A + \alpha$, which lies between A and 1.

| Setting | Number | Value |
| --- | --- | --- |
| §2.4, λ = 0 | excess growth rate kept under the limit, against none | $1 - [1 + \tfrac{1-\alpha}{\alpha}A]^{-1}$ |
| The same, α = 0.7 (a 30% limit), A = 2 | share kept (my arithmetic from the formula) | 0.46 |
| Appendix A | the unconstrained (Merton) policy, when α > 0 | breaks the limit "with probability 1" |
| Figure 3.1, A = 2, μ/σ = 0.3, α = 0.7 | growth rate above r, as the floor grows more slowly | about 0.010 rising to about 0.021, read from the plot |
| Figures 2.1 and 2.2, α = 0.7, A = 2, μ = 0.06, σ = 0.2 | expected change in the stock fraction near a new high | about −0.9% a day and −3.8% a month, read from the plot |

In the authors' reading, the loss is "minimal" when the manager is very risk averse or the protection is slight.

## Where the claims go beyond the evidence

**No data at all.** The paper has no backtest, no historical period, no costs and no turnover. Its only numbers are illustrations with chosen parameters.

**One asset, known parameters, continuous trading.** The rule assumes μ and σ are known and that wealth can be rebalanced at every instant. A real portfolio estimates μ, which is the error that matters most (`chopra-ziemba-errors.md`), and trades in steps. A step can jump past the floor, which continuous trading never does.

**The cost is in expected utility, not in wealth.** The ratio compares excess growth rates of expected utility, for λ = 0 only. It isn't the loss in realised return.

**A conjecture and an anecdote.** The "resistance levels" that a moving floor might create in equilibrium are a conjecture. The managers' 25% drawdown limits rest on "the authors' knowledge and experience".

**Small slips.** The abstract cites Grossman and Vila (1989), but the references list 1992. Protter (1985) is cited but not listed, and the "monthly" step h = 0.088 isn't 1/12.

The authors flag two sections as heuristic and prove the results in Section 4.

## Use in this repo

**It is the rule `elements-of-quantitative-investing.md` uses.** Paleologo's §13.4 states the log-utility case as $f_t = (\mu/\sigma^2)(1 - (1-D)/(1-d_t))$. With α = 1 − D and $u_t = 1 - d_t$, that is this paper's rule. Paleologo's simulation, where it beats fractional Kelly, also ignores costs.

**What #612's portfolio spec would need.** A drawdown limit D (so α = 1 − D), the book's high watermark, an estimate of μ/σ² for the book, and a scale for A. The sizing is $k(1 - \alpha/u_t)$ of the book, applied at each rebalance. The harness's gate (#835) rebalances once per horizon period, so the floor can be crossed between rebalances. A test should count those crossings.

**The cost in growth, for a pool of strategies.** With a 30% limit and A = 2, the book keeps about 46% of its excess growth of expected utility. A tighter limit keeps less. #614 should report a drawdown-limited portfolio beside the same pool without the limit, so the cost is measured, not assumed.

**Few assets and short histories.** The paper treats one risky asset with known μ. #614's pool of about ten strategies has short, noisy histories, so μ/σ² is poorly estimated. Fractional sizing, as `kelly-parameter-uncertainty.md` argues for Kelly, applies here too.

**Every choice is a trial.** The limit D, the risk aversion A, the window that estimates μ and σ, and the rebalance interval are trials in the ledger (#7).
