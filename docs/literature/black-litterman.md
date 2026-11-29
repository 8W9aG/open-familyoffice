# Global Portfolio Optimization

**Citation.** Fischer Black and Robert Litterman. "Global Portfolio Optimization." *Financial Analysts Journal* 48(5), September/October 1992, pp. 28–43. [doi.org/10.2469/faj.v48.n5.28](https://doi.org/10.2469/faj.v48.n5.28). The copy prints no affiliations. A footnote reads "Copyright 1991 by Goldman Sachs", and the example's views come from Goldman Sachs economists. The article builds on the authors' Goldman Sachs paper of September 1990, "Asset Allocation: Combining Investor Views with Market Equilibrium". No code.

**Status.** **Planned.** #614 builds the first three portfolios of strategies, and this is one of the 32 reviews it rests on. The method needs a market equilibrium as its prior, and a pool of strategies has none. So #614 would have to choose a prior, which this page discusses. No code in the repo uses the article yet.

**Read.** Read on 2026-11-29 from a ProQuest scan of the article, 16 pages, which the maintainer supplied on the issue. The scan has no text layer. A subagent read every page as an image, and I read the appendix's formulas from the page image myself. Figures A and B can be read only approximately. The copy is not in the repo.

## Summary

**Claim.** Mean-variance optimisation gives extreme, unstable portfolios because its expected returns are poor. Start instead from the returns that make the market portfolio optimal, and tilt them toward the investor's views, each with its own confidence. The portfolios are then balanced, and they move in the direction of the views.

**Method.**

- **Data.** Seven countries (the US, Japan, Germany, France, the UK, Canada and Australia), with their equities, bonds and currencies. That is 14 risky assets, monthly, January 1975 to August 1991, in US dollars. Returns are hedged and in excess of LIBOR. The covariance is the full-sample estimate, treated as known.
- **The prior.** Equilibrium excess returns come from reverse optimisation: Π = δΣW. Here W is the market-capitalisation weights, with 80% of currency risk hedged (Black's "universal hedging"), Σ the covariance and δ a constant. The unknown mean is distributed as N(Π, τΣ), with τ "close to zero" and no value given.
- **The views.** Each view is a linear statement about expected returns: P·E[R] = Q + ε, with ε ~ N(0, Ω) and Ω diagonal. A view can cover some assets and leave the rest alone.
- **The blend** (the appendix, item 8). The posterior mean is

  $$\bar{E}[R] = \left[(\tau\Sigma)^{-1} + P'\Omega^{-1}P\right]^{-1}\left[(\tau\Sigma)^{-1}\Pi + P'\Omega^{-1}Q\right],$$

  and it goes into an unconstrained optimiser at a fixed risk, 10.7% a year (the risk of the market portfolio).
- **The simulation** (pp. 40–42). July 1981 to August 1991, re-estimated and re-optimised each month, with the covariance from all data before that month. Three rules give the views, each at full confidence. Currencies use the forward discount, bonds the yield spread, and equities the dividend-to-bond yield ratio.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Historical means as expected returns, no short sales (Table III) | assets with a positive weight | 2 of 14 |
| The same, unconstrained | Canadian bonds, German currency | −95.7%, −78.7% |
| The market portfolio (Table VII) | expected excess return, risk | 5.7%, 10.7% |
| Naive tilt: US bonds +0.8, US equities −2.5 points (Table VIII) | US bonds, US equities, unconstrained | 112.9%, −30.6% |
| The same view through the blend, full confidence (Table X) | US bonds, US equities, Japanese equities | 67.0%, 3.3%, 29.5% |
| Goldman Sachs' views, full confidence (Table XII) | Australian bonds, French bonds | 108.3%, −65.4% |
| The same views, lower and equal confidence (Table XIII) | Australian bonds, French bonds | 42.4%, −21.0% |
| Domestic to global, hedged, bonds, at 10.7% risk (Table XVIII) | expected excess return | 2.14% to 3.20% |
| Simulation, 1981–1991 (Figure A, read from the image) | $100 grows to, currency rule | about $550 or more |
| The same | equilibrium, bond and equity rules | about $450–520 |

The authors call the naive tilt's changes "dramatic and largely inexplicable". Of the bond rule they say it "has not added value".

## Where the claims go beyond the evidence

**The evidence is illustrative.** Most tables show what the method gives for one set of inputs, not how it performs. The balance of its portfolios is shown by example, not measured over time or against a benchmark rule.

**The one backtest has no numbers, costs or errors.** The simulation shows growth curves and frontiers in figures only. It reports no return, Sharpe ratio, turnover, cost or interval. The authors chose the views. They say that "any simulation is a test not only of the model but also of the strategy producing the views".

**The covariance is in-sample in the examples.** The tables use the covariance of the whole 1975–1991 sample, treated as known. Only the simulation uses past data alone. Footnote 4 leaves covariance error to "another paper".

**Key inputs have no value.** τ is "close to zero", and δ comes from "the formulas in Black". Neither is printed. The universal hedging constant is set to 0.8 from a plausible range of 0.75 to 0.85.

**No comparison with simple rules.** The article never compares the blend with 1/N, inverse volatility or the market portfolio out of sample, after costs.

The authors state their own limits. The market risk premium "is a difficult number to estimate", and the hedging assumptions may be "overly restrictive". Also, "past performance is certainly no guarantee of future performance".

## Use in this repo

**A pool of strategies has no market portfolio, so the prior must be chosen.** The method's anchor is the weights that a market holds. Strategies have no market capitalisation. Three priors would fit #614, each one a choice:

- **equal weights:** reverse-optimise 1/N, so that with no views the portfolio is the 1/N benchmark (DeMiguel et al., `optimal-versus-naive-diversification.md`).
- **inverse volatility:** reverse-optimise `harness.inverse_volatility`, which the harness already reports as a benchmark.
- **equal Sharpe ratios:** each strategy's prior return is its volatility times one common Sharpe ratio. This is the article's "equal risk-adjusted means", which it rejects as a prior for markets.

With no views, each prior returns its own benchmark. Views can then only move the portfolio away from it, which makes the test against that benchmark direct.

**Views would come from the strategies' own records.** A view could be a strategy's backtest Sharpe ratio, with Ω from that estimate's standard error (the HAC error of `metrics`). A strategy with a short or noisy record would then barely move the portfolio. That is the property the article claims, and it suits a pool that starts with about 10 strategies (#425) and short histories. The article does not test it with few assets or short histories.

**Every input is a trial.** δ (or the risk premium), τ, the prior, each view's source and its Ω, the covariance window and the target risk are each a choice. In the repo each run is a trial in the ledger (#7), as `pyportfolioopt.md` already notes for its Black–Litterman optimiser.

**It still concentrates when the views are confident.** Table XII, at full confidence, holds 108.3% in Australian bonds. `robo-advisor-python.md` found the same: two views gave 58.1% and 41.5% in two sectors. #614 would need a stated Ω rule before the test, not one tuned after it.
