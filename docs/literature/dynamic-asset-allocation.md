# Dynamic Strategies for Asset Allocation

**Citation.** André F. Perold and William F. Sharpe. `Dynamic strategies for asset allocation`. *Financial Analysts Journal* 44(1), January–February 1988, pp. 16–27. [doi.org/10.2469/faj.v44.n1.16](https://doi.org/10.2469/faj.v44.n1.16). Crossref gives the same volume, issue and pages. The PDF reviewed here is the reprint in the *Financial Analysts Journal* 51(1), January–February 1995, pp. 149–160 ([doi.org/10.2469/faj.v51.n1.1871](https://doi.org/10.2469/faj.v51.n1.1871)), part of a set marked "1985–1994". Its footer says "Reprinted from Financial Analysts Journal (January/February 1988):16–27", which matches the issue. The article gives no affiliations, funding or data, because it has no empirical test.

**Status.** **Planned.** #614 builds the first portfolios, and `open_familyoffice/portfolios.py` (#299) rebalances to fixed weights each period. This article says what that choice does: it wins in choppy markets and loses in trending ones. No code in the repo uses its other rules.

**Read.** Read on 2026-11-29 from the PDF that the maintainer attached to the issue, a 12-page scan with no text layer. I read all of it by OCR (tesseract at 300 dpi), including Tables 1 to 4, the appendix and the footnotes. I checked the appendix's constant-proportion payoff formula against the page image, because the OCR garbled it. I saw the figures only as OCR fragments, so I take their content from the text.

## Summary

**Claim.** A dynamic strategy is a rule for rebalancing, and its shape decides when it wins. Rules that buy as prices fall and sell as they rise have concave payoffs, and win in flat, choppy markets. Rules that sell as prices fall and buy as they rise have convex payoffs, and win in trending markets. Neither is best for every investor, and the right one matches the investor's tolerance for risk.

**Method.** A conceptual article, with two assets, stocks and bills, and worked examples that rebalance after each 10-point move in the market. It compares four rules by their payoff diagrams (wealth against the market's level) and their exposure diagrams (stock holding against wealth):

- **Buy-and-hold.** Buy a mix, such as 60/40, and never trade. The payoff is a straight line.
- **Constant mix.** Rebalance to fixed weights. It buys stocks as they fall and sells them as they rise.
- **Constant-proportion portfolio insurance (CPPI).** Hold $m \times (\text{assets} - \text{floor})$ in stocks, with $m > 1$. It sells as stocks fall and buys as they rise. Buy-and-hold is the case $m = 1$, and constant mix is a zero floor with $0 < m < 1$.
- **Option-based portfolio insurance (OBPI).** Replicate bills plus calls up to a horizon, by the Black–Scholes formula.

The appendix gives the payoff of a constant-proportion rule, rebalanced continuously and at no cost, in closed form. Here $S$ is the stock index, $r$ the bill rate and $\sigma$ the volatility:

$$
A_t = F_t + (A_0 - F_0)\left(\frac{S_t}{S_0}\right)^m e^{(1 - m)(r + 0.5\,m\sigma^2)t}
$$

**Findings, as the source reports them.**

| Result | Setting | Number |
| --- | --- | --- |
| A fall then a recovery | 60/40 constant mix, the market 100 → 90 → 100 (Table 4) | Ends at $100.27, against $100.00 for buy-and-hold |
| A steady fall | 60/40 constant mix, the market 100 → 0 in 10-point steps (Table 2) | Ends at $11.19, against $40.00 for buy-and-hold |
| A steady rise | The same, 100 → 200 (Table 3) | Ends at $152.48, against $160.00 for buy-and-hold |
| CPPI's protection | Floor $75, multiplier 2 | The floor holds unless the market falls more than $1/m$ = 50% between rebalances |
| A "rolling" floor | CPPI with the floor kept at 80% of assets | It becomes a constant-mix rule, with no protection |

## Where the claims go beyond the evidence

**No data.** The article's figures for 2,000 outcomes come from simulated paths, and its tables from stylised moves. It doesn't test any rule on market history.

**No costs.** The examples trade at every 10-point move. The appendix's formula assumes continuous, costless rebalancing. The authors note that a threshold rule is how rebalancing works in practice, but they don't price it.

**The market-level argument is a conjecture.** The article argues that whichever rule is most popular subsidises the other, and that too much insurance makes markets more volatile. It offers no test of this.

**Credit.** The article is exact about what each rule is, and shows the families as special cases of one formula. It also warns that resetting a rule's parameters can change its character entirely.

## Use in this repo

**The four rules and their markets (point 1).** The appendix's formula makes the trade-off explicit. With $0 < m < 1$ and no floor, the exponent's volatility term $0.5(1 - m)m\sigma^2$ is positive. That is the gain a constant mix makes from reversals. For CPPI, with $m > 1$, the same term is negative, and volatility costs it. Buy-and-hold, with $m = 1$, neither gains nor pays. The sign of $(1 - m)$ decides which kind of market a rule needs.

**Fixed weights for the pool (point 2).** `portfolios.py` rebalances to fixed weights each period, a constant-mix rule. By the article, the pool then gains when its strategies move against each other and revert, and loses when one strategy keeps outperforming. A strategy that trends for years will be sold as it rises. Three consequences for #614:

- **The rebalance rule is a trial.** The frequency, or a threshold such as the article's 10 points, changes the result, and costs grow with it (#7, #9).
- **Buy-and-hold is the natural benchmark for a fixed-weight pool.** The difference between the two isolates the rebalancing effect, which the article's tables show can go either way. A study should report it.
- **A floor or a multiplier is a further rule, not a parameter.** CPPI and OBPI change the pool's payoff shape. The article's warning about resetting applies: a floor kept at a fixed share of assets turns CPPI back into a constant mix.

**Against the other reviews.** `kelly-criterion.md` reviews Kelly sizing, which holds a fixed fraction of a growing bankroll. So it rebalances like a constant mix. The term $0.5(1 - m)m\sigma^2$ is then the gap between a fixed-fraction bettor's growth and a buy-and-hold one's. That link is my step, not the article's.

**For the maintainer.** None. The article suggests no change to the decision rule.
