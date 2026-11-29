# Dynamic Trading with Predictable Returns and Transaction Costs

**Citation.** Nicolae Gârleanu (Haas School of Business, UC Berkeley, and NBER) and Lasse Heje Pedersen (Copenhagen Business School, NYU and NBER). "Dynamic Trading with Predictable Returns and Transaction Costs". NBER Working Paper 15205, August 2009, [nber.org/papers/w15205](https://www.nber.org/papers/w15205). The published version is in *The Journal of Finance* 68(6), 2013, pp. 2309–2340, which I did not read. The issue's citation matches it. Disclosure: Pedersen "is affiliated with AQR Capital Management", which "may apply some of the principles discussed in this research".

**Status.** **Planned.** #614 builds the project's first three portfolios, and this is one of the reviews it rests on. A strategy rule here can't yet say "trade part of the way" (#612's grammar), and the cost model charges no price impact. So no code in the repo uses it yet.

**Read.** Read on 2026-11-29 from the NBER working paper, 47 pages, extracted with `pdftotext` in reading order and in its layout. The text cites volume data from December 2010, so it is a revision after the August 2009 date. A subagent read the whole text, and I checked 10 quotes and Table II against it. The equations came through scattered, so I give the formulas in words. The figures and the footnotes are missing from the text.

## Summary

**Claim.** When returns are predictable and trading costs grow with the square of the trade, the best policy has two parts. First, aim at a portfolio that weighs each signal by how long it lasts, favouring slow signals. Second, trade only part of the way towards that aim each period, at a fixed rate that falls as costs rise.

**Method.**

- **The model:** returns are predicted by factors, each of which decays at its own rate. A trade costs half of λ times the trade's size, weighted by the covariance of returns, so cost is quadratic and proportional to risk. The investor maximises discounted mean-variance utility net of costs.
- **The solution, in closed form:**
  - **Trade partly towards the aim.** Each period, the position moves a fixed fraction a/λ of the way from yesterday's position to the aim. In the authors' words: "the optimal portfolio always rebalances by fixed fraction towards the aim". "The trading rate is decreasing in transaction costs λ and increasing in risk aversion γ."
  - **Aim in front of the target.** The aim is a weighted average of today's Markowitz portfolio and the Markowitz portfolios expected in the future. Each factor's weight is scaled down by its decay rate. So "An investor facing transaction costs should trade more aggressively on persistent signals than on fast mean-reverting signals".
- **An application:** 15 liquid commodity futures, January 1996 to January 2009, daily. The signals are rolling Sharpe ratios over 5 days, 1 year and 5 years. Costs are calibrated from the volume of each contract. The rolls are free.

**Findings, as the source reports them.** Table II, annual Sharpe ratios, commodities 1996–2009.

| Strategy | Gross, base cost | Net, base cost | Gross, high cost | Net, high cost |
| --- | --- | --- | --- | --- |
| Markowitz, traded fully each day | 0.83 | −9.84 | 0.83 | −10.11 |
| Dynamic optimisation | 0.62 | 0.58 | 0.58 | 0.53 |
| Static, 3% of the way to Markowitz each day | 0.58 | 0.46 | 0.58 | 0.33 |
| Static, 2% | 0.52 | 0.46 | 0.52 | 0.39 |

The signals' half-lives are 2.4 days, 206 days and 700 days. The gain comes because "the dynamic strategy gives less weight to the five-day signal because of its fast alpha decay."

## Where the claims go beyond the evidence

**The regression is in sample.** The authors state that "a more realistic analysis would consider rolling out-of-sample regressions." The signals' weights and decay rates come from the whole sample.

**The headline gain is larger than the text says, and it has no test.** The text says the dynamic strategy's net Sharpe ratio "is about 20% better" than the best static one. From Table II, it is 0.58 against 0.46 (26%) at the base cost, and 0.53 against 0.39 (36%) at the high cost. The paper reports no standard error on either Sharpe ratio.

**Costs are imposed, not measured.** The cost parameter comes from an equity estimate of impact, scaled by each contract's volume, and then set proportional to the return covariance. The authors state that the aim is "simply to illustrate the economic insights". The volume data come from 2010, after the sample.

**Quadratic costs drive the result.** Partial trading is the best policy because a cost that grows with the square of the trade punishes large trades. With costs that are linear in size, such as a spread, the best policy is different. It doesn't trade inside a band, and outside it trades to the band's edge. The authors contrast the two.

**One application, with free rolls.** The paper tests one asset class. Its rolls cost nothing, which is a simplification for futures held daily.

## Use in this repo

**Trade partly towards an aim (point 1).** The repo's strategies trade to their targets in full at each rebalance (`harness.simulate`). A rule (#612) states its target shares, and the harness moves to them. The paper's policy would need a new sizing option, for example:

- **A trading rate:** move a stated fraction of the way from the held shares to the rule's target each period. The rate is a named parameter, and so a trial (#7).
- **Signal weights by decay:** the rule already weighs signals by its own parameters. Weighing them by decay needs each signal's half-life, from past data only.

That option belongs in the interpreter (`interpreter.size`), as an operator with tests, which is the grammar's route for new behaviour (#612).

**But the repo's costs aren't quadratic.** The cost model charges a fee and half the spread for each fill (`costs.py`). Both are linear in the trade's size. `CostModel.charge` accepts a price impact, but no caller passes one, so the simulator charges none. With only linear costs, the paper's own contrast says the best policy is a no-trade band, not a fixed fraction. So the cost model needs an impact term before a trading rate makes sense here. That term must grow with the trade's size, like the square-root model that `charge`'s docstring names. `stress.liquidity` already measures each position's size against volume, which an impact model would use.

**How this fits a pool's rebalance (point 2).** A pool already saves costs in one way: trades between its strategies net out before the venue charges them (`portfolios.combined`). That is netting across strategies at one time. The paper's saving is spreading one strategy's trades over time. The two combine:

- **Net first:** combine the strategies' targets, as `portfolios.combined` does.
- **Then trade part of the way:** move the pool's held book a fraction of the way to the combined target.

So the trading rate belongs on the pool, not on each strategy. A pool of strategies with different speeds also gets the paper's second result. A slow strategy's target lasts, so the pool trades towards it. A fast one's target fades before the pool reaches it.

**When it matters.** The gain is large where signals are fast and the size is large against volume. The repo's first strategies are mostly monthly, on liquid ETFs and large stocks, so impact is small and full rebalancing costs little. The paper matters more for #425's daily and hourly strategies, and for any strategy on thin markets.

**Trials to count (#7):** the trading rate, the cost parameter λ, the risk aversion, and each signal's decay estimate.
