# Equal shares for VNQ volatility targeting and pre-Fed drift

Draw `draw-1231131313` explores US real estate on hourly bars.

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
