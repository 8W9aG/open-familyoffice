# Equal shares for VNQ volatility targeting and pre-Fed drift

Draw `draw-1231131313` explores US real estate on hourly bars.

## In brief

- **Claim:** Combining pre-Fed drift with volatility targeting beats either VNQ strategy alone on Sharpe.
- **Rule:** Allocate half to each strategy hourly and hold unused capital in bills.
- **Result:** Sharpe +0.46 against buy and hold's +0.31 from 2004 to 2026, with a drawdown of 11% against 75%; candidate.

## Claim and mechanism

An equal split should earn a higher Sharpe ratio over bills than either member on the same bars. Leveraged property owners face higher financing risk in turbulent markets. Investors who keep a fixed allocation bear that risk when rising volatility outpaces expected returns. Cutting exposure then may improve risk-adjusted returns. Investors who sell ahead of Fed decisions to avoid surprises may also give up a rebound before the announcement. A separate half can capture that rebound even when volatility limits the first half.

Both halves own the same fund. If the extra exposure arrives during losses or trading costs absorb the drift, the split can fail. A tie or loss against the better member refutes the claim.

## Rule

At every hourly bar allocate half to each existing strategy, leaving idle capital in three-month bills.

- `vnq-vol-target-hourly` targets 12% annual volatility from 35 hourly VNQ bars, capped at full investment within its half, with a 25% buffer.
- `vnq-pre-fomc-hourly` holds VNQ from about 24 hours to two hours before scheduled FOMC statements.

## Sources and graph

[DeMiguel, Garlappi and Uppal](https://doi.org/10.1093/rfs/hhm083) use monthly equal weights across assets. Their paper appeared online on 2007-12-03. Table 2 ends in November 2004 and Appendix A gives December 2004 for size and value portfolios, without an exact final day. Here equal weights apply hourly across rules. Neither the paper nor the member specs test this pairing, so the combination has no independent source cutoff. Each member retains its own source history.

Section 4 of `docs/tickers/VNQ.md` through 2026-12-24 reports no usable predictive edge. The allocation uses no graph signal. The draw's suggested members do not target hourly property exposure. Fixed halves keep event capital in bills between meetings even when that sleeve has zero variance.

## Test and result

The harness rated the book **candidate** with a deflated Sharpe ratio of 0.985 on one trial. It measured 39,047 hourly returns from 1 October 2004 through 30 December 2026 using cached VNQ bars, IBKR costs and UK taxes. The direct data refresh lacked an API key.

The claim failed. Subtracting bills from the recorded hourly returns and scaling the mean divided by the standard deviation by the square root of 1,764 gives about 0.48 for volatility targeting, 0.24 for pre-Fed drift and 0.46 for the combination. Halving the first allocation left more money in bills between meetings. Average gross exposure was 37.8%.

The lower drawdown came with a lower compound return of 4.77% a year against 6.76% for buy and hold. The monthly Sharpe difference was negative over 267 months (one-sided p = 0.624). The hourly advantage over buy and hold therefore depends on how returns are grouped. Both rules use one ETF and the test lacks an independent holdout for the pairing.

The literature registry already covers the equal-weight paper under `optimal-versus-naive-diversification`. No new literature issue was needed.
