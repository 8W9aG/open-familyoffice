# Characteristics of Risk and Return in Risk Arbitrage

**Citation.** Mark Mitchell (Harvard Business School) and Todd Pulvino (Kellogg School of Management). "Characteristics of Risk and Return in Risk Arbitrage." *The Journal of Finance* 56(6), December 2001, pp. 2135–2175. [doi.org/10.1111/0022-1082.00401](https://doi.org/10.1111/0022-1082.00401). The data are CRSP returns and deal terms read from the Dow Jones News Service and the *Wall Street Journal*, none of it released. Hedge fund returns came from an unnamed large investor in merger arbitrage funds. No code, and no funding or conflicts statement. The authors thank "active arbitrageurs", and several cost inputs come from conversations with practitioners.

**Status.** **Planned.** #8 holds the metrics with their errors. This paper shows that a strategy with a high Sharpe ratio can be short a crash, and how to measure that. No code in the repo uses it yet.

**Read.** Read on 2026-11-27. The journal is behind a paywall. I read the published PDF that John Cochrane's site hosts ([johnhcochrane.com](https://www.johnhcochrane.com/s/mitchell-pulvino-characteristics-of-risk-and-return-JF.pdf)), 41 pages. A subagent extracted the text with `pdftotext` and read all of it. It read Tables II to V and Figures 4 and 5 as page images. I checked six quotes, and recomputed the put price and the replicating portfolio's cost.

## Summary

**Claim.** Risk (merger) arbitrage buys the target after a merger is announced and, in stock deals, shorts the acquirer. Its returns barely move with the market in flat or rising months. In sharp market falls, they fall with it, because deals fail more often then. So the strategy is like selling index puts. After costs and with the option-like risk priced, it earns about 4% a year above the risk-free rate.

**Method.**

- **The deals.** 4,750 cash mergers, cash tenders and simple stock swaps, 1963–1998, from CRSP. A position opens at the close on the day after the announcement. It closes when the target delists, or on the day after a failure is announced.
- **Two portfolios.** VWRA weights every deal by the target's value, with no costs and free shorting. RAIM is a $1 million fund from 1963. It caps each deal at 10% of the fund and at a 5% price impact. It pays commissions and a modelled price impact.
- **Piecewise market beta.** Excess returns are regressed on the market's, with one beta below a threshold and another above it. The threshold, −4% a month, fits best in sample.
- **Option replication.** The fitted line is a bond plus 0.492 short one-month index puts struck at the threshold. The alpha is the difference between $100 and the cost of that portfolio, priced with Black–Scholes and, for 1987–1996, with real put prices.
- **Hedge funds.** The same regression on the HFR merger arbitrage index and on 10 funds, 1990–1998.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| VWRA, no costs, 1963–1998 | annual return, Sharpe ratio | 16.05%, 1.06 |
| RAIM, with costs and limits | the same | 10.64%, 0.57 |
| CRSP value-weighted index | the same | 12.24%, 0.40 |
| The gap from VWRA to RAIM | direct costs, price impact, position limits | about 1.5%, 1.5%, 2.5% a year |
| RAIM, CAPM | alpha per month (SE) | 0.29% (0.10%) |
| RAIM, market above −4% | alpha per month, beta | 0.53%, 0.02 |
| RAIM, market below −4% | beta (SE) | 0.49 (0.07) |
| Option replication, RAIM | excess return per year | 4.0% (3.5% with real put prices) |
| RAIM with no interest on short proceeds | annual return | 8.62% |
| RAIM started with $10 million | annual return | 6.85% |
| HFR index, 1990–1998, below −4% | beta | 0.60 |

The replication checks: a put struck at $96.51 with 15% volatility costs about $0.40. The bond plus 0.492 short puts then costs $100.33, which is 4.1% a year compounded.

## Where the claims go beyond the evidence

**The 4% has no error.** The paper says risk arbitrage "generates significant excess returns" after the option adjustment. It gives no standard error or test for the 4.0%, 3.5% or 3.6% figures.

**The threshold is chosen in sample.** The −4% kink is the value that fits best. The standard errors don't allow for that search, and the hedge fund test reuses the same threshold over years inside the sample.

**The costs rest on assumptions.** The price-impact model was fitted on 1993–1997 trades in ordinary periods, and the authors say it "may understate" earlier costs. Interest on short proceeds alone is worth 2% a year. Starting with $10 million instead of $1 million cuts the return by 3.79 points, so the result depends on capacity.

**The intro and the body differ.** The introduction gives 50 basis points a month (6.2% a year) and a down-market beta of 0.50. The body and Table IV give 53 basis points (6.5%) and 0.49. The introduction also says the alphas of earlier studies "do not represent excess returns". The conclusion says linear models "do not result in large errors" in measuring them. The main difference from earlier studies is costs, as the paper says.

**Other errors.**

- In Table V the tender-offer dummy has a coefficient of −0.236, but its marginal effect is printed as +0.065. The probit uses 4,740 deals of the 4,750, without explanation.
- The text calls a cut from 10.64% to 10.05%, with a 20% position cap, "negligible".
- It says HFR's beta is "more negative in depreciating markets". HFR's beta is larger and positive, 0.60 against 0.47.
- The paper never gives an overall failure rate, or the average loss on a failed deal.

**Credit.** The authors model costs, position limits and capacity, where earlier studies used event-time returns that no fund could earn. They show how each assumption moves the return. They test their portfolio against real hedge funds, and price the option with real put prices as well as Black–Scholes.

## Use in this repo

**A Sharpe ratio can hide a short put.** RAIM's Sharpe ratio is 0.57, above the market's, but it loses in crashes. The paper says "the Sharpe ratio may not be appropriate" for such payoffs. #8 should report, beside the Sharpe ratio, the beta in down markets and in up markets, as the paper's three parameters.

**Report returns in bad months.** The harness (#87) should report a strategy's returns in the months when its benchmark falls most. The maximum drawdown review (`docs/literature/maximum-drawdown.md`) and the downside measures (`docs/literature/sortino-price-downside-risk.md`) give the measures.

**Charge what an event-driven fund pays.** An event strategy's backtest should open the day after the announcement, cap each position, and charge commissions and price impact. It should state its interest on short proceeds and idle cash. The cost model (#9) holds these. In this paper they take returns from 16% to under 11% a year.

**Use calendar time.** The paper rejects returns averaged in event time, which assume capital earns them without a gap. The event-study review (`docs/literature/event-studies.md`) gives the event-time method. A strategy's return must still come from a calendar-time portfolio.

**Capacity decides the result.** Returns fall with the fund's size. A strategy in the registry should state the capital that its backtest assumes.

**A question for the maintainer.** Should #8 add the down-market and up-market betas, with a stated threshold, as standard metrics for every strategy, or only for event-driven ones?
