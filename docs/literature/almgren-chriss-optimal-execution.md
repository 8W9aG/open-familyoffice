# Optimal Execution of Portfolio Transactions

**Citation.** Robert Almgren (University of Toronto, Departments of Mathematics and Computer Science) and Neil Chriss (ICor Brokerage, and Courant Institute of Mathematical Sciences). "Optimal execution of portfolio transactions". *The Journal of Risk* 3(2), 2001, pp. 5–39. [doi.org/10.21314/JOR.2001.041](https://doi.org/10.21314/JOR.2001.041). The preprint carries the date December 2000. The issue read it from a mirror: [optliq.pdf](https://www.smallake.kr/wp-content/uploads/2016/03/optliq.pdf). The authors began the paper when Almgren was at the University of Chicago. Chriss was then at Morgan Stanley Dean Witter, and later Goldman Sachs Asset Management. The acknowledgements thank staff of Goldman Sachs Asset Management, ITG and Merrill Lynch. The paper states no funding, and gives no code or data. Crossref gives the same journal details, with an issue date of January 2001. It lists no retraction or correction.

**Status.** **Planned.** #699 would charge impact on each fill, and #1382 reports capacity under it (`fees/capacity.py`). The harness already charges the paper's fixed cost, half the spread plus fees, but no impact. No code schedules an order across bars. [`papers/strategy-families/README.md`](../../papers/strategy-families/README.md) cites the paper for family 7, stochastic control.

**Read.** Read on 2026-12-14 from the December 2000 preprint, 41 pages. A `web-fetch` subagent could not decode the PDF. I extracted its text layer with `pdftotext -layout`, and read Sections 1 to 5 and Appendices A.1 to A.3 in the source's own text. I only skimmed Appendix A.4, the two-security example, and did not read the reference list closely. The text layer breaks the displayed equations. I rebuilt each equation below from the paper's prose. I checked them by recomputing the paper's κ ≈ 0.6 a day for its example. I saw Figures 1 to 5 only as axis labels and captions. I did not read the published version.

## Summary

**Claim.** A trader who must sell a block in a fixed time faces a trade-off. Fast selling pays more market impact, and slow selling carries more price risk. For linear impact, the paper gives the whole efficient frontier of schedules in closed form. A trader picks a point on it by risk aversion or by value at risk.

**Method.** A model of one sale, with extensions.

- **Prices.** The price follows an arithmetic random walk with volatility σ, and no drift. Selling $n_k$ units in an interval of length τ moves it by a permanent impact $\tau g(n_k/\tau)$. Each sale also pays a temporary impact $h(n_k/\tau)$ that "does not appear in the next 'market' price".
- **Cost.** The cost is the implementation shortfall, the start value less the capture, as in Perold (1988). Its mean $E(x)$ and variance $V(x) = \sigma^2 \sum_k \tau x_k^2$ depend on the holdings $x_k$ at each time.
- **Linear impact.** The paper takes $g(v) = \gamma v$ and $h(v) = \epsilon\,\mathrm{sgn}(v) + \eta v$. Then $E(x) = \tfrac12 \gamma X^2 + \epsilon \sum |n_k| + (\tilde\eta/\tau) \sum n_k^2$, with $\tilde\eta = \eta - \tfrac12\gamma\tau$. The permanent part is "a fixed cost independent of path".
- **The frontier.** Minimising $E + \lambda V$ for each risk aversion λ traces the frontier. The optimal holdings are $x_j = X \sinh(\kappa(T - t_j)) / \sinh(\kappa T)$, with $\kappa \approx \sqrt{\lambda\sigma^2/\eta}$ for short intervals. The paper calls $\theta = 1/\kappa$ the trade's "half-life".
- **Baselines.** The "naïve" strategy sells equal parts in each interval ($\lambda = 0$). It minimises the expected cost. Selling everything in the first interval minimises the variance.
- **Extensions.** Section 3.2 defines liquidity-adjusted value at risk (L-VaR). Section 4 adds a drift, serial correlation, and a scheduled event that shifts the parameters. Appendix A takes several correlated securities.
- **Data.** None. The parameters of the example come from rules of thumb. The paper fits no parameter to trades or quotes.

**Findings, as the source reports them.**

| Topic | The paper's statement or number | Setting |
| --- | --- | --- |
| Fixed cost ε | "A reasonable estimate for ε is the fixed costs of selling, such as half the bid-ask spread plus fees" | Section 1.5 |
| Temporary impact η | "It is more difficult to estimate η". It is the term where "the approximation (7)" is "most doubtful" | Section 1.5 |
| Example | 1 million shares at USD 50, 30% annual volatility, a spread of 1/8, a median daily volume of 5 million shares | Section 3.4, Table 1 |
| η in the example | Trading 1% of the daily volume costs one spread, so η = 2.5 × 10⁻⁶ | Section 3.4 |
| γ in the example | "Price effects become significant when we sell 10% of the daily volume", taken as one spread, so γ = 2.5 × 10⁻⁷ | Section 3.4 |
| Optimal schedule | With λ = 10⁻⁶, κ ≈ 0.6 a day, so κT ≈ 3 over T = 5 days | Section 3.4 |
| The naïve strategy | "A first-order reduction in variance can be obtained at the cost of only a second-order increase in expected cost" | Section 5 |
| Size | With linear impact, "different sized baskets of the same securities will be liquidated in exactly the same fashion" | Section 2.3 |
| Drift | The gain from a known drift is "negligible compared to the impact costs" of an institutional sale | Section 4.1 |
| Serial correlation | USD 19 to 2,571 a day, for ρ from −0.1 to −0.5 on ten-minute moves and η from 1% to 10% of volume per spread | Section 4.2, Table 2 |
| Scheduled news | The optimal strategy is "piecewise static": one schedule to the event, then one for its outcome | Section 4.3, Figure 4 |

## Where the claims go beyond the evidence

**The paper measures no parameter.** The example sets ε, η and γ from the spread and the daily volume by rules of thumb. The paper cites no data for "a common rule of thumb", and reports no sample, fit or interval.

**Linear temporary impact is the weak link, and the authors say so.** They call (7) "most doubtful", and say that super-linear costs are "more realistic" for large baskets. Their suggestion is to choose η by the size of the problem, "recognizing that the model is at best only approximate". So the closed-form schedules hold only for the linear case.

**One unit of time per period.** The model charges each interval's sale as one temporary impact that is gone by the next interval. It gives no decay over time. The continuous-time limit is "at best a mathematical convenience".

**The arithmetic random walk suits short horizons only.** The authors say so in footnote 8. Their example sells over five days, where that is fair.

**The value-of-information results rest on the same model.** The drift and serial-correlation gains are small under linear impact with the example's parameters. Footnote 17 extends the correlation result to a power law, but only as an asymptotic argument.

**Credit to the authors.** They name the scaling flaw of the linear model themselves (Section 2.3). They name the reevaluation problem of the value-at-risk objective, and call it "an open problem" (Section 3.2).

## Use in this repo

**The harness already charges ε.** `CostModel.charge` (`open_familyoffice/costs/costs.py`) charges the fee and half the quoted spread on each fill. That is the paper's ε, "half the bid-ask spread plus fees". `charge` accepts an `impact`, but no caller passes one. So the harness has ε, and neither η nor γ (#699).

**The frontier needs a schedule that the harness doesn't have.** The harness fills each order at one bar's price. It splits an order only when the 10% volume cap cuts a fill, and then trades the rest at the next bar. The paper's frontier chooses how to spread one order over many intervals. The strategy-families paper lists "orders split across the bars of a day" as missing from family 7. This page doesn't propose to build it, for the reason in the third point below.

**The bars and spreads can set the parameters only by the paper's rules of thumb.** The paper's η and γ need the quoted spread, the daily volume and the volatility. The registry's bars give the volume and the volatility, and the liquid funds have issuer quotes for the spread. So the repo could copy the paper's rules. But that gives a calibration, not a measurement. A measured η needs the repo's own fills, or order-book data, and it has neither. Currency bars report no volume, so neither rule applies to them.

**At the project's sizes, the linear rule prices small orders lower than the square-root law.** My arithmetic uses the example's spread of 25 bp and daily volatility of 1.9%. The paper's η charges 1 bp for 0.04% of the day's volume. Square-root impact with a constant of 1 charges 3.8 bp. The two cross near 0.6%. At 1% they charge 25 bp and 19 bp. At 10%, the linear rule charges 250 bp against 60 bp. The repo's orders are mostly far below 0.6% of the volume. So #699's square-root form, from [`trades-quotes-prices.md`](trades-quotes-prices.md) and [`price-impact-handbook.md`](price-impact-handbook.md), suits them better than the paper's linear form.

**The cost that a schedule saves is small at USD 100,000.** A schedule can't reduce ε, which is paid on every unit. It can only reduce the impact term. [`papers/order-book-depth/`](../../papers/order-book-depth/README.md) finds a median largest position of 0.04% of a bar's mean volume for daily equity strategies. Under the paper's own rule, that impact is 0.04 spreads, against an ε of 0.5 spreads. Spreading it over five days saves at most four fifths of 0.04 spreads (my arithmetic). Crypto's daily strategies reach a median of 22.6% at their worst point, where a schedule would matter. But that point falls in thin early years. In their last year, the strategies that pass have a capacity a median 373 times larger. So no execution model is worth building before #699 charges the cost.

**Within one day, a schedule saves nothing under the square-root law.** The square-root law charges a day's total order against the day's volume. `order-book-depth` already says that an hourly strategy's fills in one day "should add up to one order". So splitting that order across the day's bars leaves its charge the same. Only the linear model of this paper rewards the split. That difference should be stated in #699, and a comment there records it.

**Capacity, for #1382.** The paper's L-VaR is the lowest value at risk of any schedule that sells within a horizon. #1382 could report it beside a capacity, as the loss to close a position in a stated time. That needs #699's impact model first, so it is a note for #1382, not a new issue.

**Scheduled news matches the repo's event strategies, but only for execution.** Section 4.3 trades one schedule to an event and another after it. The repo has strategies on Fed and auction days, but they hold one weight a bar. The section bears on how an order would be worked around the event, which the harness doesn't model.

**The review opens no new issue.** #699 holds the impact charge and #1382 the capacity. The comment on #699 records the linear and square-root comparison above.
