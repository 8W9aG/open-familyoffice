# Kalshi favourites on the Fed and GDP calendars, with inverse-volatility weights

Draw `draw-1210023914`: a revise draw for a weekly portfolio in the prediction markets market, on `kalshi-weekly-favourites-invvol`. This thesis is committed before any test.

This portfolio is a revision of `kalshi-weekly-favourites-invvol`, and so a new trial in the family of `kalshi-weekly-favourites-equal`. Both earlier portfolios stay published with their verdicts, rejected. A portfolio spec has no `family` field yet (#1554), so the harness counts this run as 1 trial. The family has 3 trials: the equal weights, the inverse-volatility weights, and this one.

## In brief

- **Claim:** Without the CPI and payrolls rule, Kalshi's Fed and GDP favourite rules with inverse-volatility weights give a Sharpe ratio over cash above 0.
- **Rule:** Hold the two favourite rules as sleeves of one bankroll, each weighted by the inverse of its last 250 days' volatility, set again each week.
- **Result:** Sharpe +0.14 and +3.9% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 1.2%; rejected.

## The claim

The Fed and GDP favourite rules of `kalshi-weekly-favourites-invvol`, without its CPI and payrolls rule, held with the same inverse-volatility weights, give a Sharpe ratio over cash above 0, and so above that portfolio's −0.12.

## What failed, and what this revision changes

`kalshi-weekly-favourites-invvol` had a Sharpe ratio over cash of −0.12, rejected. Its write-up found that the weights moved risk as the thesis said, but that the weighted mean of the members' edges stayed below 0. So no weighting of those three members could give an excess over cash above 0. The member that pulled the mean down is `kalshi-macro-favourites` (CPI and payrolls), with a Sharpe ratio over cash of −0.63. The two other members have +0.28 (`kalshi-fed-final-week-favourites`) and −0.05 (`kalshi-gdp-favourites`).

This revision changes only the members: it drops `kalshi-macro-favourites`. The weighting (`inverse_volatility`, window 250), the two other members and their parameters, and the weekly rebalance stay the same.

**This change uses hindsight.** The member to drop comes from the earlier runs. It is not a replacement with the family's best Fed rule (such as `kalshi-fed-long-dated-favourites`, +0.35), which would use more hindsight. The revision counts as a third trial in the family for this reason.

## The mechanism

Bürgi, Deng and Whelan (2025) find a favourite–longshot bias on Kalshi: cheap contracts win too rarely, and dear ones slightly too often. The bias need not be the same size in each kind of market. A Fed decision is mostly known before the FOMC's blackout, and the BEA's advance GDP estimate sums monthly data that are mostly public before it. So a favourite in the last days of these markets is close to certain, and a longshot buyer pays for a hope that the public data have already ruled out. A CPI or payrolls print is less predictable from public data in its last week, so a favourite there carries more real risk, and the fee and the spread can be larger than the bias. The losers are the takers who buy longshots on the Fed and GDP markets, as in the paper.

## The sources

- Bürgi, Deng and Whelan (2025), reviewed in `docs/literature/kalshi-makers-takers.md`, for the favourite–longshot bias on Kalshi.
- `docs/literature/optimal-versus-naive-diversification.md` (DeMiguel, Garlappi and Uppal, 2009) for weights from data against 1/N. Inverse volatility estimates no means and no correlations.
- The members' recorded runs (`backtests/<id>.json`) and the two earlier portfolios' write-ups, from 2021 to 2026.

The spec has no `source`. The members split their own runs at their sources' dates.

## What the dependency graph says

Nothing. The latest build (`registry/graphs/all.json`, 2026-12-08) has no Kalshi series among its members, and `docs/tickers/` has no report on `KALSHI-FED` or `KALSHI-GDP`. The thesis uses no edge.

## The exact rule

- Strategies: `kalshi-fed-final-week-favourites` and `kalshi-gdp-favourites`, each with its own parameters, by the contract replay.
- Each sleeve is a share of one bankroll. A sleeve's idle cash earns the three-month bill rate.
- Weighting: `inverse_volatility`, window 250 daily bars. A sleeve with no spread in its window gets weight 0. When no sleeve has spread, the weights are equal.
- Rebalance: once each week, the finest horizon of the members.
- Benchmark: cash, the three-month bill rate.

## The result expected, and what refutes it

Expected: the two sleeves' daily excess returns were close to independent (correlation +0.004 to +0.041 in the equal-weight run). With equal risk, the portfolio's Sharpe ratio is near (+0.28 − 0.05)/√2 ≈ +0.16. Inverse volatility did not give equal risk in the last run: the GDP sleeve gave 57% of it. With that split, the Sharpe ratio is lower, near +0.05. So the Sharpe ratio over cash should be above 0, but small. The deflated Sharpe ratio will not reach 0.95, and the position check is likely to fail again: the last run's mean gross exposure was 0.30%, under the least of 1%, and these sleeves are out of the market on most days. So the most likely verdict is `rejected`.

The claim holds if the Sharpe ratio over cash is above 0. It is refuted if the Sharpe ratio over cash is at or below 0. The portfolio is a candidate only if its deflated Sharpe ratio is at or above the harness's level and its excess over cash is above 0.

## The result

The test: `scripts/backtest_portfolios.py --betting kalshi-weekly-fed-gdp-favourites-invvol`, one run, through the contract-portfolio harness (`betting_portfolios.evaluate_contracts`). The store held the Kalshi contracts from the Modal Volume (`observations/kalshi`, read on 2026-12-10) and FRED's three-month bill rate (DTB3). The run has 1,988 daily periods, from 2 July 2021 to 10 December 2026, and 161 bets in all.

| | Equal weights, 3 sleeves | Inverse volatility, 3 sleeves | Inverse volatility, Fed and GDP |
| --- | --- | --- | --- |
| Sharpe over cash | −0.47 | −0.12 | +0.14 |
| Return a year | +3.0% | +3.6% | +3.9% |
| Volatility a year | 1.4% | 0.8% | 0.9% |
| Drawdown | 3.8% | 1.1% | 1.2% |
| Deflated Sharpe ratio | 0.11 | 0.39 | 0.63 |
| Mean gross exposure | 0.46% | 0.30% | 0.26% |
| Mean weight: Fed, GDP | 33%, 33% | 51%, 33% | 58%, 42% |
| Risk share: Fed, GDP | 4%, 32% | 27%, 57% | 33%, 67% |

Bills returned +3.7% a year. In this run, the Fed sleeve's Sharpe ratio over cash is about +0.25 and the GDP sleeve's about −0.04, close to their own recorded runs (+0.28 and −0.05).

The verdict is **rejected**:

- The deflated Sharpe ratio is 0.63, below the level of 0.95, over 1 trial. The family has 3 trials (#1554), so the true deflated value is lower.
- StepM does not reject a zero alpha at a family-wise error of 10%.
- The mean excess over cash after costs and tax is above 0, but only just: about +0.09% a year.
- The position check fails: the mean gross exposure is 0.26%, under the least of 1%. Its returns are mostly the bill rate.

**The thesis held, but the portfolio is still rejected.** The Sharpe ratio over cash, +0.14, is above 0 and above the three-sleeve portfolio's −0.12, near the top of the +0.05 to +0.16 that the thesis expected. Dropping the CPI and payrolls sleeve took the weighted edge above 0, as the last write-up said it must. But the gain is small and rests on hindsight: the member to drop was chosen after its loss was seen. Inverse volatility again did not give equal risk. The GDP sleeve, whose edge is about 0, gives two thirds of the risk, because its past volatility understates the size of its rare losses. And the sleeves bet with 2% and 5% of their shares of the bankroll on a few days a year, so the book holds almost nothing. A larger stake would raise the exposure, but it would not raise the Sharpe ratio, which is the edge that the deflated test reads.

## What it had to do without

- **A family for portfolios.** A portfolio spec can't name its family yet (#1554), so the deflated Sharpe ratio counts 1 trial, not 3.
- **Hindsight.** The member to drop was chosen after the earlier runs showed its loss.
- **Order books.** Each member reads last trades, not quotes. See `wanted` in the spec.
- **A source date.** No `source`, so there is no split after a source's date.

## Literature issues

None opened. Bürgi, Deng and Whelan (2025) and DeMiguel, Garlappi and Uppal (2009) are already reviewed in `docs/literature/`.
