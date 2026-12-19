# Time-series momentum, long only, with a risk target for each asset capped at a sixth

A revision of `time-series-momentum-long-capped-risk` in the `time-series-momentum` family, drawn as `draw-1219114812` (equities, monthly, revise).

## What failed in `time-series-momentum-long-capped-risk`

It was rejected. Its deflated Sharpe ratio was 0.820 over the family's 29 trials, and its mean excess over the benchmark after costs was negative. Its thesis named a drawdown deeper than −20.7% as a refutation, and its worst loss was −24.1%, from 2008-07-14 to 2008-11-13. Its write-up gives the cause. In mid-2008 the trailing volatilities of the quiet assets were low, so the risk target `0.40 / σ / 6` gave them shares far above a sixth, up to the cap of a third. With EURUSD at a volatility near 9% and TLT near 14%, the uncapped target is 0.74 and 0.47. So two or three quiet assets could fill the whole gross of 1.

Two revisions tried to fix this, and both were rejected:

- `time-series-momentum-long-capped-risk-fast` estimated volatility over 63 bars in place of 252. The 2008 loss fell only to −22.4%, and the net Sharpe ratio fell to +0.56. Its write-up says: "Its 2008 loss comes from holding the quiet assets at their cap of a third when the crisis began, and a shorter window moves that by little."
- `time-series-momentum-long-capped-risk-exit` also left an asset when its one-month return turned negative. The drawdown fell to −15.6%, but the net Sharpe ratio fell to +0.48, because the book left the market more often and paid more in costs.

Neither revision changed the cap of a third, which the first write-up names as the cause.

## The claim

When each asset's share is capped at a sixth, its equal share of the six, in place of a third, the risk target can only scale an asset down from an equal share, never up. This cuts the 2008 drawdown of `time-series-momentum-long-capped-risk` and keeps its net Sharpe ratio.

## The mechanism

Moskowitz, Ooi and Pedersen size each position to an ex-ante volatility of 40% a year and use leverage to do so. A book with a gross of at most 1 can't do this, so in the parent the risk target worked only as a tilt: it moved weight from the volatile assets (BTC-USD, USO) to the quiet ones (EURUSD, TLT, SPY, GLD), up to a third each. A risk estimate from a calm trailing year is lowest just before a shock, so the tilt was largest when it was most wrong. In 2008 the quiet assets that trended were the euro and gold, both the other side of one dollar move (the `EURUSD` report gives their correlation as 0.353). So the book held one bet at nearly its full gross.

With a cap of a sixth, each quiet asset holds at most a sixth, as in the 1/N benchmark. The risk target still cuts BTC-USD to about `0.40 / 0.70 / 6`, near 10%, and USO when its volatility is above 40%. So no single trend, and no two correlated trends, can hold more than a third of the book. The book gives up the tilt toward the quiet assets. In the parent that tilt raised the return of the low-volatility trends, but it also concentrated the book in them. The book loses to no one in particular: it earns the trend premium that Moskowitz, Ooi and Pedersen tie to slow reaction to news and then overreaction.

## The sources

- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`: the risk target of 40% for each asset and the average over all N. Its sample ends in 2009, and it was published in 2012. The backtest is split at that date.
- Huang, Li, Wang and Zhou (2020), reviewed in `docs/literature/time-series-momentum-is-it-there.md`, for dropping the shorts, as the parent did.
- The write-ups of `time-series-momentum-long-capped-risk`, `time-series-momentum-long-capped-risk-fast` and `time-series-momentum-long-capped-risk-exit`, for where the 2008 loss came from.

## What the dependency graph says

The thesis uses no graph edge. The latest build has no usable edge into `EURUSD` (`docs/tickers/EURUSD.md`, section 4, `data_through: 2026-12-17`), `GLD` (`docs/tickers/GLD.md`, `data_through: 2026-12-10`) or `TLT` (`docs/tickers/TLT.md`, `data_through: 2026-12-16`). There is no report for SPY, USO or BTC-USD. The rule reads only each asset's own past price. The correlation of the euro with gold comes from the `EURUSD` report's profile, which reads the full history. The thesis uses it only to explain the parent's loss, not to set a parameter.

## The exact rule

At the start of each month, for each of SPY, TLT, GLD, USO, EURUSD and BTC-USD:

- The score is 1 when its return over the last 252 weekday bars is above zero (`zero: 0`), else 0. An asset with a score of 0 is in bills.
- An asset with a score of 1 holds `target_vol / σ / 6`, where `target_vol` is 0.40 and σ is its annual volatility over the last 252 bars (`vol_window: 252`). Six is the number of assets, whether they trend or not.
- Each share is capped at a sixth (`sixth: 0.1667`), in place of the parent's third. The book's gross is capped at 1, as in the parent, but with six shares of at most a sixth it can't pass 1. The rest is in bills.

In the grammar, this is the parent's spec with `cap: sixth`. Benchmark: 1/N of the six, as in the parent. `family: time-series-momentum`.

The cap of a sixth is 1/N for six assets, the benchmark's share. No other value was tried before the test.

## The result expected, and what refutes it

Expected: a lower mean gross exposure than the parent's 68.5%, a lower volatility than its 8.6%, a worst loss in 2008 shallower than its −24.1%, a drawdown no deeper than −20.7%, and a net Sharpe ratio at or above +0.61.

Refuted if the drawdown is deeper than −20.7%, or the net Sharpe ratio is below +0.61, the same bar as the two earlier revisions.
